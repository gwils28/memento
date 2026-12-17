"""Shared FastAPI dependencies."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from memento.config import Settings, get_settings
from memento.db import get_session
from memento.models import PROFILE_ID, Profile


def get_today(settings: Annotated[Settings, Depends(get_settings)]) -> date:
    """The current day in the configured time zone, never the server's or browser's."""
    return datetime.now(ZoneInfo(settings.tz)).date()


def get_profile(session: Annotated[Session, Depends(get_session)]) -> Profile:
    profile = session.get(Profile, PROFILE_ID)
    if profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "profile not set")
    return profile


SessionDep = Annotated[Session, Depends(get_session)]
TodayDep = Annotated[date, Depends(get_today)]
ProfileDep = Annotated[Profile, Depends(get_profile)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
