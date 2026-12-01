from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from app.modules.identity.domain.exceptions import InvalidUserIdError


@dataclass(frozen=True, slots=True)
class UserId:
    """Strongly typed value object representing a User's unique identifier."""

    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            raise InvalidUserIdError("User ID must be a string.")

        normalized = self.value.strip()
        if not normalized:
            raise InvalidUserIdError("User ID cannot be empty.")

        if len(normalized) > 36:
            raise InvalidUserIdError("User ID cannot exceed 36 characters.")

        object.__setattr__(self, "value", normalized)

    @classmethod
    def generate(cls) -> UserId:
        """Create a new random UUID-based UserId."""
        return cls(str(uuid4()))

    def __str__(self) -> str:
        return self.value
