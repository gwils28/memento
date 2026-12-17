"""Write .env: ask for the access password, store only its argon2 hash, and generate
the session secret and the database password.

Run with `make setup` (it needs the backend environment for argon2).
"""

from __future__ import annotations

import getpass
import os
import secrets
import sys
from pathlib import Path

from memento.auth import hash_password

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def main() -> None:
    if ENV_FILE.exists():
        sys.exit(".env already exists: move it away first to start over.")
    password = getpass.getpass("Access password: ")
    if not password or password != getpass.getpass("Again: "):
        sys.exit("Passwords are empty or do not match.")
    lines = [
        # Single quotes: the hash contains `$`, which compose would interpolate.
        f"MEMENTO_PASSWORD_HASH='{hash_password(password)}'",
        f"MEMENTO_SECRET_KEY='{secrets.token_hex(32)}'",
        f"MEMENTO_DB_PASSWORD='{secrets.token_hex(16)}'",
        "MEMENTO_TZ=Europe/Paris",
        "MEMENTO_BIND=127.0.0.1",
        "MEMENTO_PORT=8090",
    ]
    descriptor = os.open(ENV_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print(".env written. Start the application with: make up")


if __name__ == "__main__":
    main()
