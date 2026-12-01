from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.identity.domain.entities.user import User


class UserDTO(BaseModel):
    """External representation of a User without sensitive credentials."""

    model_config = ConfigDict(frozen=True)

    id: str
    display_name: str | None = None
    email: str | None = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, user: User) -> UserDTO:
        return cls(
            id=user.id.value,
            display_name=user.display_name,
            email=user.email.value if user.email is not None else None,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )


class CreateUserInput(BaseModel):
    """Input DTO for creating a passwordless/external user."""

    model_config = ConfigDict(frozen=True)

    display_name: str | None = None
    email: str | None = None


class UpdateUserInput(BaseModel):
    """Input DTO for updating user profile attributes."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    display_name: str | None = None
    email: str | None = None
    update_display_name: bool = True
    update_email: bool = True
