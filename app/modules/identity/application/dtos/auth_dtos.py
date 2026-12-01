from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.modules.identity.application.dtos.user_dtos import UserDTO


class RegisterUserInput(BaseModel):
    """Input DTO for password-based user registration."""

    model_config = ConfigDict(frozen=True)

    email: str
    password: str
    display_name: str | None = None


class AuthenticateUserInput(BaseModel):
    """Input DTO for email/password authentication."""

    model_config = ConfigDict(frozen=True)

    email: str
    password: str


class AuthenticatedUserDTO(BaseModel):
    """Output DTO returned after successful login."""

    model_config = ConfigDict(frozen=True)

    user: UserDTO
    access_token: str
    token_type: str = "bearer"
