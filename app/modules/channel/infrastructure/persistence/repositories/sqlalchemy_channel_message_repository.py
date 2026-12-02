from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.channel.domain.entities.channel_message import ChannelMessage
from app.modules.channel.domain.exceptions import (
    ChannelMessageNotFoundError,
    DuplicateChannelMessageError,
)
from app.modules.channel.domain.repositories.channel_message_repository import (
    ChannelMessageRepository,
)
from app.modules.channel.infrastructure.persistence.mappers import (
    channel_message_entity_to_model,
    channel_message_model_to_entity,
)
from app.modules.channel.infrastructure.persistence.models.channel_message_model import (
    ChannelMessageModel,
)


class SqlAlchemyChannelMessageRepository(ChannelMessageRepository):
    """Async SQLAlchemy implementation of ChannelMessageRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, channel_message_id: int) -> ChannelMessage | None:
        model = await self._session.get(ChannelMessageModel, channel_message_id)
        return (
            channel_message_model_to_entity(model)
            if model is not None
            else None
        )

    async def get_by_external_message(
        self,
        *,
        channel_conversation_id: int,
        channel_message_id: str,
    ) -> ChannelMessage | None:
        result = await self._session.execute(
            select(ChannelMessageModel).where(
                ChannelMessageModel.channel_conversation_id
                == channel_conversation_id,
                ChannelMessageModel.channel_message_id == channel_message_id,
            )
        )
        model = result.scalar_one_or_none()
        return (
            channel_message_model_to_entity(model)
            if model is not None
            else None
        )

    async def list_by_conversation(
        self,
        channel_conversation_id: int,
        *,
        limit: int = 100,
    ) -> list[ChannelMessage]:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")

        result = await self._session.execute(
            select(ChannelMessageModel)
            .where(
                ChannelMessageModel.channel_conversation_id
                == channel_conversation_id
            )
            .order_by(ChannelMessageModel.id.desc())
            .limit(limit)
        )
        models = result.scalars().all()
        return [channel_message_model_to_entity(model) for model in models]

    async def list_by_internal_message(
        self,
        internal_message_id: str,
    ) -> list[ChannelMessage]:
        result = await self._session.execute(
            select(ChannelMessageModel)
            .where(ChannelMessageModel.internal_message_id == internal_message_id)
            .order_by(ChannelMessageModel.id.asc())
        )
        models = result.scalars().all()
        return [channel_message_model_to_entity(model) for model in models]

    async def add(self, channel_message: ChannelMessage) -> ChannelMessage:
        model = channel_message_entity_to_model(channel_message)
        self._session.add(model)

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateChannelMessageError(
                "Channel message is already recorded for this conversation."
            ) from exc

        await self._session.refresh(model)
        return channel_message_model_to_entity(model)

    async def update(self, channel_message: ChannelMessage) -> ChannelMessage:
        if channel_message.id is None:
            raise ChannelMessageNotFoundError(
                "Cannot update a ChannelMessage without an ID."
            )

        model = await self._session.get(
            ChannelMessageModel,
            channel_message.id,
        )
        if model is None:
            raise ChannelMessageNotFoundError(
                f"ChannelMessage '{channel_message.id}' not found."
            )

        model.internal_message_id = channel_message.internal_message_id
        model.channel_conversation_id = channel_message.channel_conversation_id
        model.channel_message_id = channel_message.channel_message_id
        model.message_type = channel_message.message_type.value
        model.direction = channel_message.direction.value
        model.delivery_status = channel_message.delivery_status.value

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateChannelMessageError(
                "Channel message is already recorded for this conversation."
            ) from exc

        await self._session.refresh(model)
        return channel_message_model_to_entity(model)
