import xml.etree.ElementTree as ET


def test_extras_require_a_session(anonymous):
    assert anonymous.get("/api/quote").status_code == 401
    assert anonymous.get("/api/poster.svg").status_code == 401


def test_quote_of_the_day_in_both_languages(client):
    french = client.get("/api/quote").json()
    english = client.get("/api/quote", params={"lang": "en"}).json()
    assert french["url"].startswith("https://fr.wikisource.org/")
    assert english["url"].startswith("https://en.wikisource.org/")
    assert english["translator"] == "George Long"
    assert client.get("/api/quote", params={"lang": "de"}).status_code == 422


def test_poster_is_served_as_svg(client, profile):
    client.post(
        "/api/periods",
        json={
            "label": "Studies",
            "color": "leaf",
            "start_date": "2008-09-01",
            "end_date": "2013-06-30",
        },
    )
    response = client.get("/api/poster.svg", params={"format": "a4", "lang": "en"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/svg+xml")
    assert "content-disposition" not in response.headers
    root = ET.fromstring(response.text)
    assert root.get("viewBox") == "0 0 210 297"
    assert "#9FD18A" in response.text  # the period colour
    assert "weeks lived" in response.text

    download = client.get("/api/poster.svg", params={"download": "true"})
    assert download.headers["content-disposition"] == 'attachment; filename="memento-a3.svg"'
    assert client.get("/api/poster.svg", params={"format": "a5"}).status_code == 422


def test_poster_needs_a_profile(client):
    assert client.get("/api/poster.svg").status_code == 404
