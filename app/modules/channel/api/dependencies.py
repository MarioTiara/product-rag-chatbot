from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, HTTPException, status

from app.api.dependencies import get_current_user


@dataclass(frozen=True, slots=True)
class ChannelActor:
    """Authenticated principal acting on a channel endpoint."""

    user_id: str


async def get_channel_actor(
    user: object = Depends(get_current_user),
) -> ChannelActor:
    """Resolve the authenticated actor from the application auth dependency."""
    user_id = getattr(user, "id", None)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated principal is missing.",
        )

    return ChannelActor(user_id=str(user_id))
