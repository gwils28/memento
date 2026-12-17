"""Single-password access: argon2 hash from the environment, signed session cookie."""

from __future__ import annotations

import getpass
import time
from collections import deque

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import HTTPException, Request, status

SESSION_KEY = "authenticated"
MAX_FAILURES = 5
WINDOW_SECONDS = 300

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


class LoginThrottle:
    """Refuse logins after too many recent failures.

    One user, one password: the limit is global rather than per client address, so it
    cannot be bypassed by changing address. It lives in memory and resets on restart.
    """

    def __init__(self, max_failures: int = MAX_FAILURES, window: float = WINDOW_SECONDS) -> None:
        self.max_failures = max_failures
        self.window = window
        self._failures: deque[float] = deque()

    def _prune(self, now: float) -> None:
        while self._failures and now - self._failures[0] > self.window:
            self._failures.popleft()

    def blocked(self, now: float | None = None) -> bool:
        self._prune(time.monotonic() if now is None else now)
        return len(self._failures) >= self.max_failures

    def record_failure(self, now: float | None = None) -> None:
        self._failures.append(time.monotonic() if now is None else now)

    def reset(self) -> None:
        self._failures.clear()


def require_auth(request: Request) -> None:
    if not request.session.get(SESSION_KEY):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "authentication required")


if __name__ == "__main__":
    first = getpass.getpass("Password: ")
    if first != getpass.getpass("Again: "):
        raise SystemExit("passwords do not match")
    print(hash_password(first))
