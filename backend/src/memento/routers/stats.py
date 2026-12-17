from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select

from memento import stats, weeks
from memento.deps import ItemId, ProfileDep, SessionDep, TodayDep
from memento.models import Counter
from memento.routers import timeline
from memento.schemas import CounterIn, CounterOut, StatsOut

router = APIRouter(prefix="/api", tags=["stats"])
NEXT_MILESTONES = 5


def _counter_out(counter: Counter, today: date, deadline: date) -> CounterOut:
    until = min(counter.end_date, deadline) if counter.end_date else deadline
    return CounterOut(
        id=counter.id,
        label=counter.label,
        per_year=float(counter.per_year),
        end_date=counter.end_date,
        remaining=stats.occurrences_remaining(float(counter.per_year), today, until),
        until=until,
    )


def _get_counter(session: SessionDep, counter_id: int) -> Counter:
    counter = session.get(Counter, counter_id)
    if counter is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "counter not found")
    return counter


@router.get("/stats")
def read_stats(profile: ProfileDep, session: SessionDep, today: TodayDep) -> StatsOut:
    figures = stats.compute(profile.birth_date, profile.deadline_date, today)
    summary = weeks.summarize(profile.birth_date, profile.deadline_date, today)
    counters = session.scalars(select(Counter).order_by(Counter.id)).all()
    return StatsOut(
        today=today,
        days_lived=figures.days_lived,
        days_remaining=figures.days_remaining,
        # Every week before the current one, including those past the deadline.
        weeks_lived=summary.lived_weeks + summary.bonus_weeks,
        weeks_remaining=summary.remaining_weeks,
        percent_elapsed=round(figures.percent_elapsed, 2),
        birthdays_remaining=figures.birthdays_remaining,
        summers_remaining=figures.summers_remaining,
        weekends_remaining=figures.weekends_remaining,
        past_deadline=figures.past_deadline,
        counters=[_counter_out(counter, today, profile.deadline_date) for counter in counters],
        next_milestones=[
            milestone
            for milestone in timeline.list_milestones(session, profile, today)
            if milestone.days_until > 0
        ][:NEXT_MILESTONES],
    )


@router.post("/counters", status_code=status.HTTP_201_CREATED)
def create_counter(
    body: CounterIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> CounterOut:
    counter = Counter(**body.model_dump())
    session.add(counter)
    session.commit()
    return _counter_out(counter, today, profile.deadline_date)


@router.put("/counters/{counter_id}")
def update_counter(
    counter_id: ItemId, body: CounterIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> CounterOut:
    counter = _get_counter(session, counter_id)
    for field, value in body.model_dump().items():
        setattr(counter, field, value)
    session.commit()
    return _counter_out(counter, today, profile.deadline_date)


@router.delete("/counters/{counter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_counter(counter_id: ItemId, session: SessionDep) -> Response:
    session.delete(_get_counter(session, counter_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
