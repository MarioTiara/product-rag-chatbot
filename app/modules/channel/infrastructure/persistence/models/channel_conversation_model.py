from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.database.base import Base


class ChannelConversationModel(Base):
    """SQLAlchemy ORM model mapped to the 'channel_conversations' table."""

    __tablename__ = "channel_conversations"

    __table_args__ = (
        CheckConstraint(
            "channel IN ('telegram', 'whatsapp', 'web')",
            name="ck_channel_conversations_channel",
        ),
        UniqueConstraint(
            "channel",
            "channel_chat_id",
            "channel_thread_id",
            name="uq_channel_conversation",
        ),
        Index(
            "idx_channel_conversations_internal",
            "conversation_id",
        ),
        Index(
            "idx_channel_conversations_external",
            "channel",
            "channel_chat_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        Identity(),
        primary_key=True,
    )

    conversation_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
    )

    channel: Mapped[str] = mapped_column(String(50), nullable=False)

    channel_chat_id: Mapped[str] = mapped_column(String(255), nullable=False)

    channel_thread_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        default="",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
