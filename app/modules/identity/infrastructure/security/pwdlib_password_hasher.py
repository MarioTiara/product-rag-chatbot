from __future__ import annotations

from pwdlib import PasswordHash as PwdlibPasswordHash

from app.modules.identity.application.ports.password_hasher import (
    PasswordHasher,
)


class PwdlibPasswordHasher(PasswordHasher):
    """PasswordHasher implementation backed by pwdlib (Argon2/bcrypt)."""

    def __init__(self, hasher: PwdlibPasswordHash | None = None) -> None:
        self._hasher = hasher or PwdlibPasswordHash.recommended()

    def hash(self, plain_password: str) -> str:
        return self._hasher.hash(plain_password)

    def verify(self, plain_password: str, password_hash: str) -> bool:
        try:
            return self._hasher.verify(plain_password, password_hash)
        except Exception:
            return False
