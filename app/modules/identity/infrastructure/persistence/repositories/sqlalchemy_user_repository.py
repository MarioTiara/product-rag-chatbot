from __future__ import annotations

from sqlalchemy import exists, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.domain.entities.user import User
from app.modules.identity.domain.exceptions import (
    DuplicateEmailError,
    UserNotFoundError,
)
from app.modules.identity.domain.repositories.user_repository import (
    UserRepository,
)
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.user_id import UserId
from app.modules.identity.infrastructure.persistence.mappers import (
    user_entity_to_model,
    user_model_to_entity,
)
from app.modules.identity.infrastructure.persistence.models.user_model import (
    UserModel,
)


class SqlAlchemyUserRepository(UserRepository):
    """Async SQLAlchemy implementation of UserRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: UserId) -> User | None:
        result = await self._session.execute(
            select(UserModel).where(UserModel.id == user_id.value)
        )
        model = result.scalar_one_or_none()
        return user_model_to_entity(model) if model is not None else None

    async def get_by_email(self, email: Email) -> User | None:
        result = await self._session.execute(
            select(UserModel).where(UserModel.email == email.value)
        )
        model = result.scalar_one_or_none()
        return user_model_to_entity(model) if model is not None else None

    async def exists_by_email(self, email: Email) -> bool:
        statement = select(exists().where(UserModel.email == email.value))
        result = await self._session.execute(statement)
        return bool(result.scalar_one())

    async def add(self, user: User) -> User:
        model = user_entity_to_model(user)
        self._session.add(model)

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateEmailError("Email is already registered.") from exc

        await self._session.refresh(model)
        return user_model_to_entity(model)

    async def update(self, user: User) -> User:
        model = await self._session.get(UserModel, user.id.value)
        if model is None:
            raise UserNotFoundError(f"User '{user.id.value}' not found.")

        model.display_name = user.display_name
        model.email = user.email.value if user.email is not None else None
        model.password_hash = (
            user.password_hash.value
            if user.password_hash is not None
            else None
        )
        model.updated_at = user.updated_at

        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise DuplicateEmailError("Email is already registered.") from exc

        await self._session.refresh(model)
        return user_model_to_entity(model)

    async def delete(self, user_id: UserId) -> None:
        model = await self._session.get(UserModel, user_id.value)
        if model is None:
            return

        await self._session.delete(model)
        await self._session.flush()
