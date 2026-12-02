from __future__ import annotations

from dataclasses import dataclass

from app.modules.channel.domain.exceptions import (
    InvalidChannelChatIdError,
    InvalidExternalChatRefError,
)
from app.shared.domain.enums.channel_type import ChannelType


@dataclass(frozen=True, slots=True)
class ExternalChatRef:
    """Value object identifying a chat/thread on an external channel."""

    channel: ChannelType
    channel_chat_id: str
    channel_thread_id: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.channel, ChannelType):
            raise InvalidExternalChatRefError(
                "Channel must be a supported ChannelType."
            )

        if not isinstance(self.channel_chat_id, str):
            raise InvalidChannelChatIdError(
                "Channel chat ID must be a string."
            )

        chat_id = self.channel_chat_id.strip()
        if not chat_id:
            raise InvalidChannelChatIdError(
                "Channel chat ID cannot be empty."
            )

        if len(chat_id) > 255:
            raise InvalidChannelChatIdError(
                "Channel chat ID cannot exceed 255 characters."
            )

        thread_id = self.channel_thread_id or ""
        if not isinstance(thread_id, str):
            raise InvalidExternalChatRefError(
                "Channel thread ID must be a string."
            )

        thread_id = thread_id.strip()
        if len(thread_id) > 255:
            raise InvalidExternalChatRefError(
                "Channel thread ID cannot exceed 255 characters."
            )

        object.__setattr__(self, "channel_chat_id", chat_id)
        object.__setattr__(self, "channel_thread_id", thread_id)
