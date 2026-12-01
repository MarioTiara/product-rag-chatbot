from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.modules.identity.domain.exceptions import (
    InactiveUserError,
    InvalidDisplayNameError,
    InvalidPasswordHashError,
)
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.password_hash import PasswordHash
from app.modules.identity.domain.value_objects.user_id import UserId


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _normalize_display_name(display_name: str | None) -> str | None:
    if display_name is None:
        return None

    if not isinstance(display_name, str):
        raise InvalidDisplayNameError("Display name must be a string.")

    cleaned = display_name.strip()
    if not cleaned:
        return None

    if len(cleaned) > 255:
        raise InvalidDisplayNameError(
            "Display name cannot exceed 255 characters."
        )

    return cleaned


@dataclass(slots=True)
class User:
    """User aggregate root owning identity profile, credentials, and lifecycle."""

    id: UserId
    display_name: str | None
    email: Email | None
    password_hash: PasswordHash | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        self.display_name = _normalize_display_name(self.display_name)
        if not isinstance(self.is_active, bool):
            raise ValueError("is_active must be a boolean.")

    @classmethod
    def register(
        cls,
        *,
        email: Email,
        password_hash: PasswordHash,
        display_name: str | None = None,
        user_id: UserId | None = None,
        now: datetime | None = None,
    ) -> User:
        """Create a new password-authenticated active user."""
        timestamp = now or _utc_now()
        return cls(
            id=user_id or UserId.generate(),
            display_name=display_name,
            email=email,
            password_hash=password_hash,
            is_active=True,
            created_at=timestamp,
            updated_at=timestamp,
        )

    @classmethod
    def create_external(
        cls,
        *,
        display_name: str | None = None,
        email: Email | None = None,
        user_id: UserId | None = None,
        now: datetime | None = None,
    ) -> User:
        """Create a user without local password credentials (e.g., channel user)."""
        timestamp = now or _utc_now()
        return cls(
            id=user_id or UserId.generate(),
            display_name=display_name,
            email=email,
            password_hash=None,
            is_active=True,
            created_at=timestamp,
            updated_at=timestamp,
        )

    def change_display_name(
        self,
        display_name: str | None,
        *,
        now: datetime | None = None,
    ) -> None:
        """Update or clear the user's display name."""
        self.display_name = _normalize_display_name(display_name)
        self.updated_at = now or _utc_now()

    def change_email(
        self,
        email: Email | None,
        *,
        now: datetime | None = None,
    ) -> None:
        """Update or clear the user's email address."""
        self.email = email
        self.updated_at = now or _utc_now()

    def change_password_hash(
        self,
        new_password_hash: PasswordHash,
        *,
        now: datetime | None = None,
    ) -> None:
        """Replace the stored password hash for an active user."""
        if not self.is_active:
            raise InactiveUserError(
                "Inactive users cannot change their password."
            )

        self.password_hash = new_password_hash
        self.updated_at = now or _utc_now()

    def deactivate(self, *, now: datetime | None = None) -> None:
        """Mark the user account as inactive."""
        if not self.is_active:
            return
        self.is_active = False
        self.updated_at = now or _utc_now()

    def activate(self, *, now: datetime | None = None) -> None:
        """Reactivate a deactivated user account."""
        if self.is_active:
            return
        self.is_active = True
        self.updated_at = now or _utc_now()

    def ensure_can_authenticate(self) -> PasswordHash:
        """Verify user eligibility for password authentication and return its hash."""
        if not self.is_active:
            raise InactiveUserError("User account is inactive.")

        if self.password_hash is None:
            raise InvalidPasswordHashError(
                "User does not have password credentials configured."
            )

        return self.password_hash
