from abc import ABC, abstractmethod
from uuid import UUID

from app.modules.channel.domain.entities.channel_message import ChannelMessage


class ChannelMessageRepository(ABC):

    @abstractmethod
    async def create(
        self,
        channel_message: ChannelMessage,
    ) -> ChannelMessage:
        pass

    @abstractmethod
    async def get_by_id(
        self,
        channel_message_id: UUID,
    ) -> ChannelMessage | None:
        pass

    @abstractmethod
    async def update(
        self,
        channel_message: ChannelMessage,
    ) -> ChannelMessage:
        pass

    @abstractmethod
    async def get_by_channel_message_id(
        self,
        channel_message_id: str,
    ) -> ChannelMessage | None:
        pass