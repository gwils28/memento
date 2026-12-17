from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, status

from memento.auth import SESSION_KEY, LoginThrottle, verify_password
from memento.deps import SettingsDep
from memento.schemas import AuthOut, LoginIn

router = APIRouter(prefix="/api/auth", tags=["auth"])
throttle = LoginThrottle()


@router.post("/login")
def login(body: LoginIn, request: Request, settings: SettingsDep) -> AuthOut:
    if throttle.blocked():
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "too many attempts, retry later")
    if not verify_password(body.password, settings.password_hash):
        throttle.record_failure()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "wrong password")
    throttle.reset()
    request.session[SESSION_KEY] = True
    return AuthOut(authenticated=True)


@router.post("/logout")
def logout(request: Request) -> AuthOut:
    request.session.clear()
    return AuthOut(authenticated=False)


@router.get("/me")
def me(request: Request) -> AuthOut:
    return AuthOut(authenticated=bool(request.session.get(SESSION_KEY)))
