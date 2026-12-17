from concurrent.futures import ThreadPoolExecutor

from memento.auth import MAX_FAILURES, LoginThrottle

from .conftest import PASSWORD


def test_health_is_public(anonymous):
    assert anonymous.get("/api/health").json() == {"status": "ok"}


def test_api_requires_a_session(anonymous):
    for path in ("/api/profile", "/api/grid", "/api/deadline/suggestion?birth_date=1990-05-15"):
        assert anonymous.get(path).status_code == 401
    assert anonymous.get("/api/auth/me").json() == {"authenticated": False}


def test_login_and_logout(anonymous):
    assert anonymous.post("/api/auth/login", json={"password": "nope"}).status_code == 401
    response = anonymous.post("/api/auth/login", json={"password": PASSWORD})
    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert cookie.startswith("memento_session=")
    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert anonymous.get("/api/auth/me").json() == {"authenticated": True}
    anonymous.post("/api/auth/logout")
    assert anonymous.get("/api/profile").status_code == 401


def test_login_is_throttled_after_repeated_failures(anonymous):
    for _ in range(MAX_FAILURES):
        assert anonymous.post("/api/auth/login", json={"password": "nope"}).status_code == 401
    # Even the right password is refused while the limit holds.
    assert anonymous.post("/api/auth/login", json={"password": PASSWORD}).status_code == 429


def test_throttle_forgets_old_attempts():
    throttle = LoginThrottle(max_failures=2, window=60)
    assert throttle.try_acquire(now=0)
    assert throttle.try_acquire(now=1)
    assert not throttle.try_acquire(now=30)
    assert throttle.try_acquire(now=62)


def test_throttle_holds_against_a_parallel_burst(anonymous):
    with ThreadPoolExecutor(max_workers=20) as pool:
        codes = list(
            pool.map(
                lambda _: anonymous.post("/api/auth/login", json={"password": "nope"}).status_code,
                range(20),
            )
        )
    assert codes.count(401) == MAX_FAILURES
    assert codes.count(429) == 20 - MAX_FAILURES


def test_api_documentation_is_not_served(anonymous):
    assert anonymous.get("/api/docs").status_code == 404
    assert anonymous.get("/api/openapi.json").status_code == 404


def test_insee_deadline_is_capped_for_very_old_birth_dates(client):
    body = {"birth_date": "1897-06-01", "deadline_mode": "insee"}
    response = client.put("/api/profile", json=body)
    assert response.status_code == 200
    assert response.json()["deadline_date"] == "2027-06-01"  # the 130th birthday


def test_profile_is_missing_until_set(client):
    assert client.get("/api/profile").status_code == 404
    assert client.get("/api/grid").status_code == 404


def test_profile_with_a_target_age(client, profile):
    assert profile["deadline_date"] == "2075-05-15"
    assert profile["deadline_age"] == 85.0
    assert client.get("/api/profile").json() == profile


def test_profile_with_the_insee_suggestion(client):
    suggestion = client.get(
        "/api/deadline/suggestion", params={"birth_date": "1990-05-15", "sex": "M"}
    ).json()
    assert suggestion["deadline_date"] == "2070-12-16"
    assert suggestion["table_year"] == 2022
    assert suggestion["averaged"] is False
    assert suggestion["source_url"] == "https://www.insee.fr/fr/statistiques/6686513"

    body = {"birth_date": "1990-05-15", "sex": "M", "deadline_mode": "insee"}
    assert client.put("/api/profile", json=body).json()["deadline_date"] == "2070-12-16"


def test_suggestion_without_sex_is_flagged_as_an_average(client):
    suggestion = client.get("/api/deadline/suggestion", params={"birth_date": "1990-05-15"}).json()
    assert suggestion["averaged"] is True


def test_profile_with_an_explicit_date_can_be_replaced(client, profile):
    body = {"birth_date": "1990-05-15", "deadline_mode": "date", "deadline_date": "2080-01-01"}
    updated = client.put("/api/profile", json=body).json()
    assert updated["deadline_date"] == "2080-01-01"
    assert updated["sex"] is None


def test_profile_rejects_inconsistent_input(client):
    cases = [
        {"birth_date": "2030-01-01", "deadline_mode": "age", "deadline_age": 80},
        {"birth_date": "1990-05-15", "deadline_mode": "age"},
        {"birth_date": "1990-05-15", "deadline_mode": "date", "deadline_date": "1990-05-15"},
        {"birth_date": "1990-05-15", "deadline_mode": "date", "deadline_date": "2200-01-01"},
        {"birth_date": "1990-05-15", "deadline_mode": "age", "deadline_age": 131},
        {"birth_date": "1800-01-01", "deadline_mode": "insee"},
        {"birth_date": "1990-05-15", "sex": "X", "deadline_mode": "insee"},
    ]
    for body in cases:
        assert client.put("/api/profile", json=body).status_code == 422, body
    assert client.get("/api/profile").status_code == 404


def test_grid_counts_weeks_for_the_fixed_day(client, profile):
    grid = client.get("/api/grid").json()
    assert grid["today"] == "2026-12-17"
    assert grid["weeks_per_year"] == 52
    assert grid["current_index"] == 36 * 52 + 30
    assert grid["deadline_index"] == 85 * 52 - 1
    assert grid["lived_weeks"] == 1902
    assert grid["remaining_weeks"] == 2517
    assert grid["bonus_weeks"] == 0
    assert grid["rows"] == 85
    assert grid["year_starts"][36] == "2026-05-15"
