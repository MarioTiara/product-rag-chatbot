from __future__ import annotations

from datetime import timezone

from app.modules.identity.domain.entities.channel_identity import (
    ChannelIdentity,
)
from app.modules.identity.domain.entities.user import User
from app.modules.identity.domain.value_objects.channel_user_id import (
    ChannelUserId,
)
from app.modules.identity.domain.value_objects.email import Email
from app.modules.identity.domain.value_objects.password_hash import PasswordHash
from app.modules.identity.domain.value_objects.user_id import UserId
from app.modules.identity.infrastructure.persistence.models.channel_identity_model import (
    ChannelIdentityModel,
)
from app.modules.identity.infrastructure.persistence.models.user_model import (
    UserModel,
)
from app.shared.domain.enums.channel_type import ChannelType


def _ensure_utc(dt):
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def user_model_to_entity(model: UserModel) -> User:
    """Map a SQLAlchemy UserModel row to a User domain aggregate."""
    return User(
        id=UserId(model.id),
        display_name=model.display_name,
        email=Email(model.email) if model.email is not None else None,
        password_hash=(
            PasswordHash(model.password_hash)
            if model.password_hash is not None
            else None
        ),
        is_active=True,
        created_at=_ensure_utc(model.created_at),
        updated_at=_ensure_utc(model.updated_at),
    )


def user_entity_to_model(entity: User) -> UserModel:
    """Map a User domain aggregate to a new SQLAlchemy UserModel."""
    return UserModel(
        id=entity.id.value,
        display_name=entity.display_name,
        email=entity.email.value if entity.email is not None else None,
        password_hash=(
            entity.password_hash.value
            if entity.password_hash is not None
            else None
        ),
        created_at=entity.created_at,
        updated_at=entity.updated_at,
    )


def channel_identity_model_to_entity(
    model: ChannelIdentityModel,
) -> ChannelIdentity:
    """Map a SQLAlchemy ChannelIdentityModel row to a ChannelIdentity entity."""
    return ChannelIdentity(
        id=model.id,
        user_id=UserId(model.user_id),
        channel=ChannelType(model.channel),
        channel_user_id=ChannelUserId(model.channel_user_id),
        created_at=_ensure_utc(model.created_at),
    )


def channel_identity_entity_to_model(
    entity: ChannelIdentity,
) -> ChannelIdentityModel:
    """Map a ChannelIdentity entity to a new SQLAlchemy ChannelIdentityModel."""
    return ChannelIdentityModel(
        user_id=entity.user_id.value,
        channel=entity.channel.value,
        channel_user_id=entity.channel_user_id.value,
        created_at=entity.created_at,
    )
