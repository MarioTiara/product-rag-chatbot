from __future__ import annotations

from app.modules.channel.application.dtos.channel_conversation_dtos import (
    ClearChannelConversationInput,
)
from app.modules.channel.application.exceptions import (
    ChannelConversationAccessDeniedError,
)
from app.modules.channel.application.ports.conversation_port import (
    ConversationPort,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.domain.exceptions import (
    ChannelConversationNotFoundError,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)


class ClearChannelConversationUseCase:
    """Unbind an external chat and delete its linked internal conversation."""

    def __init__(
        self,
        uow: ChannelUnitOfWork,
        conversation_port: ConversationPort,
    ) -> None:
        self._uow = uow
        self._conversations = conversation_port

    async def execute(self, command: ClearChannelConversationInput) -> None:
        external_ref = ExternalChatRef(
            channel=command.channel,
            channel_chat_id=command.channel_chat_id,
            channel_thread_id=command.channel_thread_id,
        )

        async with self._uow:
            binding = await self._uow.channel_conversations.get_by_external_ref(
                external_ref
            )
            if binding is None:
                raise ChannelConversationNotFoundError(
                    "Channel conversation not found."
                )

            accessible = await self._conversations.is_accessible_by(
                conversation_id=binding.conversation_id,
                user_id=command.actor_user_id,
            )
            if not accessible:
                raise ChannelConversationAccessDeniedError(
                    "Conversation does not belong to this user."
                )

            assert binding.id is not None
            await self._uow.channel_conversations.delete(binding.id)
            await self._conversations.delete_conversation(
                binding.conversation_id
            )
            await self._uow.commit()
