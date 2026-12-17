"""Single-password access: argon2 hash from the environment, signed session cookie."""

from __future__ import annotations

import getpass
import threading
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
    """Refuse logins after too many recent failed attempts.

    One user, one password: the limit is global rather than per client address, so it
    cannot be bypassed by changing address. An attempt is counted before the (slow)
    hash check and under a lock, so a burst of parallel requests cannot slip through.
    It lives in memory and resets on restart.
    """

    def __init__(self, max_failures: int = MAX_FAILURES, window: float = WINDOW_SECONDS) -> None:
        self.max_failures = max_failures
        self.window = window
        self._attempts: deque[float] = deque()
        self._lock = threading.Lock()

    def try_acquire(self, now: float | None = None) -> bool:
        """Count one attempt. False when the limit is already reached."""
        now = time.monotonic() if now is None else now
        with self._lock:
            while self._attempts and now - self._attempts[0] > self.window:
                self._attempts.popleft()
            if len(self._attempts) >= self.max_failures:
                return False
            self._attempts.append(now)
            return True

    def reset(self) -> None:
        """Forget past attempts, after a successful login."""
        with self._lock:
            self._attempts.clear()


def require_auth(request: Request) -> None:
    if not request.session.get(SESSION_KEY):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "authentication required")


if __name__ == "__main__":
    first = getpass.getpass("Password: ")
    if first != getpass.getpass("Again: "):
        raise SystemExit("passwords do not match")
    print(hash_password(first))
