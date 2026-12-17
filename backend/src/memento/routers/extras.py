"""Quote of the day and printable poster."""

from __future__ import annotations

from dataclasses import asdict
from typing import Annotated, Literal

from fastapi import APIRouter, Query, Response

from memento import weeks
from memento.deps import ProfileDep, SessionDep, TodayDep
from memento.poster import PosterPeriod, render_poster
from memento.quotes import quote_of_the_day
from memento.routers import timeline
from memento.schemas import QuoteOut

router = APIRouter(prefix="/api", tags=["extras"])

Lang = Literal["fr", "en"]


@router.get("/quote")
def read_quote(today: TodayDep, lang: Annotated[Lang, Query()] = "fr") -> QuoteOut:
    return QuoteOut(**asdict(quote_of_the_day(today, lang)))


@router.get("/poster.svg")
def read_poster(
    profile: ProfileDep,
    session: SessionDep,
    today: TodayDep,
    format: Annotated[Literal["a3", "a4"], Query()] = "a3",  # noqa: A002
    lang: Annotated[Lang, Query()] = "fr",
    download: bool = False,
) -> Response:
    summary = weeks.summarize(profile.birth_date, profile.deadline_date, today)
    periods = [
        PosterPeriod(period.start_index, period.end_index, period.color)
        for period in timeline.list_periods(session, profile, today)
    ]
    svg = render_poster(
        summary, profile.birth_date, profile.deadline_date, periods, fmt=format, lang=lang
    )
    headers = {"Cache-Control": "no-store"}
    if download:
        headers["Content-Disposition"] = f'attachment; filename="memento-{format}.svg"'
    return Response(svg, media_type="image/svg+xml", headers=headers)
