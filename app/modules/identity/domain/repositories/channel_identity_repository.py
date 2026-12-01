from __future__ import annotations

from abc import ABC, abstractmethod

from app.modules.identity.domain.entities.channel_identity import (
    ChannelIdentity,
)
from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)
from app.modules.identity.domain.value_objects.user_id import UserId
from app.shared.domain.enums.channel_type import ChannelType


class ChannelIdentityRepository(ABC):
    """Domain persistence contract for the ChannelIdentity aggregate."""

    @abstractmethod
    async def get_by_id(self, identity_id: int) -> ChannelIdentity | None:
        """Retrieve a channel identity by its internal ID."""

    @abstractmethod
    async def get_by_user_id(
        self,
        user_id: UserId,
    ) -> list[ChannelIdentity]:
        """Retrieve all channel identities linked to an internal user."""

    @abstractmethod
    async def get_by_channel_user(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> ChannelIdentity | None:
        """Retrieve a channel identity by external channel and account ID."""

    @abstractmethod
    async def exists(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> bool:
        """Check whether an external channel identity is already linked."""

    @abstractmethod
    async def add(self, identity: ChannelIdentity) -> ChannelIdentity:
        """Persist a new channel identity."""

    @abstractmethod
    async def update(self, identity: ChannelIdentity) -> ChannelIdentity:
        """Persist updates to an existing channel identity."""

    @abstractmethod
    async def delete(self, identity_id: int) -> None:
        """Delete a channel identity by its internal ID."""
