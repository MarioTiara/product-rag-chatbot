from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.identity.application.dtos import (
    ChannelIdentityDTO,
    UserDTO,
)
from app.shared.domain.enums.channel_type import ChannelType


class RegisterUserRequest(BaseModel):
    """HTTP request to register a password-authenticated user."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=255)
    display_name: str | None = Field(default=None, max_length=255)


class UserResponse(BaseModel):
    """HTTP representation of a user without sensitive credentials."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    display_name: str | None = None
    email: str | None = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_dto(cls, user: UserDTO) -> UserResponse:
        return cls(
            id=user.id,
            display_name=user.display_name,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )


class TokenResponse(BaseModel):
    """OAuth2-compatible access token response."""

    access_token: str
    token_type: str = "bearer"


class LinkChannelIdentityRequest(BaseModel):
    """HTTP request to link an external channel account to a user."""

    channel: ChannelType
    channel_user_id: str = Field(..., min_length=1, max_length=255)

    @field_validator("channel_user_id", mode="before")
    @classmethod
    def strip_channel_user_id(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class ChannelIdentityResponse(BaseModel):
    """HTTP representation of a linked channel identity."""

    id: int | None = None
    user_id: str
    channel: ChannelType
    channel_user_id: str
    created_at: datetime

    @classmethod
    def from_dto(
        cls,
        identity: ChannelIdentityDTO,
    ) -> ChannelIdentityResponse:
        return cls(
            id=identity.id,
            user_id=identity.user_id,
            channel=identity.channel.value,
            channel_user_id=identity.channel_user_id,
            created_at=identity.created_at,
        )


class ChangePasswordRequest(BaseModel):
    """HTTP request to change the authenticated user's password."""

    current_password: str = Field(..., min_length=1, max_length=255)
    new_password: str = Field(..., min_length=1, max_length=255)
