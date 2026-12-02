from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.exceptions import (
    DuplicateChannelConversationError,
    DuplicateChannelMessageError,
)
from app.modules.channel.domain.repositories.channel_conversation_repository import (
    ChannelConversationRepository,
)
from app.modules.channel.domain.repositories.channel_message_repository import (
    ChannelMessageRepository,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)


def utc_now() -> datetime:
    return datetime(2026, 1, 1, tzinfo=timezone.utc)


class InMemoryChannelConversationRepository(ChannelConversationRepository):
    def __init__(self) -> None:
        self.items: dict[int, ChannelConversation] = {}
        self._next_id = 1

    async def get_by_id(
        self,
        channel_conversation_id: int,
    ) -> ChannelConversation | None:
        return self.items.get(channel_conversation_id)

    async def get_by_external_ref(
        self,
        external_ref: ExternalChatRef,
    ) -> ChannelConversation | None:
        for item in self.items.values():
            if item.external_ref == external_ref:
                return item
        return None

    async def list_by_conversation(
        self,
        conversation_id: str,
    ) -> list[ChannelConversation]:
        return [
            item
            for item in self.items.values()
            if item.conversation_id == conversation_id
        ]

    async def add(
        self,
        channel_conversation: ChannelConversation,
    ) -> ChannelConversation:
        if await self.get_by_external_ref(
            channel_conversation.external_ref
        ) is not None:
            raise DuplicateChannelConversationError("already bound")

        stored = ChannelConversation(
            id=self._next_id,
            conversation_id=channel_conversation.conversation_id,
            channel=channel_conversation.channel,
            channel_chat_id=channel_conversation.channel_chat_id,
            channel_thread_id=channel_conversation.channel_thread_id,
            created_at=channel_conversation.created_at,
        )
        self.items[self._next_id] = stored
        self._next_id += 1
        return stored

    async def delete(self, channel_conversation_id: int) -> None:
        self.items.pop(channel_conversation_id, None)


class InMemoryChannelMessageRepository(ChannelMessageRepository):
    def __init__(self) -> None:
        self.items: dict[int, ChannelMessage] = {}
        self._next_id = 1

    async def get_by_id(self, channel_message_id: int) -> ChannelMessage | None:
        return self.items.get(channel_message_id)

    async def get_by_external_message(
        self,
        *,
        channel_conversation_id: int,
        channel_message_id: str,
    ) -> ChannelMessage | None:
        for item in self.items.values():
            if (
                item.channel_conversation_id == channel_conversation_id
                and item.channel_message_id == channel_message_id
            ):
                return item
        return None

    async def list_by_conversation(
        self,
        channel_conversation_id: int,
        *,
        limit: int = 100,
    ) -> list[ChannelMessage]:
        return [
            item
            for item in self.items.values()
            if item.channel_conversation_id == channel_conversation_id
        ][:limit]

    async def list_by_internal_message(
        self,
        internal_message_id: str,
    ) -> list[ChannelMessage]:
        return [
            item
            for item in self.items.values()
            if item.internal_message_id == internal_message_id
        ]

    async def add(self, channel_message: ChannelMessage) -> ChannelMessage:
        if (
            channel_message.channel_message_id is not None
            and await self.get_by_external_message(
                channel_conversation_id=channel_message.channel_conversation_id,
                channel_message_id=channel_message.channel_message_id,
            )
            is not None
        ):
            raise DuplicateChannelMessageError("duplicate")

        stored = ChannelMessage(
            id=self._next_id,
            internal_message_id=channel_message.internal_message_id,
            channel_conversation_id=channel_message.channel_conversation_id,
            channel_message_id=channel_message.channel_message_id,
            message_type=channel_message.message_type,
            direction=channel_message.direction,
            delivery_status=channel_message.delivery_status,
            created_at=channel_message.created_at,
        )
        self.items[self._next_id] = stored
        self._next_id += 1
        return stored

    async def update(self, channel_message: ChannelMessage) -> ChannelMessage:
        assert channel_message.id is not None
        self.items[channel_message.id] = channel_message
        return channel_message


