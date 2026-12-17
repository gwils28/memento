"""Weekly journal: one note and mood per week of life, never for a future week."""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from memento import weeks
from memento.deps import ItemId, ProfileDep, SessionDep, TodayDep
from memento.journal import streak
from memento.models import JournalEntry, Profile
from memento.schemas import JournalIn, JournalMark, JournalOut, Reminder

router = APIRouter(prefix="/api/journal", tags=["journal"])


def list_marks(session: Session) -> list[JournalMark]:
    rows = session.execute(
        select(JournalEntry.week_index, JournalEntry.mood).order_by(JournalEntry.week_index)
    )
    return [JournalMark(index=index, mood=mood) for index, mood in rows]


def reminder(marks: list[JournalMark], current_index: int) -> Reminder:
    written = {mark.index for mark in marks}
    return Reminder(
        current_week_done=current_index in written, streak=streak(written, current_index)
    )


def _entry_out(entry: JournalEntry, profile: Profile) -> JournalOut:
    start, end = weeks.week_range(profile.birth_date, entry.week_index)
    return JournalOut(
        week_index=entry.week_index,
        note=entry.note,
        mood=entry.mood,
        start=start,
        end=end - timedelta(days=1),
        updated_at=entry.updated_at,
    )


def _get(session: Session, week_index: int) -> JournalEntry:
    entry = session.get(JournalEntry, week_index)
    if entry is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "no entry for this week")
    return entry


@router.get("")
def read_entries(profile: ProfileDep, session: SessionDep) -> list[JournalOut]:
    entries = session.scalars(select(JournalEntry).order_by(JournalEntry.week_index.desc()))
    return [_entry_out(entry, profile) for entry in entries]


@router.get("/{week_index}")
def read_entry(week_index: ItemId, profile: ProfileDep, session: SessionDep) -> JournalOut:
    return _entry_out(_get(session, week_index), profile)


@router.put("/{week_index}")
def write_entry(
    week_index: ItemId, body: JournalIn, profile: ProfileDep, session: SessionDep, today: TodayDep
) -> JournalOut:
    current = weeks.week_of(profile.birth_date, today)
    if not 0 <= week_index <= current:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "journal entries are for weeks already started",
        )
    # One statement, so that two saves of the same new week cannot collide.
    values = {"note": body.note, "mood": body.mood}
    session.execute(
        insert(JournalEntry)
        .values(week_index=week_index, **values)
        .on_conflict_do_update(
            index_elements=[JournalEntry.week_index], set_={**values, "updated_at": func.now()}
        )
    )
    session.commit()
    entry = _get(session, week_index)
    return _entry_out(entry, profile)


@router.delete("/{week_index}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(week_index: ItemId, session: SessionDep) -> Response:
    session.delete(_get(session, week_index))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
