def test_stats_requires_a_session_and_a_profile(anonymous, client):
    anonymous.post("/api/auth/logout")
    assert anonymous.get("/api/stats").status_code == 401
    assert anonymous.post("/api/counters", json={"label": "x", "per_year": 1}).status_code == 401


def test_stats_without_profile_is_not_found(client):
    assert client.get("/api/stats").status_code == 404


def test_stats_for_the_fixed_day(client, profile):
    stats = client.get("/api/stats").json()
    assert stats["today"] == "2026-12-17"
    assert stats["days_lived"] == 13365
    assert stats["days_remaining"] == 17681
    assert stats["weeks_lived"] == 1902
    assert stats["weeks_remaining"] == 2517
    assert stats["percent_elapsed"] == 43.05
    assert stats["birthdays_remaining"] == 49
    assert stats["summers_remaining"] == 48
    assert stats["weekends_remaining"] == 2526
    assert stats["counters"] == []


def test_counter_lifecycle(client, profile):
    body = {"label": "See my parents", "per_year": 6, "end_date": "2036-12-17"}
    created = client.post("/api/counters", json=body)
    assert created.status_code == 201
    counter = created.json()
    assert counter["remaining"] == 60
    assert counter["until"] == "2036-12-17"

    updated = client.put(
        f"/api/counters/{counter['id']}", json={"label": "See my parents", "per_year": 12}
    ).json()
    # No end date: counted up to the deadline, 17 681 days away.
    assert updated["until"] == "2075-05-15"
    assert updated["remaining"] == 580
    assert client.get("/api/stats").json()["counters"] == [updated]

    assert client.delete(f"/api/counters/{counter['id']}").status_code == 204
    assert client.delete(f"/api/counters/{counter['id']}").status_code == 404
    assert client.get("/api/stats").json()["counters"] == []


def test_counter_end_date_cannot_outlive_the_deadline(client, profile):
    body = {"label": "Ski trips", "per_year": 1, "end_date": "2100-01-01"}
    assert client.post("/api/counters", json=body).json()["until"] == "2075-05-15"


def test_counter_rejects_invalid_input(client, profile):
    for body in (
        {"label": "", "per_year": 1},
        {"label": "x", "per_year": 0},
        {"label": "x", "per_year": -2},
        {"label": "x" * 121, "per_year": 1},
    ):
        assert client.post("/api/counters", json=body).status_code == 422, body