class InMemoryChannelUnitOfWork:
    def __init__(self) -> None:
        self.channel_conversations = InMemoryChannelConversationRepository()
        self.channel_messages = InMemoryChannelMessageRepository()
        self.commits = 0
        self.rollbacks = 0

    async def __aenter__(self) -> InMemoryChannelUnitOfWork:
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None:
            await self.rollback()

    async def commit(self) -> None:
        self.commits += 1

    async def rollback(self) -> None:
        self.rollbacks += 1


class FakeConversationPort:
    def __init__(self) -> None:
        self.created: list[tuple[str | None, str | None]] = []
        self.deleted: list[str] = []
        self.accessible = True

    async def create_conversation(
        self,
        *,
        user_id: str | None,
        title: str | None,
    ) -> str:
        self.created.append((user_id, title))
        return f"conversation-{len(self.created)}"

    async def delete_conversation(self, conversation_id: str) -> bool:
        self.deleted.append(conversation_id)
        return True

    async def is_accessible_by(
        self,
        *,
        conversation_id: str,
        user_id: str | None,
    ) -> bool:
        return self.accessible


def run(coro):
    return asyncio.run(coro)


def test_resolve_creates_conversation_and_binding() -> None:
    from app.modules.channel.application.dtos import (
        ResolveChannelConversationInput,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )

    uow = InMemoryChannelUnitOfWork()
    conversations = FakeConversationPort()
    service = ChannelRoutingService(uow=uow, conversation_port=conversations)

    binding = run(
        service.resolve_channel_conversation(
            ResolveChannelConversationInput(
                channel="telegram",
                channel_chat_id="chat-1",
                channel_thread_id="7",
                conversation_title="hello",
                user_id="user-1",
            )
        )
    )

    assert binding.id == 1
    assert binding.conversation_id == "conversation-1"
    assert binding.channel_thread_id == "7"
    assert conversations.created == [("user-1", "hello")]
    assert uow.commits == 1


def test_resolve_is_idempotent_for_same_external_chat() -> None:
    from app.modules.channel.application.dtos import (
        ResolveChannelConversationInput,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )

    uow = InMemoryChannelUnitOfWork()
    conversations = FakeConversationPort()
    service = ChannelRoutingService(uow=uow, conversation_port=conversations)

    command = ResolveChannelConversationInput(
        channel="telegram",
        channel_chat_id="chat-1",
    )
    first = run(service.resolve_channel_conversation(command))
    second = run(service.resolve_channel_conversation(command))

    assert first.id == second.id
    assert len(conversations.created) == 1


def test_clear_deletes_binding_and_conversation() -> None:
    from app.modules.channel.application.dtos import (
        ClearChannelConversationInput,
        ResolveChannelConversationInput,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )

    uow = InMemoryChannelUnitOfWork()
    conversations = FakeConversationPort()
    service = ChannelRoutingService(uow=uow, conversation_port=conversations)

    run(
        service.resolve_channel_conversation(
            ResolveChannelConversationInput(
                channel="telegram",
                channel_chat_id="chat-1",
            )
        )
    )
    run(
        service.clear_channel_conversation(
            ClearChannelConversationInput(
                channel="telegram",
                channel_chat_id="chat-1",
                actor_user_id="user-1",
            )
        )
    )

    assert uow.channel_conversations.items == {}
    assert conversations.deleted == ["conversation-1"]


def test_clear_rejects_inaccessible_conversation() -> None:
    from app.modules.channel.application.dtos import (
        ClearChannelConversationInput,
        ResolveChannelConversationInput,
    )
    from app.modules.channel.application.exceptions import (
        ChannelConversationAccessDeniedError,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )

    uow = InMemoryChannelUnitOfWork()
    conversations = FakeConversationPort()
    service = ChannelRoutingService(uow=uow, conversation_port=conversations)

    run(
        service.resolve_channel_conversation(
            ResolveChannelConversationInput(
                channel="telegram",
                channel_chat_id="chat-1",
            )
        )
    )
    conversations.accessible = False

    try:
        run(
            service.clear_channel_conversation(
                ClearChannelConversationInput(
                    channel="telegram",
                    channel_chat_id="chat-1",
                    actor_user_id="intruder",
                )
            )
        )
    except ChannelConversationAccessDeniedError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("access must be denied")

    assert uow.channel_conversations.items != {}


