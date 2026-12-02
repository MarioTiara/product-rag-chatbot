from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ChangePasswordInput(BaseModel):
    """Input DTO for changing an existing user's password."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    current_password: str
    new_password: str
