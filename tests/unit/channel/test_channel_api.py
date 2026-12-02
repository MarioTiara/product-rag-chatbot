from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.modules.channel.api.dependencies import ChannelActor, get_channel_actor
from app.modules.channel.api.router import conversations_router, router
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
from app.modules.channel.infrastructure.dependencies import (
    get_channel_delivery_service,
    get_channel_routing_service,
)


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


def build_client():
    from app.modules.channel.application.services.channel_delivery_service import (
        ChannelDeliveryService,
    )
    from app.modules.channel.application.services.channel_routing_service import (
        ChannelRoutingService,
    )

    uow = InMemoryChannelUnitOfWork()
    conversations = FakeConversationPort()
    routing = ChannelRoutingService(uow=uow, conversation_port=conversations)
    delivery = ChannelDeliveryService(uow=uow)

    app = FastAPI()
    app.include_router(router)
    app.include_router(conversations_router)
    app.dependency_overrides[get_channel_routing_service] = lambda: routing
    app.dependency_overrides[get_channel_delivery_service] = lambda: delivery
    app.dependency_overrides[get_channel_actor] = lambda: ChannelActor(
        user_id="user-1"
    )

    return TestClient(app), uow, conversations


def test_resolve_endpoint_creates_binding() -> None:
    client, uow, conversations = build_client()

    response = client.post(
        "/channel-conversations/resolve",
        json={
            "channel": "telegram",
            "channel_chat_id": "chat-1",
            "channel_thread_id": "7",
            "conversation_title": "hello",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == 1
    assert body["conversation_id"] == "conversation-1"
    assert body["channel_thread_id"] == "7"
    assert conversations.created == [(None, "hello")]


def test_delivery_endpoint_records_sent_message() -> None:
    client, uow, _ = build_client()
    client.post(
        "/channel-conversations/resolve",
        json={"channel": "telegram", "channel_chat_id": "chat-1"},
    )

    response = client.post(
        "/channel-messages/delivery",
        json={
            "internal_message_id": "msg-1",
            "channel_conversation_id": 1,
            "channel_message_id": "tg-1",
            "channel": "telegram",
            "delivery_status": "sent",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["delivery_status"] == "sent"
    assert body["channel_message_id"] == "tg-1"
    assert len(uow.channel_messages.items) == 1


def test_delivery_endpoint_returns_404_for_unknown_conversation() -> None:
    client, _, _ = build_client()

    response = client.post(
        "/channel-messages/delivery",
        json={
            "internal_message_id": "msg-1",
            "channel_conversation_id": 99,
            "channel_message_id": "tg-1",
            "channel": "telegram",
            "delivery_status": "sent",
        },
    )

    assert response.status_code == 404


def test_clear_endpoint_removes_binding() -> None:
    client, uow, conversations = build_client()
    client.post(
        "/channel-conversations/resolve",
        json={"channel": "telegram", "channel_chat_id": "chat-1"},
    )

    response = client.delete(
        "/channel-messages/clear",
        params={"channel": "telegram", "channel_chat_id": "chat-1"},
    )

    assert response.status_code == 200
    assert uow.channel_conversations.items == {}
    assert conversations.deleted == ["conversation-1"]


def test_clear_endpoint_returns_403_when_inaccessible() -> None:
    client, _, conversations = build_client()
    client.post(
        "/channel-conversations/resolve",
        json={"channel": "telegram", "channel_chat_id": "chat-1"},
    )
    conversations.accessible = False

    response = client.delete(
        "/channel-messages/clear",
        params={"channel": "telegram", "channel_chat_id": "chat-1"},
    )

    assert response.status_code == 403


def test_incoming_endpoint_is_idempotent() -> None:
    client, uow, _ = build_client()
    client.post(
        "/channel-conversations/resolve",
        json={"channel": "telegram", "channel_chat_id": "chat-1"},
    )
    payload = {
        "internal_message_id": "msg-1",
        "channel_conversation_id": 1,
        "channel_message_id": "tg-1",
    }

    first = client.post("/channel-messages/incoming", json=payload)
    second = client.post("/channel-messages/incoming", json=payload)

    assert first.status_code == 201
    assert second.status_code == 201
    assert len(uow.channel_messages.items) == 1
