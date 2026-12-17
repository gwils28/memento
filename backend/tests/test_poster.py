import xml.etree.ElementTree as ET
from datetime import date

from memento.poster import PosterPeriod, render_poster
from memento.weeks import summarize

EM_DASH = chr(0x2014)

BIRTH = date(1990, 5, 15)
TODAY = date(2026, 12, 17)
SVG = "{http://www.w3.org/2000/svg}"


def poster(fmt="a3", lang="fr", periods=()):
    summary = summarize(BIRTH, date(2075, 5, 15), TODAY)
    return render_poster(summary, BIRTH, date(2075, 5, 15), list(periods), fmt=fmt, lang=lang)


def cells(svg: str) -> list[ET.Element]:
    return [r for r in ET.fromstring(svg).iter(f"{SVG}rect") if r.get("class", "").startswith("w")]


def test_poster_is_well_formed_and_sized_for_the_paper():
    for fmt, (width, height) in {"a3": (297, 420), "a4": (210, 297)}.items():
        root = ET.fromstring(poster(fmt))
        assert root.get("viewBox") == f"0 0 {width} {height}"
        assert root.get("width") == f"{width}mm"
        assert root.get("height") == f"{height}mm"


def test_poster_draws_one_cell_per_week_up_to_the_deadline():
    drawn = cells(poster())
    assert len(drawn) == 85 * 52
    by_class = {}
    for cell in drawn:
        by_class[cell.get("class")] = by_class.get(cell.get("class"), 0) + 1
    assert by_class == {"w lived": 1902, "w current": 1, "w remaining": 2517}


def test_poster_cells_stay_inside_the_page():
    for fmt, (width, height) in {"a3": (297, 420), "a4": (210, 297)}.items():
        for cell in cells(poster(fmt)):
            x, y, size = float(cell.get("x")), float(cell.get("y")), float(cell.get("width"))
            assert x > 0 and x + size < width
            assert y > 0 and y + size < height


def test_poster_colours_lived_weeks_of_a_period_and_tints_future_ones():
    periods = [
        PosterPeriod(start_index=100, end_index=102, color="clay"),
        PosterPeriod(start_index=3000, end_index=3000, color="amber"),
    ]
    drawn = cells(poster(periods=periods))
    assert drawn[100].get("fill") == drawn[102].get("fill") == "#E2A58C"
    assert drawn[103].get("fill") == "#2E6218"  # plain lived cell
    assert drawn[3000].get("stroke") == "#EC9C13"
    assert drawn[3000].get("fill-opacity") == "0.3"


def test_poster_text_and_numbers_follow_the_language():
    french, english = poster(lang="fr"), poster(lang="en")
    assert "semaines vécues" in french
    assert "weeks lived" in english
    assert "1 902" in french.replace("\u202f", " ")
    assert "1,902" in english
    assert EM_DASH not in french + english
