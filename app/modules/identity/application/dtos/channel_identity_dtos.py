from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.identity.domain.entities.channel_identity import (
    ChannelIdentity,
)
from app.shared.domain.enums.channel_type import ChannelType


class ChannelIdentityDTO(BaseModel):
    """External representation of a ChannelIdentity."""

    model_config = ConfigDict(frozen=True)

    id: int | None = None
    user_id: str
    channel: ChannelType
    channel_user_id: str
    created_at: datetime

    @classmethod
    def from_entity(cls, identity: ChannelIdentity) -> ChannelIdentityDTO:
        return cls(
            id=identity.id,
            user_id=identity.user_id.value,
            channel=identity.channel,
            channel_user_id=identity.channel_user_id.value,
            created_at=identity.created_at,
        )


class LinkChannelIdentityInput(BaseModel):
    """Input DTO for linking an external channel account to an internal user."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    channel: ChannelType
    channel_user_id: str


class ResolveChannelIdentityInput(BaseModel):
    """Input DTO for resolving an internal user from a channel identity."""

    model_config = ConfigDict(frozen=True)

    channel: ChannelType
    channel_user_id: str
