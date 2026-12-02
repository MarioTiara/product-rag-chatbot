from __future__ import annotations

from app.modules.channel.application.dtos.channel_message_dtos import (
    DeliveryRecordDTO,
    RecordIncomingChannelMessageInput,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.exceptions import (
    ChannelConversationNotFoundError,
    DuplicateChannelMessageError,
)


class RecordIncomingChannelMessageUseCase:
    """Record the mapping between an inbound external and internal message."""

    def __init__(self, uow: ChannelUnitOfWork) -> None:
        self._uow = uow

    async def execute(
        self,
        command: RecordIncomingChannelMessageInput,
    ) -> DeliveryRecordDTO:
        async with self._uow:
            binding = await self._uow.channel_conversations.get_by_id(
                command.channel_conversation_id
            )
            if binding is None:
                raise ChannelConversationNotFoundError(
                    "Channel conversation not found."
                )

            existing = await self._uow.channel_messages.get_by_external_message(
                channel_conversation_id=command.channel_conversation_id,
                channel_message_id=command.channel_message_id,
            )
            if existing is not None:
                # Idempotent inbound webhook replay.
                return DeliveryRecordDTO.from_entity(existing)

            message = ChannelMessage.record_incoming(
                internal_message_id=command.internal_message_id,
                channel_conversation_id=command.channel_conversation_id,
                channel_message_id=command.channel_message_id,
                message_type=command.message_type,
            )

            try:
                created = await self._uow.channel_messages.add(message)
            except DuplicateChannelMessageError:
                concurrent = (
                    await self._uow.channel_messages.get_by_external_message(
                        channel_conversation_id=command.channel_conversation_id,
                        channel_message_id=command.channel_message_id,
                    )
                )
                if concurrent is None:
                    raise
                return DeliveryRecordDTO.from_entity(concurrent)

            await self._uow.commit()

        return DeliveryRecordDTO.from_entity(created)
