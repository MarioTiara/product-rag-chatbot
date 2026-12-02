from __future__ import annotations

from app.modules.channel.application.dtos.channel_conversation_dtos import (
    ChannelConversationDTO,
    ClearChannelConversationInput,
    ResolveChannelConversationInput,
)
from app.modules.channel.application.ports.conversation_port import (
    ConversationPort,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.application.use_cases.clear_channel_conversation import (
    ClearChannelConversationUseCase,
)
from app.modules.channel.application.use_cases.resolve_channel_conversation import (
    ResolveChannelConversationUseCase,
)


class ChannelRoutingService:
    """Application service for channel conversation binding lifecycle."""

    def __init__(
        self,
        uow: ChannelUnitOfWork,
        conversation_port: ConversationPort,
    ) -> None:
        self._resolve = ResolveChannelConversationUseCase(
            uow=uow,
            conversation_port=conversation_port,
        )
        self._clear = ClearChannelConversationUseCase(
            uow=uow,
            conversation_port=conversation_port,
        )

    async def resolve_channel_conversation(
        self,
        command: ResolveChannelConversationInput,
    ) -> ChannelConversationDTO:
        return await self._resolve.execute(command)

    async def clear_channel_conversation(
        self,
        command: ClearChannelConversationInput,
    ) -> None:
        await self._clear.execute(command)
