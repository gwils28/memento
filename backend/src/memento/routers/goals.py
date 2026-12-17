"""Goals: something to have done by a date, then marked done or dropped."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from memento import weeks
from memento.deps import ItemId, ProfileDep, SessionDep, TodayDep
from memento.models import Goal, Profile
from memento.routers.timeline import check_on_grid
from memento.schemas import GoalIn, GoalOut

router = APIRouter(prefix="/api/goals", tags=["goals"])


def _goal_out(goal: Goal, profile: Profile, today: date) -> GoalOut:
    index = weeks.week_of(profile.birth_date, goal.target_date)
    return GoalOut(
        id=goal.id,
        title=goal.title,
        note=goal.note,
        target_date=goal.target_date,
        status=goal.status,
        index=index,
        weeks_left=index - weeks.week_of(profile.birth_date, today),
        days_left=(goal.target_date - today).days,
        closed_on=goal.closed_on,
        overdue=goal.status == "open" and goal.target_date < today,
    )


def list_goals(session: Session, profile: Profile, today: date) -> list[GoalOut]:
    goals = session.scalars(select(Goal).order_by(Goal.target_date, Goal.id)).all()
    return [_goal_out(goal, profile, today) for goal in goals]


def _apply(goal: Goal, body: GoalIn, today: date) -> None:
    goal.title = body.title
    goal.note = body.note
    goal.target_date = body.target_date
    if body.status == "open":
        goal.closed_on = None
    elif goal.status != body.status or goal.closed_on is None:
        # Newly done or dropped: remember when. Editing a closed goal keeps its date.
        goal.closed_on = today
    goal.status = body.status


def _get(session: Session, goal_id: int) -> Goal:
    goal = session.get(Goal, goal_id)
    if goal is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "goal not found")
    return goal


@router.get("")
def read_goals(profile: ProfileDep, session: SessionDep, today: TodayDep) -> list[GoalOut]:
    return list_goals(session, profile, today)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_goal(body: GoalIn, profile: ProfileDep, session: SessionDep, today: TodayDep) -> GoalOut:
    check_on_grid(body.target_date, profile)
    goal = Goal()
    _apply(goal, body, today)
    session.add(goal)
    session.commit()
    return _goal_out(goal, profile, today)


@router.put("/{goal_id}")
def update_goal(
    goal_id: ItemId, body: GoalIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> GoalOut:
    check_on_grid(body.target_date, profile)
    goal = _get(session, goal_id)
    _apply(goal, body, today)
    session.commit()
    return _goal_out(goal, profile, today)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: ItemId, session: SessionDep) -> Response:
    session.delete(_get(session, goal_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
