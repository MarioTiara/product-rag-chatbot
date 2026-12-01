from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)
from app.modules.identity.domain.value_objects.user_id import UserId
from app.shared.domain.enums.channel_type import ChannelType


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(slots=True)
class ChannelIdentity:
    """Aggregate root mapping an external channel account to an internal User."""

    id: int | None
    user_id: UserId
    channel: ChannelType
    channel_user_id: ChannelUserId
    created_at: datetime

    @classmethod
    def link(
        cls,
        *,
        user_id: UserId,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
        created_at: datetime | None = None,
    ) -> ChannelIdentity:
        """Create a new link between an internal user and external channel account."""
        return cls(
            id=None,
            user_id=user_id,
            channel=channel,
            channel_user_id=channel_user_id,
            created_at=created_at or _utc_now(),
        )

    def belongs_to(self, user_id: UserId) -> bool:
        """Return True if this channel identity belongs to the given user."""
        return self.user_id == user_id

    def matches_external(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> bool:
        """Return True if this identity matches the external channel account."""
        return (
            self.channel == channel
            and self.channel_user_id == channel_user_id
        )

    def reassign_user(self, new_user_id: UserId) -> None:
        """Re-link this external channel account to a different internal user."""
        self.user_id = new_user_id
