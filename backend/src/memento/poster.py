"""Printable poster of the grid, as a standalone SVG sized in millimetres."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal
from xml.sax.saxutils import escape

from memento.weeks import WEEKS_PER_YEAR, GridSummary

Format = Literal["a3", "a4"]
Lang = Literal["fr", "en"]

PAPER_MM: dict[str, tuple[int, int]] = {"a3": (297, 420), "a4": (210, 297)}

# Charter colours (https://gwils28.github.io/charte/), fixed for print on white paper.
GREEN = "#2E6218"
AMBER = "#EC9C13"
AMBER_SOFT = "#FDF0D3"
INK = "#0F110D"
MUTED = "#687463"
OUTLINE = "#B5BEB1"
PAPER = "#FFFFFF"
PERIOD_COLORS = {
    "moss": "#418523",
    "leaf": "#9FD18A",
    "amber": "#EC9C13",
    "ochre": "#9B5E0D",
    "brick": "#8A3B22",
    "clay": "#E2A58C",
    "stone": "#687463",
}

LABELS: dict[str, dict[str, str]] = {
    "fr": {
        "title": "Memento mori",
        "subtitle": "Une case par semaine, une ligne par année de vie.",
        "lived": "semaines vécues",
        "remaining": "semaines restantes",
        "thousands": "\u202f",
    },
    "en": {
        "title": "Memento mori",
        "subtitle": "One box per week, one row per year of life.",
        "lived": "weeks lived",
        "remaining": "weeks remaining",
        "thousands": ",",
    },
}

DISPLAY_FONT = "Archivo, 'Helvetica Neue', Arial, sans-serif"
MONO_FONT = "'IBM Plex Mono', 'DejaVu Sans Mono', monospace"


@dataclass(frozen=True)
class PosterPeriod:
    start_index: int
    end_index: int
    color: str


def _number(value: int, lang: Lang) -> str:
    return f"{value:,}".replace(",", LABELS[lang]["thousands"])


def _mm(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def render_poster(
    summary: GridSummary,
    birth: date,
    deadline: date,
    periods: list[PosterPeriod],
    fmt: Format = "a3",
    lang: Lang = "fr",
) -> str:
    width, height = PAPER_MM[fmt]
    labels = LABELS[lang]
    margin = width * 0.07
    header = width * 0.15
    footer = width * 0.06
    gutter = width * 0.03

    # The grid fills the space left, keeping square cells.
    area_x, area_y = margin + gutter, margin + header
    area_w, area_h = width - margin - area_x, height - margin - footer - area_y
    pitch = min(area_w / WEEKS_PER_YEAR, area_h / summary.rows)
    cell = pitch * 0.8
    origin_x = area_x + (area_w - pitch * WEEKS_PER_YEAR) / 2
    last = max(summary.deadline_index, summary.current_index)

    # Later periods paint over earlier ones, as on screen.
    colors: dict[int, str] = {}
    for period in sorted(periods, key=lambda p: p.start_index):
        for index in range(period.start_index, min(period.end_index, last) + 1):
            colors[index] = PERIOD_COLORS[period.color]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}mm" height="{height}mm">',
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<text x="{_mm(margin)}" y="{_mm(margin + width * 0.07)}" font-family="{DISPLAY_FONT}" '
        f'font-weight="900" font-size="{_mm(width * 0.085)}" letter-spacing="-0.03em" '
        f'fill="{GREEN}">{escape(labels["title"])}</text>',
        f'<text x="{_mm(margin)}" y="{_mm(margin + width * 0.105)}" font-family="{MONO_FONT}" '
        f'font-size="{_mm(width * 0.0135)}" fill="{MUTED}">{escape(labels["subtitle"])}</text>',
    ]

    for index in range(last + 1):
        row, column = divmod(index, WEEKS_PER_YEAR)
        x, y = origin_x + column * pitch, area_y + row * pitch
        box = (
            f'x="{_mm(x)}" y="{_mm(y)}" width="{_mm(cell)}" height="{_mm(cell)}" '
            f'rx="{_mm(cell * 0.22)}"'
        )
        period = colors.get(index)
        if index == summary.current_index:
            parts.append(f'<rect class="w current" {box} fill="{AMBER}"/>')
        elif index > summary.current_index:
            stroke = f'stroke-width="{_mm(pitch * 0.05)}"'
            if period:
                parts.append(
                    f'<rect class="w remaining" {box} fill="{period}" fill-opacity="0.3" '
                    f'stroke="{period}" {stroke}/>'
                )
            else:
                parts.append(
                    f'<rect class="w remaining" {box} fill="none" stroke="{OUTLINE}" {stroke}/>'
                )
        elif index > summary.deadline_index:
            parts.append(
                f'<rect class="w bonus" {box} fill="{period or AMBER_SOFT}" stroke="{AMBER}" '
                f'stroke-width="{_mm(pitch * 0.05)}"/>'
            )
        else:
            parts.append(f'<rect class="w lived" {box} fill="{period or GREEN}"/>')

    label_size = pitch * 0.62
    for row in range(0, summary.rows, 5):
        label_y = area_y + row * pitch + cell * 0.85
        parts.append(
            f'<text x="{_mm(origin_x - pitch * 0.5)}" y="{_mm(label_y)}" '
            f'text-anchor="end" font-family="{MONO_FONT}" font-size="{_mm(label_size)}" '
            f'fill="{MUTED}">{row}</text>'
        )

    baseline = height - margin
    counts = (
        f"{_number(summary.lived_weeks, lang)} {labels['lived']} · "
        f"{_number(summary.remaining_weeks, lang)} {labels['remaining']}"
    )
    parts.append(
        f'<text x="{_mm(margin)}" y="{_mm(baseline)}" font-family="{MONO_FONT}" '
        f'font-size="{_mm(width * 0.0135)}" fill="{INK}">{escape(counts)}</text>'
    )
    parts.append(
        f'<text x="{_mm(width - margin)}" y="{_mm(baseline)}" text-anchor="end" '
        f'font-family="{MONO_FONT}" font-size="{_mm(width * 0.0135)}" fill="{MUTED}">'
        f"{birth.year} - {deadline.year}</text>"
    )
    parts.append("</svg>")
    return "\n".join(parts)
