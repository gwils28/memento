STUDIES = {
    "label": "Studies",
    "color": "leaf",
    "start_date": "2008-09-01",
    "end_date": "2013-06-30",
}


def test_timeline_requires_a_session(anonymous):
    assert anonymous.get("/api/periods").status_code == 401
    assert anonymous.post("/api/milestones", json={}).status_code == 401


def test_period_lifecycle_and_week_indexes(client, profile):
    created = client.post("/api/periods", json=STUDIES)
    assert created.status_code == 201
    period = created.json()
    # Born 1990-05-15: 2008-09-01 is 109 days into age 18, 2013-06-30 is 46 days into age 23.
    assert period["start_index"] == 18 * 52 + 15
    assert period["end_index"] == 23 * 52 + 6
    assert period["ongoing"] is False

    body = {**STUDIES, "label": "University", "end_date": None}
    updated = client.put(f"/api/periods/{period['id']}", json=body).json()
    assert updated["label"] == "University"
    assert updated["ongoing"] is True
    assert updated["end_index"] == 36 * 52 + 30  # an ongoing period runs to the current week
    assert client.get("/api/periods").json() == [updated]
    assert client.get("/api/grid").json()["periods"] == [updated]

    assert client.delete(f"/api/periods/{period['id']}").status_code == 204
    assert client.delete(f"/api/periods/{period['id']}").status_code == 404
    assert client.get("/api/grid").json()["periods"] == []


def test_future_ongoing_period_covers_its_first_week(client, profile):
    body = {"label": "Sabbatical", "color": "amber", "start_date": "2030-01-01"}
    period = client.post("/api/periods", json=body).json()
    assert period["end_index"] == period["start_index"]


def test_periods_are_listed_by_start_date(client, profile):
    client.post("/api/periods", json={**STUDIES, "label": "Later", "start_date": "2010-01-01"})
    client.post("/api/periods", json={**STUDIES, "label": "Earlier", "start_date": "2000-01-01"})
    assert [p["label"] for p in client.get("/api/periods").json()] == ["Earlier", "Later"]


def test_period_rejects_invalid_input(client, profile):
    cases = [
        {**STUDIES, "end_date": "2008-08-31"},  # ends before it starts
        {**STUDIES, "start_date": "1990-05-14"},  # before birth
        {**STUDIES, "color": "pink"},
        {**STUDIES, "label": " "},
        {**STUDIES, "start_date": "2300-01-01", "end_date": None},
    ]
    for body in cases:
        assert client.post("/api/periods", json=body).status_code == 422, body
    assert client.get("/api/periods").json() == []


def test_milestone_lifecycle_and_countdown(client, profile):
    past = client.post("/api/milestones", json={"label": "Degree", "date": "2013-06-30"}).json()
    assert past["index"] == 23 * 52 + 6
    assert past["days_until"] == -4918
    assert past["weeks_until"] == past["index"] - (36 * 52 + 30)

    body = {"label": "Forty", "date": "2030-05-15", "note": "Big party"}
    future = client.post("/api/milestones", json=body).json()
    assert future["index"] == 40 * 52
    assert future["days_until"] == 1245
    assert future["weeks_until"] == 40 * 52 - (36 * 52 + 30) == 178

    assert [m["label"] for m in client.get("/api/milestones").json()] == ["Degree", "Forty"]
    assert client.get("/api/grid").json()["milestones"] == [past, future]
    assert client.get("/api/stats").json()["next_milestones"] == [future]

    renamed = client.put(
        f"/api/milestones/{future['id']}", json={"label": "40", "date": "2030-05-15"}
    ).json()
    assert renamed["label"] == "40"
    assert renamed["note"] is None
    assert client.delete(f"/api/milestones/{past['id']}").status_code == 204
    assert client.delete(f"/api/milestones/{past['id']}").status_code == 404


def test_milestone_rejects_invalid_input(client, profile):
    for body in (
        {"label": "Before birth", "date": "1980-01-01"},
        {"label": "", "date": "2020-01-01"},
        {"label": "Too far", "date": "2300-01-01"},
    ):
        assert client.post("/api/milestones", json=body).status_code == 422, body


def test_next_milestones_are_the_five_nearest_future_ones(client, profile):
    for year in (2035, 2028, 2031, 2029, 2027, 2040, 2020):
        client.post("/api/milestones", json={"label": str(year), "date": f"{year}-01-01"})
    upcoming = client.get("/api/stats").json()["next_milestones"]
    assert [m["label"] for m in upcoming] == ["2027", "2028", "2029", "2031", "2035"]


def test_birth_date_cannot_move_after_the_first_timeline_entry(client, profile):
    client.post("/api/milestones", json={"label": "First steps", "date": "1991-06-01"})
    body = {"birth_date": "1992-01-01", "deadline_mode": "age", "deadline_age": 85}
    response = client.put("/api/profile", json=body)
    assert response.status_code == 409
    assert "1991-06-01" in response.json()["detail"]
    assert client.get("/api/profile").json()["birth_date"] == "1990-05-15"
    # An earlier birth date keeps every entry on the grid.
    assert client.put("/api/profile", json={**body, "birth_date": "1989-01-01"}).status_code == 200
    assert client.get("/api/grid").status_code == 200
