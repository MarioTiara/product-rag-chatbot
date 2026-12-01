from abc import ABC, abstractmethod
from uuid import UUID

from app.modules.channel.domain.entities.channel_conversation import ChannelConversation



class ChannelConversationRepository(ABC):
    @abstractmethod
    async def create(
        self,
        channel_conversation: ChannelConversation,
    ) -> ChannelConversation:
        pass

    @abstractmethod
    async def get_by_id(
        self,
        channel_conversation_id: UUID,
    ) -> ChannelConversation | None:
        pass

    @abstractmethod
    async def get_by_channel_chat_id(
        self,
        channel: str,
        channel_chat_id: str,
    ) -> ChannelConversation | None:
        pass