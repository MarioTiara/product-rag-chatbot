from __future__ import annotations

from app.modules.identity.application.dtos import (
    AuthenticatedUserDTO,
    AuthenticateUserInput,
    ChangePasswordInput,
    ChannelIdentityDTO,
    LinkChannelIdentityInput,
    RegisterUserInput,
    UpdateUserInput,
    UserDTO,
)
from app.modules.identity.application.services.authentication_service import (
    AuthenticationService,
)
from app.modules.identity.application.services.channel_identity_service import (
    ChannelIdentityService,
)
from app.modules.identity.application.services.user_service import UserService
from app.shared.domain.enums.channel_type import ChannelType


class IdentityFacade:
    """Public module entry point for the Identity bounded context."""

    def __init__(
        self,
        *,
        auth_service: AuthenticationService,
        user_service: UserService,
        channel_identity_service: ChannelIdentityService,
    ) -> None:
        self._auth = auth_service
        self._users = user_service
        self._channels = channel_identity_service

    async def register_user(
        self,
        command: RegisterUserInput,
    ) -> UserDTO:
        return await self._auth.register(
            email=command.email,
            password=command.password,
            display_name=command.display_name,
        )

    async def authenticate_user(
        self,
        command: AuthenticateUserInput,
    ) -> AuthenticatedUserDTO:
        return await self._auth.login_with_result(
            email=command.email,
            password=command.password,
        )

    async def verify_token(self, token: str) -> UserDTO:
        return await self._auth.verify_token_and_get_user(token)

    async def change_password(
        self,
        command: ChangePasswordInput,
    ) -> UserDTO:
        return await self._auth.change_password(command)

    async def get_user_by_id(self, user_id: str) -> UserDTO | None:
        return await self._users.get_user(user_id)

    async def get_user_by_email(self, email: str) -> UserDTO | None:
        return await self._users.get_user_by_email(email)

    async def update_user(self, command: UpdateUserInput) -> UserDTO:
        return await self._users.update_user(command)

    async def link_channel_identity(
        self,
        command: LinkChannelIdentityInput,
    ) -> ChannelIdentityDTO:
        return await self._channels.link_identity(command)

    async def resolve_channel_user_id(
        self,
        *,
        channel: ChannelType,
        channel_user_id: str | None,
    ) -> str | None:
        return await self._channels.resolve_user_id(
            channel=channel,
            channel_user_id=channel_user_id,
        )
