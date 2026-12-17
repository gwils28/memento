CURRENT = 36 * 52 + 30  # week of 2026-12-17 for a birth on 1990-05-15


def test_journal_requires_a_session(anonymous):
    assert anonymous.get("/api/journal").status_code == 401
    assert anonymous.put("/api/journal/1", json={"note": "x"}).status_code == 401


def test_entry_lifecycle(client, profile):
    assert client.get(f"/api/journal/{CURRENT}").status_code == 404

    written = client.put(
        f"/api/journal/{CURRENT}", json={"note": "  Started Memento.  ", "mood": 4}
    )
    assert written.status_code == 200
    entry = written.json()
    assert entry["week_index"] == CURRENT
    assert entry["note"] == "Started Memento."
    assert entry["mood"] == 4
    assert (entry["start"], entry["end"]) == ("2026-12-11", "2026-12-17")

    replaced = client.put(f"/api/journal/{CURRENT}", json={"note": "Rewritten."}).json()
    assert replaced["mood"] is None
    assert client.get(f"/api/journal/{CURRENT}").json() == replaced
    assert client.get("/api/journal").json() == [replaced]

    assert client.delete(f"/api/journal/{CURRENT}").status_code == 204
    assert client.delete(f"/api/journal/{CURRENT}").status_code == 404
    assert client.get("/api/journal").json() == []


def test_entries_are_listed_latest_first(client, profile):
    for index in (10, CURRENT, 500):
        client.put(f"/api/journal/{index}", json={"mood": 3})
    assert [e["week_index"] for e in client.get("/api/journal").json()] == [CURRENT, 500, 10]


def test_entry_rejects_future_weeks_and_empty_content(client, profile):
    assert client.put(f"/api/journal/{CURRENT + 1}", json={"note": "Not yet"}).status_code == 422
    assert client.put("/api/journal/-1", json={"note": "Before birth"}).status_code == 422
    assert client.put(f"/api/journal/{CURRENT}", json={"note": "   "}).status_code == 422
    assert client.put(f"/api/journal/{CURRENT}", json={"mood": 6}).status_code == 422
    assert client.put(f"/api/journal/{CURRENT}", json={"note": "x" * 10_001}).status_code == 422
    assert client.get("/api/journal").json() == []


def test_grid_reports_written_weeks_reminder_and_streak(client, profile):
    grid = client.get("/api/grid").json()
    assert grid["journal"] == []
    assert grid["reminder"] == {"current_week_done": False, "streak": 0}

    for index in (CURRENT - 2, CURRENT - 1):
        client.put(f"/api/journal/{index}", json={"mood": 5})
    grid = client.get("/api/grid").json()
    assert grid["journal"] == [
        {"index": CURRENT - 2, "mood": 5},
        {"index": CURRENT - 1, "mood": 5},
    ]
    assert grid["reminder"] == {"current_week_done": False, "streak": 2}

    client.put(f"/api/journal/{CURRENT}", json={"note": "Done"})
    assert client.get("/api/grid").json()["reminder"] == {"current_week_done": True, "streak": 3}


def test_birth_date_is_locked_once_the_journal_has_entries(client, profile):
    client.put(f"/api/journal/{CURRENT}", json={"note": "Anchored to my weeks"})
    body = {"birth_date": "1990-05-16", "sex": "M", "deadline_mode": "age", "deadline_age": 85}
    response = client.put("/api/profile", json=body)
    assert response.status_code == 409
    assert "journal" in response.json()["detail"]
    # The deadline can still change.
    same_birth = {**body, "birth_date": "1990-05-15", "deadline_age": 90}
    assert client.put("/api/profile", json=same_birth).status_code == 200
