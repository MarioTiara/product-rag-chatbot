from __future__ import annotations

from dataclasses import dataclass

from app.modules.identity.domain.exceptions import InvalidChannelUserIdError


@dataclass(frozen=True, slots=True)
class ChannelUserId:
    """External user identifier within a messaging channel."""

    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise InvalidChannelUserIdError("Channel user ID must be a string.")

        normalized = self.value.strip()
        if not normalized:
            raise InvalidChannelUserIdError("Channel user ID cannot be empty.")

        if len(normalized) > 255:
            raise InvalidChannelUserIdError(
                "Channel user ID cannot exceed 255 characters."
            )

        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
