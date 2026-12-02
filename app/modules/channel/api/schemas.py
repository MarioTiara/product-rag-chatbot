from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.channel.domain.enums.channel_message_type import (
    ChannelMessageType,
)
from app.modules.channel.domain.enums.delivery_status import DeliveryStatus
from app.modules.channel.domain.enums.message_direction import MessageDirection

ChannelLiteral = Literal["telegram", "whatsapp", "web"]


class ResolveChannelConversationRequest(BaseModel):
    """HTTP request to resolve or create a channel conversation binding."""

    channel: ChannelLiteral
    channel_chat_id: str = Field(..., min_length=1, max_length=255)
    channel_thread_id: str = Field(default="", max_length=255)
    conversation_title: str | None = Field(default=None, max_length=255)

    @field_validator("channel_chat_id", mode="before")
    @classmethod
    def strip_chat_id(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class ChannelConversationResponse(BaseModel):
    """HTTP response describing a channel conversation binding."""

    id: int
    conversation_id: str
    channel: ChannelLiteral
    channel_chat_id: str
    channel_thread_id: str


class ChannelDeliveryRequest(BaseModel):
    """HTTP request to record an outbound channel message delivery outcome."""

    internal_message_id: str = Field(..., min_length=1, max_length=36)
    channel_conversation_id: int = Field(..., gt=0)
    channel_message_id: str = Field(..., min_length=1, max_length=255)
    channel: ChannelLiteral
    delivery_status: Literal["sent", "failed"]

    @field_validator("internal_message_id", "channel_message_id", mode="before")
    @classmethod
    def validate_message_ids(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Message ID must be a string.")

        value = value.strip()

        if not value:
            raise ValueError("Message ID must not be empty.")

        return value


class ChannelDeliveryResponse(BaseModel):
    """HTTP response for a recorded channel message delivery."""

    success: bool
    message: str
    internal_message_id: str
    channel_conversation_id: int
    channel_message_id: str | None
    channel: str
    delivery_status: str


class RecordIncomingChannelMessageRequest(BaseModel):
    """HTTP request to record an inbound channel message mapping."""

    internal_message_id: str = Field(..., min_length=1, max_length=36)
    channel_conversation_id: int = Field(..., gt=0)
    channel_message_id: str = Field(..., min_length=1, max_length=255)
    message_type: ChannelMessageType = ChannelMessageType.USER


class DeliveryRecordResponse(BaseModel):
    """HTTP representation of a channel message delivery record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    internal_message_id: str
    channel_conversation_id: int
    channel_message_id: str | None = None
    message_type: ChannelMessageType
    direction: MessageDirection
    delivery_status: DeliveryStatus


class ClearChannelConversationResponse(BaseModel):
    """HTTP response for a cleared channel conversation."""

    success: bool
    message: str
    channel: str
    channel_chat_id: str
