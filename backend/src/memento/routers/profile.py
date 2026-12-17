from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select

from memento import insee, weeks
from memento.deps import ProfileDep, SessionDep, TodayDep
from memento.models import PROFILE_ID, Goal, JournalEntry, Milestone, Period, Profile
from memento.routers import goals, journal, timeline
from memento.schemas import GridOut, ProfileIn, ProfileOut, Sex, SuggestionOut

router = APIRouter(prefix="/api", tags=["profile"])


def _profile_out(profile: Profile) -> ProfileOut:
    return ProfileOut(
        birth_date=profile.birth_date,
        sex=profile.sex,
        deadline_mode=profile.deadline_mode,
        deadline_date=profile.deadline_date,
        deadline_age=round(weeks.exact_age(profile.birth_date, profile.deadline_date), 2),
    )


def _check_birth_date(birth_date: date, today: date) -> None:
    if birth_date > today:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "birth date is in the future")
    if weeks.age_on(birth_date, today) >= weeks.MAX_AGE:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "birth date is too old")


@router.get("/profile")
def read_profile(profile: ProfileDep) -> ProfileOut:
    return _profile_out(profile)


@router.put("/profile")
def write_profile(body: ProfileIn, session: SessionDep, today: TodayDep) -> ProfileOut:
    _check_birth_date(body.birth_date, today)
    last_day = weeks.birthday(body.birth_date, weeks.MAX_AGE)
    if body.deadline_mode == "insee":
        deadline = min(insee.suggest_deadline(body.birth_date, body.sex, today).deadline, last_day)
    elif body.deadline_mode == "age":
        deadline = weeks.date_at_age(body.birth_date, body.deadline_age)
    else:
        deadline = body.deadline_date
    if not body.birth_date < deadline <= last_day:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"deadline must be after the birth date and at most {weeks.MAX_AGE} years later",
        )

    # Everything on the timeline must stay on the grid, which starts at birth.
    firsts = (
        session.scalar(select(func.min(Period.start_date))),
        session.scalar(select(func.min(Milestone.date))),
        session.scalar(select(func.min(Goal.target_date))),
    )
    earliest = min((day for day in firsts if day is not None), default=None)
    if earliest is not None and body.birth_date > earliest:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"a period, milestone or goal is dated {earliest.isoformat()}, before this birth date",
        )

    profile = session.get(Profile, PROFILE_ID)
    if (
        profile is not None
        and profile.birth_date != body.birth_date
        and session.scalar(select(func.count()).select_from(JournalEntry))
    ):
        # Entries are keyed by week of life: moving the birth date would shift them all.
        raise HTTPException(
            status.HTTP_409_CONFLICT, "birth date is locked by existing journal entries"
        )
    if profile is None:
        profile = Profile(id=PROFILE_ID)
        session.add(profile)
    profile.birth_date = body.birth_date
    profile.sex = body.sex
    profile.deadline_mode = body.deadline_mode
    profile.deadline_date = deadline
    session.commit()
    return _profile_out(profile)


@router.get("/deadline/suggestion")
def deadline_suggestion(
    birth_date: date, today: TodayDep, sex: Annotated[Sex | None, Query()] = None
) -> SuggestionOut:
    _check_birth_date(birth_date, today)
    suggestion = insee.suggest_deadline(birth_date, sex, today)
    source = insee.load_table().source
    return SuggestionOut(
        deadline_date=suggestion.deadline,
        deadline_age=suggestion.age_at_deadline,
        remaining_years=suggestion.remaining_years,
        table_year=suggestion.table_year,
        averaged=suggestion.averaged,
        source_title=f"{source['publisher']}, {source['title']}",
        source_url=source["page"],
    )


@router.get("/grid")
def read_grid(profile: ProfileDep, session: SessionDep, today: TodayDep) -> GridOut:
    summary = weeks.summarize(profile.birth_date, profile.deadline_date, today)
    return GridOut(
        today=today,
        birth_date=profile.birth_date,
        deadline_date=profile.deadline_date,
        weeks_per_year=weeks.WEEKS_PER_YEAR,
        rows=summary.rows,
        current_index=summary.current_index,
        deadline_index=summary.deadline_index,
        lived_weeks=summary.lived_weeks,
        remaining_weeks=summary.remaining_weeks,
        bonus_weeks=summary.bonus_weeks,
        year_starts=summary.year_starts,
        periods=timeline.list_periods(session, profile, today),
        milestones=timeline.list_milestones(session, profile, today),
        journal=(marks := journal.list_marks(session)),
        reminder=journal.reminder(marks, summary.current_index),
        goals=goals.list_goals(session, profile, today),
    )
