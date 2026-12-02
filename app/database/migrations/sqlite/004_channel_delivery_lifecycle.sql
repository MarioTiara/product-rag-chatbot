-- =====================================================
-- Channel delivery lifecycle alignment (SQLite)
--
-- SQLite cannot drop inline CHECK constraints or alter column
-- nullability in place, so the table is rebuilt with the target
-- schema while preserving existing rows.
-- =====================================================

CREATE TABLE IF NOT EXISTS channel_messages_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    internal_message_id VARCHAR(36) NOT NULL,

    channel_conversation_id INTEGER NOT NULL,

    channel_message_id VARCHAR(255),

    message_type VARCHAR(20) NOT NULL
        CHECK (message_type IN ('user', 'assistant')),

    direction VARCHAR(20) NOT NULL DEFAULT 'outgoing'
        CHECK (direction IN ('incoming', 'outgoing')),

    delivery_status VARCHAR(20) NOT NULL DEFAULT 'received'
        CHECK (
            delivery_status IN (
                'received',
                'pending',
                'sent',
                'delivered',
                'read',
                'failed'
            )
        ),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (internal_message_id)
        REFERENCES conversation_messages(id)
        ON DELETE CASCADE,

    FOREIGN KEY (channel_conversation_id)
        REFERENCES channel_conversations(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_channel_external_message
        UNIQUE (
            channel_conversation_id,
            channel_message_id
        )
);

INSERT INTO channel_messages_new (
    id,
    internal_message_id,
    channel_conversation_id,
    channel_message_id,
    message_type,
    direction,
    delivery_status,
    created_at
)
SELECT
    id,
    internal_message_id,
    channel_conversation_id,
    channel_message_id,
    message_type,
    CASE
        WHEN message_type = 'user' THEN 'incoming'
        ELSE 'outgoing'
    END,
    delivery_status,
    created_at
FROM channel_messages;

DROP TABLE channel_messages;

ALTER TABLE channel_messages_new RENAME TO channel_messages;

CREATE INDEX IF NOT EXISTS idx_channel_messages_internal
    ON channel_messages(internal_message_id);

CREATE INDEX IF NOT EXISTS idx_channel_messages_conversation
    ON channel_messages(channel_conversation_id);
