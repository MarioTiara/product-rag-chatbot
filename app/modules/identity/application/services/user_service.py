from __future__ import annotations

from app.modules.identity.application.dtos.user_dtos import (
    CreateUserInput,
    UpdateUserInput,
    UserDTO,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.application.use_cases.delete_user import (
    DeleteUserUseCase,
)
from app.modules.identity.application.use_cases.get_user_by_email import (
    GetUserByEmailUseCase,
)
from app.modules.identity.application.use_cases.get_user_by_id import (
    GetUserByIdUseCase,
)
from app.modules.identity.application.use_cases.update_user import (
    UpdateUserUseCase,
)
from app.modules.identity.domain.entities.user import User
from app.modules.identity.domain.exceptions import DuplicateEmailError
from app.modules.identity.domain.value_objects.email import Email


class UserService:
    """Application service for user lifecycle and profile operations."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow
        self._get_by_id = GetUserByIdUseCase(uow)
        self._get_by_email = GetUserByEmailUseCase(uow)
        self._update_user = UpdateUserUseCase(uow)
        self._delete_user = DeleteUserUseCase(uow)

    async def get_user(self, user_id: str) -> UserDTO | None:
        return await self._get_by_id.execute(user_id)

    async def get_user_by_email(self, email: str) -> UserDTO | None:
        return await self._get_by_email.execute(email)

    async def create_user(
        self,
        display_name: str | None,
        email: str | None,
    ) -> UserDTO:
        email_vo = Email(email) if email is not None else None

        async with self._uow:
            if email_vo is not None and await self._uow.users.exists_by_email(
                email_vo
            ):
                raise DuplicateEmailError("Email is already registered.")

            user = User.create_external(
                display_name=display_name,
                email=email_vo,
            )
            created = await self._uow.users.add(user)
            await self._uow.commit()

        return UserDTO.from_entity(created)

    async def update_user(
        self,
        command: UpdateUserInput,
    ) -> UserDTO:
        return await self._update_user.execute(command)

    async def delete_user(self, user_id: str) -> None:
        await self._delete_user.execute(user_id)
