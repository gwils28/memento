from datetime import date, timedelta

import pytest

from memento.quotes import load_quotes, quote_of_the_day

EM_DASH = chr(0x2014)

DAY = date(2026, 12, 17)
# Public domain in France means the translator died more than 70 years ago. These four
# all died in the nineteenth century.
PUBLIC_DOMAIN_TRANSLATORS = {
    "George Long",
    "Jean-Marie Guyau",
    "Joseph Baillard",
    "Jules Barthélemy-Saint-Hilaire",
}


def test_every_quote_has_a_complete_reference():
    quotes = load_quotes()
    assert len(quotes) >= 24
    assert len({quote["id"] for quote in quotes}) == len(quotes)
    for quote in quotes:
        assert quote["fr"] is not None, quote["id"]
        for lang in ("fr", "en"):
            version = quote[lang]
            if version is None:
                continue
            assert 20 < len(version["text"]) <= 320, quote["id"]
            assert EM_DASH not in version["text"]
            assert version["url"].startswith(f"https://{lang}.wikisource.org/")
            assert version["translator"] in PUBLIC_DOMAIN_TRANSLATORS, quote["id"]
            assert version["work"] and version["ref"] and version["translator"]


@pytest.mark.parametrize("lang", ["fr", "en"])
def test_quote_of_the_day_is_stable_within_a_day_and_changes_the_next(lang):
    first = quote_of_the_day(DAY, lang)
    assert quote_of_the_day(DAY, lang) == first
    assert quote_of_the_day(DAY + timedelta(days=1), lang) != first
    assert first.text and first.author and first.url


def test_every_quote_comes_up_over_a_full_cycle():
    for lang in ("fr", "en"):
        available = [q for q in load_quotes() if q[lang]]
        seen = {quote_of_the_day(DAY + timedelta(days=n), lang).text for n in range(len(available))}
        assert len(seen) == len(available)


def test_author_names_follow_the_language():
    names_fr = {quote_of_the_day(DAY + timedelta(days=n), "fr").author for n in range(40)}
    names_en = {quote_of_the_day(DAY + timedelta(days=n), "en").author for n in range(40)}
    assert names_fr == {"Marc Aurèle", "Sénèque", "Épictète"}
    assert names_en == {"Marcus Aurelius", "Epictetus"}
