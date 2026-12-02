from __future__ import annotations

from app.modules.channel.application.dtos.channel_conversation_dtos import (
    ChannelConversationDTO,
    ResolveChannelConversationInput,
)
from app.modules.channel.application.ports.conversation_port import (
    ConversationPort,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.modules.channel.domain.exceptions import (
    DuplicateChannelConversationError,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)


class ResolveChannelConversationUseCase:
    """Resolve an external chat binding, creating conversation and binding if needed."""

    def __init__(
        self,
        uow: ChannelUnitOfWork,
        conversation_port: ConversationPort,
    ) -> None:
        self._uow = uow
        self._conversations = conversation_port

    async def execute(
        self,
        command: ResolveChannelConversationInput,
    ) -> ChannelConversationDTO:
        external_ref = ExternalChatRef(
            channel=command.channel,
            channel_chat_id=command.channel_chat_id,
            channel_thread_id=command.channel_thread_id,
        )

        async with self._uow:
            existing = await self._uow.channel_conversations.get_by_external_ref(
                external_ref
            )
            if existing is not None:
                return ChannelConversationDTO.from_entity(existing)

            conversation_id = await self._conversations.create_conversation(
                user_id=command.user_id,
                title=command.conversation_title,
            )

            binding = ChannelConversation.bind(
                conversation_id=conversation_id,
                external_ref=external_ref,
            )

            try:
                created = await self._uow.channel_conversations.add(binding)
            except DuplicateChannelConversationError:
                # A concurrent request bound the same external chat first; the
                # unique constraint guarantees a single canonical binding.
                concurrent = (
                    await self._uow.channel_conversations.get_by_external_ref(
                        external_ref
                    )
                )
                if concurrent is None:
                    raise
                await self._conversations.delete_conversation(conversation_id)
                return ChannelConversationDTO.from_entity(concurrent)

            await self._uow.commit()

        return ChannelConversationDTO.from_entity(created)