def test_clear_missing_binding_raises_not_found() -> None:
    from app.modules.channel.application.dtos import (
        ClearChannelConversationInput,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )
    from app.modules.channel.domain.exceptions import (
        ChannelConversationNotFoundError,
    )

    service = ChannelRoutingService(
        uow=InMemoryChannelUnitOfWork(),
        conversation_port=FakeConversationPort(),
    )

    try:
        run(
            service.clear_channel_conversation(
                ClearChannelConversationInput(
                    channel="telegram",
                    channel_chat_id="missing",
                )
            )
        )
    except ChannelConversationNotFoundError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("missing binding must raise not found")


def test_incoming_message_is_idempotent() -> None:
    from app.modules.channel.application.dtos import (
        RecordIncomingChannelMessageInput,
        ResolveChannelConversationInput,
    )
    from app.modules.channel.application.services.channel_delivery_service import (
        ChannelDeliveryService,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )

    uow = InMemoryChannelUnitOfWork()
    routing = ChannelRoutingService(
        uow=uow,
        conversation_port=FakeConversationPort(),
    )
    run(
        routing.resolve_channel_conversation(
            ResolveChannelConversationInput(
                channel="telegram",
                channel_chat_id="chat-1",
            )
        )
    )
    delivery = ChannelDeliveryService(uow)

    command = RecordIncomingChannelMessageInput(
        internal_message_id="msg-1",
        channel_conversation_id=1,
        channel_message_id="tg-1",
    )
    first = run(delivery.record_incoming_message(command))
    second = run(delivery.record_incoming_message(command))

    assert first.id == second.id
    assert len(uow.channel_messages.items) == 1


def test_outbound_delivery_transitions_and_records() -> None:
    from app.modules.channel.application.dtos import (
        RecordOutboundDeliveryInput,
        ResolveChannelConversationInput,
    )
    from app.modules.channel.application.services.channel_delivery_service import (
        ChannelDeliveryService,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )
    from app.modules.channel.domain.enums.delivery_status import DeliveryStatus

    uow = InMemoryChannelUnitOfWork()
    routing = ChannelRoutingService(
        uow=uow,
        conversation_port=FakeConversationPort(),
    )
    run(
        routing.resolve_channel_conversation(
            ResolveChannelConversationInput(
                channel="telegram",
                channel_chat_id="chat-1",
            )
        )
    )
    delivery = ChannelDeliveryService(uow)

    sent = run(
        delivery.record_outbound_delivery(
            RecordOutboundDeliveryInput(
                internal_message_id="msg-1",
                channel_conversation_id=1,
                channel_message_id="tg-1",
                delivery_status=DeliveryStatus.SENT,
            )
        )
    )
    assert sent.delivery_status == DeliveryStatus.SENT
    assert sent.channel_message_id == "tg-1"

    failed = run(
        delivery.record_outbound_delivery(
            RecordOutboundDeliveryInput(
                internal_message_id="msg-1",
                channel_conversation_id=1,
                channel_message_id="tg-2",
                delivery_status=DeliveryStatus.FAILED,
            )
        )
    )
    assert failed.delivery_status == DeliveryStatus.FAILED
    assert len(uow.channel_messages.items) == 2


def test_outbound_delivery_requires_existing_binding() -> None:
    from app.modules.channel.application.dtos import (
        RecordOutboundDeliveryInput,
    )
    from app.modules.channel.application.services.channel_delivery_service import (
        ChannelDeliveryService,
    )
    from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
    from app.modules.channel.domain.exceptions import (
        ChannelConversationNotFoundError,
    )

    delivery = ChannelDeliveryService(InMemoryChannelUnitOfWork())

    try:
        run(
            delivery.record_outbound_delivery(
                RecordOutboundDeliveryInput(
                    internal_message_id="msg-1",
                    channel_conversation_id=99,
                    channel_message_id="tg-1",
                    delivery_status=DeliveryStatus.SENT,
                )
            )
        )
    except ChannelConversationNotFoundError:
        pass
    else:  # pragma: no cover - explicit failure
        raise AssertionError("missing binding must raise not found")
