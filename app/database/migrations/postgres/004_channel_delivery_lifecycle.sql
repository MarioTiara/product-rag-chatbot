-- =====================================================
-- Align channel message delivery constraints with the
-- Channel domain state machine (received/pending/sent/
-- delivered/read/failed) and explicit message direction.
-- =====================================================

ALTER TABLE channel_messages
    ADD COLUMN IF NOT EXISTS direction VARCHAR(20) NOT NULL DEFAULT 'outgoing';

ALTER TABLE channel_messages
    ALTER COLUMN channel_message_id DROP NOT NULL;

ALTER TABLE channel_messages
    DROP CONSTRAINT IF EXISTS channel_messages_delivery_status_check;

ALTER TABLE channel_messages
    ADD CONSTRAINT channel_messages_delivery_status_check
    CHECK (
        delivery_status IN (
            'received',
            'pending',
            'sent',
            'delivered',
            'read',
            'failed'
        )
    );

ALTER TABLE channel_messages
    DROP CONSTRAINT IF EXISTS channel_messages_direction_check;

ALTER TABLE channel_messages
    ADD CONSTRAINT channel_messages_direction_check
    CHECK (direction IN ('incoming', 'outgoing'));
