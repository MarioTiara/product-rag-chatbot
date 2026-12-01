# 04 — Domain Model

> **Design Principle:** Not every database table becomes an independent Aggregate Root. Aggregates are drawn around **consistency boundaries, lifecycle ownership, and concurrency units**, while remaining decoupled from SQLAlchemy ORM models.

---

## 1. Modeling Conventions & Pydantic Policy

- **ORM Independence:** SQLAlchemy `DeclarativeBase` models live strictly in `<module>/infrastructure/persistence/models/` and are never exposed outside repositories.
- **Pydantic vs. Dataclasses:**
  - Use **Python `@dataclass`** (with `__post_init__` invariant checks) or lightweight immutable classes for core Domain Entities and Value Objects where rich behavioral methods and state mutation/copying are central (`Conversation`, `ChannelMessage`, `Money`, `Product`).
  - Reserve **Pydantic `BaseModel`** for boundary DTOs, API schemas (`api/schemas.py`), module contract DTOs (`contracts/`), structured LLM output schemas (`ProductEnrichmentOutput`), and configuration (`Settings`).
  - *Existing mistake to fix:* [app/modules/identity/domain/entities/user.py](file:///Users/mpratama/Documents/Coding/Personal/product-rag-chatbot/app/modules/identity/domain/entities/user.py#L3) currently imports `from openai import BaseModel`.

---

## 2. Aggregate Design & Boundary Rationale

| Table / Concept | Domain Role | Aggregate Boundary Decision & Rationale |
| --- | --- | --- |
| `users` | `User` (**Aggregate Root**) | Controls account identity, unique `Email`, and credential updates. |
| `channel_identities` | `ChannelIdentity` (**Aggregate Root**) | Separate root referencing `UserId` (not embedded inside `User`) because a user may link/unlink multiple channels independently, and inbound webhook lookup queries by `(channel, channel_user_id)` directly. |
| `conversations` + `conversation_messages` | `Conversation` (**Aggregate Root**) + `ConversationMessage` (**Child Entity**) | **Single Aggregate.** `conversation_messages` cannot exist without a `Conversation`, and `sequence_number` monotonicity (`1, 2, 3...`) is a strict invariant across all messages in one conversation (currently enforced via `SELECT ... FOR UPDATE` on `conversations`). *Scalability note:* Repositories support windowed loading (`get_with_recent_messages(id, limit)`) and locked atomic append rather than hydrating unbounded history on every turn. |
| `channel_conversations` | `ChannelConversation` (**Aggregate Root**) | Separate root from `Conversation` and `ChannelMessage` because it enforces external `(channel, channel_chat_id, channel_thread_id)` uniqueness and maps a channel thread to a `conversation_id` across contexts. |
| `channel_messages` | `ChannelMessage` (**Aggregate Root**) | Separate root referencing `ChannelConversationId` and `internal_message_id` (`MessageId`). Making it a child of `ChannelConversation` would force loading the entire thread's message history just to update one message's `DeliveryStatus` webhook/callback. |
| `products` | `Product` (**Aggregate Root**) | Owns hardware specs, `Money` base price, and `StockLevel` invariants (`stock >= 0`). |
| `product_enrichments` | `ProductEnrichment` (**Aggregate Root**) | Separate root referencing `ProductCode` because batch LLM enrichment writes asynchronously and version-tracks (`prompt_version`, `source_hash`) without contending with real-time price/stock updates. |
| `knowledge_documents` + `document_chunks` | `KnowledgeDocument` (**Aggregate Root**) + `DocumentChunk` (**Child Entity**) | **Single Aggregate.** Chunks have no lifecycle independent of their parent document; updating/re-chunking a document replaces its chunks atomically under one `ContentHash`. |
| `AgentTurn` / `ToolCall` | Ephemeral Execution Model | Not persisted as an aggregate table (tool messages are serialized into `Conversation` turns). |

---

## 3. Domain Model Diagrams

### 3.1 Cross-Context Domain Overview (ER / Aggregate Relationships)

```mermaid
erDiagram
    USER ||--o{ CHANNEL_IDENTITY : "linked via user_id"
    USER ||--o{ CONVERSATION : "owns (optional user_id)"
    CONVERSATION ||--|{ CONVERSATION_MESSAGE : "contains ordered"
    CONVERSATION ||--o{ CHANNEL_CONVERSATION : "exposed on (conversation_id)"
    CHANNEL_CONVERSATION ||--o{ CHANNEL_MESSAGE : "tracks (channel_conversation_id)"
    CONVERSATION_MESSAGE ||--o{ CHANNEL_MESSAGE : "mapped to chunks (internal_message_id)"

    PRODUCT ||--o| PRODUCT_ENRICHMENT : "enriched by (product_code)"
    PRODUCT ||..o| KNOWLEDGE_DOCUMENT : "indexed as (source_id)"
    KNOWLEDGE_DOCUMENT ||--|{ DOCUMENT_CHUNK : "split into"
```

> Dashed/cross-box relationships represent **scalar ID references across bounded contexts**, never object-graph navigation or ORM joins.

### 3.2 Core Aggregate Class Diagrams

```mermaid
classDiagram
    class User {
        +UserId id
        +str display_name
        +Email email
        +PasswordHash password_hash
        +bool is_active
        +datetime created_at
        +datetime updated_at
        +change_profile(display_name, email)
        +set_password(password_hash)
        +deactivate()
    }

    class ChannelIdentity {
        +int id
        +UserId user_id
        +ChannelType channel
        +str channel_user_id
        +datetime created_at
    }

    class Conversation {
        +ConversationId id
        +UserId|None user_id
        +str|None title
        +list~ConversationMessage~ messages
        +datetime created_at
        +datetime updated_at
        +append_user_message(content) ConversationMessage
        +append_assistant_message(content, tool_calls) ConversationMessage
        +append_tool_result(tool_call_id, tool_name, content) ConversationMessage
        +ensure_accessible_by(actor_user_id)
        +recent_messages(limit) list~ConversationMessage~
    }

    class ConversationMessage {
        +MessageId id
        +int sequence_number
        +MessageRole role
        +str content
        +list~dict~ tool_calls
        +str tool_call_id
        +str tool_name
        +datetime created_at
    }

    class ChannelConversation {
        +int id
        +ConversationId conversation_id
        +ChannelType channel
        +str channel_chat_id
        +str channel_thread_id
        +datetime created_at
    }

    class ChannelMessage {
        +int id
        +MessageId internal_message_id
        +int channel_conversation_id
        +str channel_message_id
        +ChannelMessageType message_type
        +MessageDirection direction
        +DeliveryStatus delivery_status
        +mark_as_sent(channel_message_id)
        +mark_as_delivered()
        +mark_as_failed(reason)
    }

    Conversation "1" *-- "0..*" ConversationMessage : owns
    User "1" ..> "0..*" ChannelIdentity : referenced by
    ChannelConversation "1" ..> "0..*" ChannelMessage : referenced by
```

---

## 4. Detailed Specification by Bounded Context

### 4.1 Identity
- **Entities:**
  - `User` (Aggregate Root): `id: UserId`, `display_name: str | None`, `email: Email | None`, `password_hash: PasswordHash | None`, `is_active: bool`, `created_at`, `updated_at`.
  - `ChannelIdentity` (Aggregate Root): `id: int | None`, `user_id: UserId`, `channel: ChannelType`, `channel_user_id: str`, `created_at`.
- **Value Objects:** `UserId` (`str` UUID), `Email` (normalized lowercase, format validated), `PasswordHash` (non-empty hash string).
- **Invariants:**
  - `Email` must be valid format and unique across users when provided.
  - `ChannelIdentity` `(channel, channel_user_id)` is unique; `channel_user_id` cannot be blank.
  - Inactive users cannot authenticate.
- **Behaviors:** `User.update_profile()`, `User.change_password_hash()`, `User.can_authenticate()`.

### 4.2 Conversation
- **Entities:**
  - `Conversation` (Aggregate Root): `id: ConversationId`, `user_id: UserId | None`, `title: str | None`, `messages: list[ConversationMessage]`, `created_at`, `updated_at`.
  - `ConversationMessage` (Child Entity): `id: MessageId`, `sequence_number: int`, `role: MessageRole` (`system|user|assistant|tool`), `content: str | None`, `tool_calls: list[ToolCallPayload] | None`, `tool_call_id: str | None`, `tool_name: str | None`, `created_at`.
- **Value Objects:** `ConversationId`, `MessageId`, `SequenceNumber` (`>= 1`).
- **Invariants:**
  - `sequence_number` must be strictly increasing (`max + 1`) within a `Conversation` with no gaps or duplicates.
  - A `tool` message must carry a non-empty `tool_call_id` and `tool_name`.
  - An `assistant` message must carry either non-empty `content` or non-empty `tool_calls`.
  - Ownership: if `conversation.user_id is not None`, only that `user_id` may read or append to it (unless explicitly allowed for unowned channel sessions being claimed).
- **Behaviors:** `Conversation.append_user_message()`, `Conversation.append_assistant_message()`, `Conversation.append_tool_result()`, `Conversation.ensure_accessible_by(user_id, allow_unowned=False)`, `Conversation.assign_owner(user_id)`.

### 4.3 Channel
- **Entities:**
  - `ChannelConversation` (Aggregate Root): `id: int | None` (aligning with `BIGINT` DB schema—resolving the current `UUID` vs `int` mismatch in `app/modules/channel/domain/entities/`), `conversation_id: ConversationId`, `channel: ChannelType`, `channel_chat_id: str`, `channel_thread_id: str`, `created_at`.
  - `ChannelMessage` (Aggregate Root): `id: int | None`, `internal_message_id: MessageId`, `channel_conversation_id: int`, `channel_message_id: str`, `message_type: ChannelMessageType`, `direction: MessageDirection`, `delivery_status: DeliveryStatus`, `created_at`.
- **Value Objects:** `ExternalChatRef(channel, channel_chat_id, channel_thread_id)`.
- **Invariants:**
  - `channel_chat_id` and `channel_message_id` cannot be empty/whitespace.
  - Delivery state transitions follow a strict state machine:
    - Incoming (`USER`): starts as `RECEIVED`.
    - Outgoing (`ASSISTANT`): `PENDING` → `SENT` (requires `channel_message_id`) → `DELIVERED` → `READ`, or `PENDING`/`SENT` → `FAILED`.
    - *(Note: `DeliveryStatus` enum in `app/modules/channel/domain/enums/delivery_status.py` must be aligned to include `DELIVERED` and `READ` if those transitions are kept, or `mark_as_delivered`/`mark_as_read` removed if unused.)*
- **Behaviors:** `ChannelMessage.mark_as_sent()`, `mark_as_delivered()`, `mark_as_read()`, `mark_as_failed()`.

### 4.4 Product Catalog
- **Entities:**
  - `Product` (Aggregate Root): `id: ProductId`, `product_code: ProductCode`, `brand`, `model`, `name`, `os`, `base_price: Money | None` (USD), `specs: LaptopSpecs`, `stock: StockQuantity`, `tags`.
  - `ProductEnrichment` (Aggregate Root): `id: int | None`, `product_code: ProductCode`, `description`, `use_cases`, `target_users`, `key_features`, `limitations`, `normalized_attributes`, `status`, `model_name`, `prompt_version`, `source_hash`.
- **Value Objects:**
  - `ProductCode` (non-empty trimmed identifier).
  - `Money(amount: Decimal | float, currency: str)`: supports conversion via `CurrencyConversionRate` and enforces non-negative monetary values.
  - `StockQuantity(units: int)`: enforces `units >= 0` and exposes `is_available() -> bool`.
  - `ProductSearchCriteria`: domain filter object (converting target-currency price bounds to source currency before repository execution).
- **Invariants:**
  - `ProductCode`, `brand`, and `name` are mandatory.
  - `stock >= 0`; `price >= 0` when present.
  - `min_price <= max_price`, `min_ram <= max_ram`, etc. in `ProductSearchCriteria`.
- **Behaviors:** `Product.is_in_stock()`, `Product.price_in(currency, rate)`, `ProductEnrichment.is_stale(current_source_hash)`.

### 4.5 Knowledge
- **Entities:**
  - `KnowledgeDocument` (Aggregate Root): `id: DocumentId`, `source_type: str` (`"product"`), `source_id: str` (`product_code`), `title`, `content`, `metadata`, `source_hash: ContentHash`, `status: IndexingStatus`, `chunks: list[DocumentChunk]`.
  - `DocumentChunk` (Child Entity): `id: ChunkId`, `chunk_index: int`, `text: str`, `token_count: int`, `metadata: dict`.
- **Value Objects:** `ContentHash` (SHA-256 of source payload), `SearchScore(lexical_rank, vector_score, rrf_score, rerank_score)`.
- **Invariants:**
  - `chunks` have unique contiguous `chunk_index` values starting at `0`.
  - Re-chunking a document replaces prior chunks and updates `source_hash` atomically.
- **Behaviors:** `KnowledgeDocument.rebuild_chunks(new_content, new_hash, chunker)`, `KnowledgeDocument.mark_indexed()`, `KnowledgeDocument.mark_failed()`.

### 4.6 Agent
- **Domain / Execution Models (Stateless per Turn):**
  - `AgentTurn`: holds `conversation_id`, input `messages`, `max_iterations`, `executed_tool_calls`, generated intermediate messages, and final `answer`.
  - `ToolDefinition`: `name`, `description`, `parameters_schema` (JSON Schema), `handler`.
  - `ToolCall` / `ToolResult`: validated tool invocation & serialized payload.
- **Domain Services & Invariants:**
  - `ToolHistoryValidator`: guarantees every assistant `tool_call.id` is unique and matched 1:1 by a subsequent `role="tool"` response before calling `LLMPort`.
  - Iteration cap invariant: `1 <= iteration <= max_iterations`.

---

## 5. Domain Events

Using an in-process `EventBus` decouples side effects cleanly without distributed broker overhead:

| Event | Producer | Consumer(s) | Purpose |
| --- | --- | --- | --- |
| `ProductCatalogUpdated` | `Product Catalog` | `Knowledge` | Marks matching `KnowledgeDocument` stale or triggers incremental re-indexing. |
| `ProductEnriched` | `Product Catalog` | `Knowledge` | Rebuilds product RAG document incorporating new `use_cases`, `target_users`, and `description`. |
| `UserCreated` / `ChannelIdentityLinked` | `Identity` | `Conversation` (optional future) | Could retroactively claim unowned channel conversations if desired. |

> **Note on `/clear` coordination:** Clearing a `ChannelConversation` synchronously invokes `ConversationFacade.delete_conversation(...)` (or `archive_conversation(...)`) inside the same `UnitOfWork` rather than relying on an eventual-consistency event, preventing stale history from being read if the user immediately sends another message.
