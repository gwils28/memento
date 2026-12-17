"""Life periods and milestones, placed on the grid of weeks."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from memento import weeks
from memento.deps import ItemId, ProfileDep, SessionDep, TodayDep
from memento.models import Milestone, Period, Profile
from memento.schemas import MilestoneIn, MilestoneOut, PeriodIn, PeriodOut

router = APIRouter(prefix="/api", tags=["timeline"])


def check_on_grid(day: date, profile: Profile) -> None:
    """Dates must fall within the longest life the grid can draw."""
    last_day = weeks.birthday(profile.birth_date, weeks.MAX_AGE)
    if not profile.birth_date <= day <= last_day:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"date must be between the birth date and {last_day.isoformat()}",
        )


def _period_out(period: Period, profile: Profile, today: date) -> PeriodOut:
    birth = profile.birth_date
    start_index = weeks.week_of(birth, period.start_date)
    # An ongoing period runs to the current week, or covers its first week if it has
    # not started yet.
    last_day = period.end_date or max(today, period.start_date)
    return PeriodOut(
        id=period.id,
        label=period.label,
        color=period.color,
        start_date=period.start_date,
        end_date=period.end_date,
        start_index=start_index,
        end_index=weeks.week_of(birth, last_day),
        ongoing=period.end_date is None,
    )


def _milestone_out(milestone: Milestone, profile: Profile, today: date) -> MilestoneOut:
    birth = profile.birth_date
    index = weeks.week_of(birth, milestone.date)
    return MilestoneOut(
        id=milestone.id,
        label=milestone.label,
        date=milestone.date,
        note=milestone.note,
        index=index,
        weeks_until=index - weeks.week_of(birth, today),
        days_until=(milestone.date - today).days,
    )


def list_periods(session: Session, profile: Profile, today: date) -> list[PeriodOut]:
    periods = session.scalars(select(Period).order_by(Period.start_date, Period.id)).all()
    return [_period_out(period, profile, today) for period in periods]


def list_milestones(session: Session, profile: Profile, today: date) -> list[MilestoneOut]:
    milestones = session.scalars(select(Milestone).order_by(Milestone.date, Milestone.id)).all()
    return [_milestone_out(milestone, profile, today) for milestone in milestones]


def _get(session: Session, model: type, item_id: int):
    item = session.get(model, item_id)
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"{model.__tablename__} not found")
    return item


def _check_period(body: PeriodIn, profile: Profile) -> None:
    check_on_grid(body.start_date, profile)
    if body.end_date is not None:
        check_on_grid(body.end_date, profile)


@router.get("/periods")
def read_periods(profile: ProfileDep, session: SessionDep, today: TodayDep) -> list[PeriodOut]:
    return list_periods(session, profile, today)


@router.post("/periods", status_code=status.HTTP_201_CREATED)
def create_period(
    body: PeriodIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> PeriodOut:
    _check_period(body, profile)
    period = Period(**body.model_dump())
    session.add(period)
    session.commit()
    return _period_out(period, profile, today)


@router.put("/periods/{period_id}")
def update_period(
    period_id: ItemId, body: PeriodIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> PeriodOut:
    _check_period(body, profile)
    period = _get(session, Period, period_id)
    for field, value in body.model_dump().items():
        setattr(period, field, value)
    session.commit()
    return _period_out(period, profile, today)


@router.delete("/periods/{period_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_period(period_id: ItemId, session: SessionDep) -> Response:
    session.delete(_get(session, Period, period_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/milestones")
def read_milestones(
    profile: ProfileDep, session: SessionDep, today: TodayDep
) -> list[MilestoneOut]:
    return list_milestones(session, profile, today)


@router.post("/milestones", status_code=status.HTTP_201_CREATED)
def create_milestone(
    body: MilestoneIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> MilestoneOut:
    check_on_grid(body.date, profile)
    milestone = Milestone(**body.model_dump())
    session.add(milestone)
    session.commit()
    return _milestone_out(milestone, profile, today)


@router.put("/milestones/{milestone_id}")
def update_milestone(
    milestone_id: ItemId,
    body: MilestoneIn,
    profile: ProfileDep,
    session: SessionDep,
    today: TodayDep,
) -> MilestoneOut:
    check_on_grid(body.date, profile)
    milestone = _get(session, Milestone, milestone_id)
    for field, value in body.model_dump().items():
        setattr(milestone, field, value)
    session.commit()
    return _milestone_out(milestone, profile, today)


@router.delete("/milestones/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_milestone(milestone_id: ItemId, session: SessionDep) -> Response:
    session.delete(_get(session, Milestone, milestone_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
