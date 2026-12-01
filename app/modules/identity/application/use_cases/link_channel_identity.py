from __future__ import annotations

from app.modules.identity.application.dtos.channel_identity_dtos import (
    ChannelIdentityDTO,
    LinkChannelIdentityInput,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.entities.channel_identity import (
    ChannelIdentity,
)
from app.modules.identity.domain.exceptions import (
    DuplicateChannelIdentityError,
    UserNotFoundError,
)
from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)
from app.modules.identity.domain.value_objects.user_id import UserId


class LinkChannelIdentityUseCase:
    """Link an external channel account to an existing internal user."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow

    async def execute(
        self,
        command: LinkChannelIdentityInput,
    ) -> ChannelIdentityDTO:
        user_id = UserId(command.user_id)
        channel_user_id = ChannelUserId(command.channel_user_id)

        async with self._uow:
            user = await self._uow.users.get_by_id(user_id)
            if user is None:
                raise UserNotFoundError(f"User '{user_id.value}' not found.")

            if await self._uow.channel_identities.exists(
                command.channel,
                channel_user_id,
            ):
                raise DuplicateChannelIdentityError(
                    "External channel identity is already linked."
                )

            identity = ChannelIdentity.link(
                user_id=user_id,
                channel=command.channel,
                channel_user_id=channel_user_id,
            )

            created = await self._uow.channel_identities.add(identity)
            await self._uow.commit()

        return ChannelIdentityDTO.from_entity(created)
