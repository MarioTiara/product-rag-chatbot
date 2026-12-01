from __future__ import annotations

from app.modules.identity.application.dtos.channel_identity_dtos import (
    ChannelIdentityDTO,
    LinkChannelIdentityInput,
    ResolveChannelIdentityInput,
)
from app.modules.identity.application.ports.unit_of_work import (
    IdentityUnitOfWork,
)
from app.modules.identity.application.use_cases.link_channel_identity import (
    LinkChannelIdentityUseCase,
)
from app.modules.identity.application.use_cases.resolve_channel_identity import (
    ResolveChannelIdentityUseCase,
)
from app.modules.identity.domain.value_objects.user_id import UserId
from app.shared.domain.enums.channel_type import ChannelType


class ChannelIdentityService:
    """Application service for linking and resolving external channel identities."""

    def __init__(self, uow: IdentityUnitOfWork) -> None:
        self._uow = uow
        self._link_use_case = LinkChannelIdentityUseCase(uow)
        self._resolve_use_case = ResolveChannelIdentityUseCase(uow)

    async def link_identity(
        self,
        command: LinkChannelIdentityInput,
    ) -> ChannelIdentityDTO:
        return await self._link_use_case.execute(command)

    async def resolve_identity(
        self,
        channel: ChannelType,
        channel_user_id: str,
    ) -> ChannelIdentityDTO | None:
        return await self._resolve_use_case.execute(
            ResolveChannelIdentityInput(
                channel=channel,
                channel_user_id=channel_user_id,
            )
        )

    async def resolve_user_id(
        self,
        *,
        channel: ChannelType,
        channel_user_id: str | None,
    ) -> str | None:
        """Resolve internal user ID from external channel identity when available."""
        if channel_user_id is None:
            return None

        resolved = await self.resolve_identity(
            channel=channel,
            channel_user_id=channel_user_id,
        )
        return resolved.user_id if resolved is not None else None

    async def list_for_user(self, user_id: str) -> list[ChannelIdentityDTO]:
        uid = UserId(user_id)
        async with self._uow:
            identities = await self._uow.channel_identities.get_by_user_id(uid)

        return [
            ChannelIdentityDTO.from_entity(identity)
            for identity in identities
        ]

    async def unlink_identity(self, identity_id: int) -> None:
        async with self._uow:
            await self._uow.channel_identities.delete(identity_id)
            await self._uow.commit()
