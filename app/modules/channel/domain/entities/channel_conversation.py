
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from app.shared.domain.enums.channel_type import ChannelType


class ChannelConversation(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)

    conversation_id: UUID

    channel: ChannelType

    channel_chat_id: str
    channel_thread_id: str | None = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
