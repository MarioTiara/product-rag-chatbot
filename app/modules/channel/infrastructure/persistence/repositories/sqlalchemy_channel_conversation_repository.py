from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.channel.domain.entities.channel_conversation import (
    ChannelConversation,
)
from app.modules.channel.domain.exceptions import (
    DuplicateChannelConversationError,
)
from app.modules.channel.domain.repositories.channel_conversation_repository import (
    ChannelConversationRepository,
)
from app.modules.channel.domain.value_objects.external_chat_ref import (
    ExternalChatRef,
)
from app.modules.channel.infrastructure.persistence.mappers import (
    channel_conversation_entity_to_model,
    channel_conversation_model_to_entity,
)
from app.modules.channel.infrastructure.persistence.models.channel_conversation_model import (
    ChannelConversationModel,
)


class SqlAlchemyChannelConversationRepository(ChannelConversationRepository):
    """Async SQLAlchemy implementation of ChannelConversationRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(
        self,
        channel_conversation_id: int,
    ) -> ChannelConversation | None:
        model = await self._session.get(
            ChannelConversationModel,
            channel_conversation_id,
        )
        return (
            channel_conversation_model_to_entity(model)
            if model is not None
            else None
        )

    async def get_by_external_ref(
        self,
        external_ref: ExternalChatRef,
    ) -> ChannelConversation | None:
        result = await self._session.execute(
            select(ChannelConversationModel).where(
                ChannelConversationModel.channel == external_ref.channel.value,
                ChannelConversationModel.channel_chat_id
                == external_ref.channel_chat_id,
                ChannelConversationModel.channel_thread_id
                == external_ref.channel_thread_id,
            )
        )
        model = result.scalar_one_or_none()
        return (
            channel_conversation_model_to_entity(model)
            if model is not None
            else None
        )

    async def list_by_conversation(
        self,
        conversation_id: str,
    ) -> list[ChannelConversation]:
        result = await self._session.execute(
            select(ChannelConversationModel)
            .where(ChannelConversationModel.conversation_id == conversation_id)
            .order_by(ChannelConversationModel.id.asc())
        )
        models = result.scalars().all()
        return [
            channel_conversation_model_to_entity(model) for model in models
        ]

    async def add(
        self,
        channel_conversation: ChannelConversation,
    ) -> ChannelConversation:
        model = channel_conversation_entity_to_model(channel_conversation)
        self._session.add(model)

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateChannelConversationError(
                "External chat is already bound to a conversation."
            ) from exc

        await self._session.refresh(model)
        return channel_conversation_model_to_entity(model)

    async def delete(self, channel_conversation_id: int) -> None:
        model = await self._session.get(
            ChannelConversationModel,
            channel_conversation_id,
        )
        if model is None:
            return

        await self._session.delete(model)
        await self._session.flush()
