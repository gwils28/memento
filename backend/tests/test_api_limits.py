"""Inputs at the edge of what the database accepts must be refused, not crash."""

from concurrent.futures import ThreadPoolExecutor

NUL = chr(0)
HUGE = 99_999_999_999


def test_counter_frequency_below_one_hundredth_is_rejected(client, profile):
    assert client.post("/api/counters", json={"label": "x", "per_year": 0.004}).status_code == 422
    assert client.post("/api/counters", json={"label": "x", "per_year": 0.01}).status_code == 201


def test_nul_characters_are_rejected_everywhere(client, profile):
    current = client.get("/api/grid").json()["current_index"]
    requests = [
        ("post", "/api/counters", {"label": f"a{NUL}b", "per_year": 1}),
        (
            "post",
            "/api/periods",
            {"label": f"a{NUL}b", "color": "leaf", "start_date": "2000-01-01"},
        ),
        ("post", "/api/milestones", {"label": f"a{NUL}b", "date": "2000-01-01"}),
        ("post", "/api/milestones", {"label": "ok", "date": "2000-01-01", "note": f"a{NUL}b"}),
        ("post", "/api/goals", {"title": f"a{NUL}b", "target_date": "2030-01-01"}),
        ("post", "/api/goals", {"title": "ok", "target_date": "2030-01-01", "note": NUL}),
        ("put", f"/api/journal/{current}", {"note": f"a{NUL}b"}),
    ]
    for method, path, body in requests:
        assert getattr(client, method)(path, json=body).status_code == 422, path


def test_identifiers_beyond_the_integer_range_are_rejected(client, profile):
    for method, path in [
        ("get", f"/api/journal/{HUGE}"),
        ("delete", f"/api/journal/{HUGE}"),
        ("delete", f"/api/goals/{HUGE}"),
        ("delete", f"/api/counters/{HUGE}"),
        ("delete", f"/api/periods/{HUGE}"),
        ("delete", f"/api/milestones/{HUGE}"),
    ]:
        assert getattr(client, method)(path).status_code == 422, path
    assert (
        client.put(
            f"/api/goals/{HUGE}", json={"title": "x", "target_date": "2030-01-01"}
        ).status_code
        == 422
    )


def test_parallel_saves_of_a_new_journal_week_all_succeed(client, profile):
    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(
            pool.map(
                lambda n: client.put("/api/journal/7", json={"note": f"draft {n}"}).status_code,
                range(8),
            )
        )
    assert codes == [200] * 8
    assert len(client.get("/api/journal").json()) == 1


def test_figures_past_the_deadline_stay_consistent(client):
    body = {"birth_date": "1990-05-15", "deadline_mode": "date", "deadline_date": "2000-01-01"}
    assert client.put("/api/profile", json=body).status_code == 200
    stats = client.get("/api/stats").json()
    assert stats["past_deadline"] is True
    assert stats["days_lived"] == 13365
    assert stats["weeks_lived"] == 1902  # every week before the current one
    assert stats["weeks_remaining"] == stats["days_remaining"] == 0
    grid = client.get("/api/grid").json()
    assert grid["lived_weeks"] + grid["bonus_weeks"] == 1902
    assert client.get("/api/poster.svg").status_code == 200
