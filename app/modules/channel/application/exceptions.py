from __future__ import annotations


class ChannelApplicationError(Exception):
    """Base exception for Channel application-level errors."""


class ConversationUnavailableError(ChannelApplicationError):
    """Raised when the Conversation context cannot provide a conversation."""


class ChannelConversationAccessDeniedError(ChannelApplicationError):
    """Raised when an actor may not clear a channel conversation."""
