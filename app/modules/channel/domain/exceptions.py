from __future__ import annotations


class ChannelDomainError(Exception):
    """Base exception for errors in the Channel domain."""


class InvalidChannelChatIdError(ChannelDomainError, ValueError):
    """Raised when an external chat identifier is empty or invalid."""


class InvalidChannelMessageIdError(ChannelDomainError, ValueError):
    """Raised when an external channel message identifier is invalid."""


class InvalidChannelConversationIdError(ChannelDomainError, ValueError):
    """Raised when an internal conversation identifier is invalid."""


class InvalidExternalChatRefError(ChannelDomainError, ValueError):
    """Raised when an external chat reference violates domain constraints."""


class InvalidDeliveryTransitionError(ChannelDomainError, ValueError):
    """Raised when an invalid channel message delivery transition is attempted."""


class DuplicateChannelConversationError(ChannelDomainError):
    """Raised when an external chat is already bound to a channel conversation."""


class DuplicateChannelMessageError(ChannelDomainError):
    """Raised when a channel message id already exists for a channel conversation."""


class ChannelConversationNotFoundError(ChannelDomainError, LookupError):
    """Raised when a requested channel conversation cannot be found."""


class ChannelMessageNotFoundError(ChannelDomainError, LookupError):
    """Raised when a requested channel message cannot be found."""
