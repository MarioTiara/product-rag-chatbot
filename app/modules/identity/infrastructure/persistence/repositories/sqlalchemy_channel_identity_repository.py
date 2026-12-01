from __future__ import annotations

from sqlalchemy import exists, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.domain.entities.channel_identity import (
    ChannelIdentity,
)
from app.modules.identity.domain.exceptions import (
    ChannelIdentityNotFoundError,
    DuplicateChannelIdentityError,
)
from app.modules.identity.domain.repositories.channel_identity_repository import (
    ChannelIdentityRepository,
)
from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)
from app.modules.identity.domain.value_objects.user_id import UserId
from app.modules.identity.infrastructure.persistence.mappers import (
    channel_identity_entity_to_model,
    channel_identity_model_to_entity,
)
from app.modules.identity.infrastructure.persistence.models.channel_identity_model import (
    ChannelIdentityModel,
)
from app.shared.domain.enums.channel_type import ChannelType


class SqlAlchemyChannelIdentityRepository(ChannelIdentityRepository):
    """Async SQLAlchemy implementation of ChannelIdentityRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, identity_id: int) -> ChannelIdentity | None:
        result = await self._session.execute(
            select(ChannelIdentityModel).where(
                ChannelIdentityModel.id == identity_id
            )
        )
        model = result.scalar_one_or_none()
        return (
            channel_identity_model_to_entity(model)
            if model is not None
            else None
        )

    async def get_by_user_id(
        self,
        user_id: UserId,
    ) -> list[ChannelIdentity]:
        result = await self._session.execute(
            select(ChannelIdentityModel)
            .where(ChannelIdentityModel.user_id == user_id.value)
            .order_by(ChannelIdentityModel.id.asc())
        )
        models = result.scalars().all()
        return [channel_identity_model_to_entity(model) for model in models]

    async def get_by_channel_user(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> ChannelIdentity | None:
        result = await self._session.execute(
            select(ChannelIdentityModel).where(
                ChannelIdentityModel.channel == channel.value,
                ChannelIdentityModel.channel_user_id == channel_user_id.value,
            )
        )
        model = result.scalar_one_or_none()
        return (
            channel_identity_model_to_entity(model)
            if model is not None
            else None
        )

    async def exists(
        self,
        channel: ChannelType,
        channel_user_id: ChannelUserId,
    ) -> bool:
        statement = select(
            exists().where(
                ChannelIdentityModel.channel == channel.value,
                ChannelIdentityModel.channel_user_id == channel_user_id.value,
            )
        )
        result = await self._session.execute(statement)
        return bool(result.scalar_one())

    async def add(self, identity: ChannelIdentity) -> ChannelIdentity:
        model = channel_identity_entity_to_model(identity)
        self._session.add(model)

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateChannelIdentityError(
                "External channel identity is already linked."
            ) from exc

        await self._session.refresh(model)
        return channel_identity_model_to_entity(model)

    async def update(self, identity: ChannelIdentity) -> ChannelIdentity:
        if identity.id is None:
            raise ChannelIdentityNotFoundError(
                "Cannot update a ChannelIdentity without an ID."
            )

        model = await self._session.get(ChannelIdentityModel, identity.id)
        if model is None:
            raise ChannelIdentityNotFoundError(
                f"ChannelIdentity '{identity.id}' not found."
            )

        model.user_id = identity.user_id.value
        model.channel = identity.channel.value
        model.channel_user_id = identity.channel_user_id.value

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateChannelIdentityError(
                "External channel identity is already linked."
            ) from exc

        await self._session.refresh(model)
        return channel_identity_model_to_entity(model)

    async def delete(self, identity_id: int) -> None:
        model = await self._session.get(ChannelIdentityModel, identity_id)
        if model is None:
            return

        await self._session.delete(model)
        await self._session.flush()
