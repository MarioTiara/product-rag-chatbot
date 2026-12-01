from __future__ import annotations

from abc import ABC, abstractmethod


class PasswordHasher(ABC):
    """Application port for password hashing and verification."""

    @abstractmethod
    def hash(self, plain_password: str) -> str:
        """Hash a plaintext password into a secure encoded hash."""

    @abstractmethod
    def verify(self, plain_password: str, password_hash: str) -> bool:
        """Verify a plaintext password against an existing hash."""
