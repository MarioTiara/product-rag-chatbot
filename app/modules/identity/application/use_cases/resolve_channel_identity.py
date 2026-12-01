from __future__ import annotations

from app.modules.identity.application.dtos.channel_identity_dtos import (
    ChannelIdentityDTO,
    ResolveChannelIdentityInput,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)


class ResolveChannelIdentityUseCase:
    """Resolve a linked internal identity from an external channel user."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow

    async def execute(
        self,
        query: ResolveChannelIdentityInput,
    ) -> ChannelIdentityDTO | None:
        channel_user_id = ChannelUserId(query.channel_user_id)

        async with self._uow:
            identity = await self._uow.channel_identities.get_by_channel_user(
                channel=query.channel,
                channel_user_id=channel_user_id,
            )

        return (
            ChannelIdentityDTO.from_entity(identity)
            if identity is not None
            else None
        )
