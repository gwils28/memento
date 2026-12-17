"""Stoic quote of the day.

The packaged quotes were copied from Wikisource and checked against the source pages.
Only translations in the public domain in France are shipped, so some passages have
no English version and are skipped in English.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from importlib import resources
from typing import Literal

Lang = Literal["fr", "en"]

AUTHOR_NAMES: dict[str, dict[str, str]] = {
    "fr": {"Marcus Aurelius": "Marc Aurèle", "Seneca": "Sénèque", "Epictetus": "Épictète"},
    "en": {"Marcus Aurelius": "Marcus Aurelius", "Seneca": "Seneca", "Epictetus": "Epictetus"},
}


@dataclass(frozen=True)
class Quote:
    text: str
    author: str
    work: str
    ref: str
    translator: str
    year: int
    url: str


@lru_cache(maxsize=1)
def load_quotes() -> list[dict]:
    raw = resources.files("memento.data").joinpath("quotes.json").read_text("utf-8")
    return json.loads(raw)


def quote_of_the_day(today: date, lang: Lang) -> Quote:
    """One quote per calendar day, cycling through those available in `lang`."""
    available = [quote for quote in load_quotes() if quote[lang] is not None]
    chosen = available[today.toordinal() % len(available)]
    return Quote(author=AUTHOR_NAMES[lang][chosen["author"]], **chosen[lang])
