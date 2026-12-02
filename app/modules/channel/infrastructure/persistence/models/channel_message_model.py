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


class ChannelMessageModel(Base):
    """SQLAlchemy ORM model mapped to the 'channel_messages' table."""

    __tablename__ = "channel_messages"

    __table_args__ = (
        CheckConstraint(
            "message_type IN ('user', 'assistant')",
            name="ck_channel_messages_message_type",
        ),
        CheckConstraint(
            "delivery_status IN "
            "('received', 'pending', 'sent', 'delivered', 'read', 'failed')",
            name="ck_channel_messages_delivery_status",
        ),
        UniqueConstraint(
            "channel_conversation_id",
            "channel_message_id",
            name="uq_channel_external_message",
        ),
        Index("idx_channel_messages_internal", "internal_message_id"),
        Index(
            "idx_channel_messages_conversation",
            "channel_conversation_id",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        Identity(),
        primary_key=True,
    )

    internal_message_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
    )

    channel_conversation_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        ForeignKey("channel_conversations.id", ondelete="CASCADE"),
        nullable=False,
    )

    channel_message_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    message_type: Mapped[str] = mapped_column(String(20), nullable=False)

    direction: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="outgoing",
    )

    delivery_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="received",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
