CURRENT = 36 * 52 + 30  # week of 2026-12-17 for a birth on 1990-05-15
MARATHON = {"title": "Run a marathon", "target_date": "2028-04-09", "note": "Paris"}


def test_goals_require_a_session(anonymous):
    assert anonymous.get("/api/goals").status_code == 401
    assert anonymous.post("/api/goals", json=MARATHON).status_code == 401


def test_goal_lifecycle(client, profile):
    created = client.post("/api/goals", json=MARATHON)
    assert created.status_code == 201
    goal = created.json()
    assert goal["status"] == "open"
    assert goal["closed_on"] is None
    # 2028-04-09 is 330 days into age 37: week 47.
    assert goal["index"] == 37 * 52 + 47
    assert goal["weeks_left"] == goal["index"] - CURRENT == 69
    assert goal["days_left"] == 479
    assert goal["overdue"] is False
    assert client.get("/api/goals").json() == [goal]
    assert client.get("/api/grid").json()["goals"] == [goal]

    done = client.put(f"/api/goals/{goal['id']}", json={**MARATHON, "status": "done"}).json()
    assert done["status"] == "done"
    assert done["closed_on"] == "2026-12-17"

    reopened = client.put(f"/api/goals/{goal['id']}", json={**MARATHON, "status": "open"}).json()
    assert reopened["closed_on"] is None

    assert client.delete(f"/api/goals/{goal['id']}").status_code == 204
    assert client.delete(f"/api/goals/{goal['id']}").status_code == 404
    assert client.get("/api/goals").json() == []


def test_closing_date_is_kept_when_a_closed_goal_is_edited(client, profile):
    goal = client.post("/api/goals", json={**MARATHON, "status": "dropped"}).json()
    assert goal["closed_on"] == "2026-12-17"
    edited = client.put(
        f"/api/goals/{goal['id']}", json={**MARATHON, "title": "Run 42 km", "status": "dropped"}
    ).json()
    assert edited["title"] == "Run 42 km"
    assert edited["closed_on"] == "2026-12-17"


def test_open_goal_past_its_date_is_overdue(client, profile):
    late = client.post("/api/goals", json={"title": "Late", "target_date": "2026-11-01"}).json()
    assert late["overdue"] is True
    assert late["weeks_left"] < 0
    assert late["days_left"] == -46
    done = client.put(
        f"/api/goals/{late['id']}",
        json={"title": "Late", "target_date": "2026-11-01", "status": "done"},
    ).json()
    assert done["overdue"] is False


def test_goal_due_today_is_not_overdue(client, profile):
    today = client.post("/api/goals", json={"title": "Today", "target_date": "2026-12-17"}).json()
    assert today["overdue"] is False
    assert today["weeks_left"] == 0


def test_goals_are_listed_by_target_date(client, profile):
    for title, day in (("c", "2040-01-01"), ("a", "2027-01-01"), ("b", "2030-01-01")):
        client.post("/api/goals", json={"title": title, "target_date": day})
    assert [g["title"] for g in client.get("/api/goals").json()] == ["a", "b", "c"]


def test_goal_rejects_invalid_input(client, profile):
    for body in (
        {"title": " ", "target_date": "2030-01-01"},
        {"title": "Before birth", "target_date": "1980-01-01"},
        {"title": "Too far", "target_date": "2300-01-01"},
        {"title": "Odd", "target_date": "2030-01-01", "status": "maybe"},
    ):
        assert client.post("/api/goals", json=body).status_code == 422, body


def test_birth_date_cannot_move_after_the_earliest_goal(client, profile):
    client.post("/api/goals", json={"title": "Old", "target_date": "1995-01-01"})
    body = {"birth_date": "1996-01-01", "deadline_mode": "age", "deadline_age": 85}
    assert client.put("/api/profile", json=body).status_code == 409
