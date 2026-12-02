from __future__ import annotations

from app.modules.channel.application.dtos.channel_message_dtos import (
    DeliveryRecordDTO,
    RecordOutboundDeliveryInput,
)
from app.modules.channel.application.ports.unit_of_work import ChannelUnitOfWork
from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.exceptions import (
    ChannelConversationNotFoundError,
    InvalidDeliveryTransitionError,
)


class RecordOutboundDeliveryUseCase:
    """Record or advance the delivery lifecycle of an outbound channel message."""

    def __init__(self, uow: ChannelUnitOfWork) -> None:
        self._uow = uow

    async def execute(
        self,
        command: RecordOutboundDeliveryInput,
    ) -> DeliveryRecordDTO:
        if command.delivery_status not in (
            DeliveryStatus.SENT,
            DeliveryStatus.FAILED,
        ):
            raise InvalidDeliveryTransitionError(
                "Outbound delivery status must be 'sent' or 'failed'."
            )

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
                updated = self._apply_transition(
                    existing,
                    command.delivery_status,
                    channel_message_id=command.channel_message_id,
                )
                if updated is existing:
                    return DeliveryRecordDTO.from_entity(existing)
                persisted = await self._uow.channel_messages.update(updated)
                await self._uow.commit()
                return DeliveryRecordDTO.from_entity(persisted)

            message = ChannelMessage.record_outgoing(
                internal_message_id=command.internal_message_id,
                channel_conversation_id=command.channel_conversation_id,
                message_type=command.message_type,
            )
            message = self._apply_transition(
                message,
                command.delivery_status,
                channel_message_id=command.channel_message_id,
            )
            created = await self._uow.channel_messages.add(message)
            await self._uow.commit()

        return DeliveryRecordDTO.from_entity(created)

    @staticmethod
    def _apply_transition(
        message: ChannelMessage,
        target: DeliveryStatus,
        *,
        channel_message_id: str | None = None,
    ) -> ChannelMessage:
        if message.delivery_status == target:
            return message

        if target == DeliveryStatus.SENT:
            if channel_message_id is None:
                raise InvalidDeliveryTransitionError(
                    "Sent messages require a channel message ID."
                )
            return message.mark_as_sent(channel_message_id)

        if target == DeliveryStatus.FAILED:
            return message.mark_as_failed()

        raise InvalidDeliveryTransitionError(
            f"Cannot transition delivery to '{target.value}'."
        )
