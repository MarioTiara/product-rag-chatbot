# 03 — Bounded Contexts

> **Purpose:** Define clear boundaries, responsibilities, contracts, and exclusions for each of the six bounded contexts in the target DDD Modular Monolith, grounded in the existing codebase.

---

## 1. Identity

- **Business Purpose:** Authenticate principals, manage application user accounts, and map external channel accounts (e.g., Telegram users) to internal user identities.
- **Responsibilities:**
  - User registration, profile management, and email uniqueness enforcement.
  - Password verification and JWT access-token issuance/validation.
  - Service/channel-client authentication (separating machine clients like the Telegram bot from end-user identity).
  - Linking and resolving external `(channel, channel_user_id)` pairs to internal `user_id`s.
- **Scope and Boundaries:** Owns `users` and `channel_identities` tables. Replaces legacy `app/services/authentication_service.py`, `app/services/channel_identity_service.py`, and completes `app/modules/identity/`.
- **Core Domain Concepts:** `User`, `ChannelIdentity`, `Email`, `PasswordHash`, `AuthPrincipal`.
- **Entities:** `User`, `ChannelIdentity`.
- **Value Objects:** `UserId`, `Email`, `PasswordHash`, `ExternalChannelUser` (`(channel, channel_user_id)`).
- **Aggregates & Aggregate Roots:**
  - `User` (root): owns account identity, profile, email, and credential hash.
  - `ChannelIdentity` (root): owns mapping between `(ChannelType, channel_user_id)` and `UserId`.
- **Repository Interfaces:** `UserRepository`, `ChannelIdentityRepository`.
- **Application Use Cases:** `AuthenticateUser`, `VerifyAccessToken`, `CreateUser`, `UpdateUser`, `LinkChannelIdentity`, `ResolveChannelUser`.
- **Domain Services:** None required unless cross-entity identity-merging rules are added later.
- **Infrastructure Responsibilities:** `UserModel`, `ChannelIdentityModel`, SQLAlchemy repositories, `PwdlibPasswordHasher` (`pwdlib`), `JwtTokenProvider` (`PyJWT`).
- **Dependencies on Other Bounded Contexts:** **None** (depends only on `shared/domain` such as `ChannelType`).
- **Explicitly Excluded Responsibilities:**
  - Does **not** own chat sessions, conversation ownership checks, or channel chat/thread mappings (`channel_conversations`).
  - Does **not** embed FastAPI `HTTPException` or `OAuth2PasswordBearer` inside domain/application services.

---

## 2. Conversation

- **Business Purpose:** Maintain canonical, ordered conversational memory and enforce user ownership over conversation sessions.
- **Responsibilities:**
  - Creating, loading, listing, renaming, and deleting conversations.
  - Appending messages in strict chronological `sequence_number` order (`user`, `assistant`, `tool`, `system`).
  - Retrieving bounded recent history for context windows (`chat_history_limit`) and full history for API inspection.
  - Enforcing conversation access/ownership rules (`user_id` match, with explicit rules for unowned/anonymous channel conversations).
- **Scope and Boundaries:** Owns `conversations` and `conversation_messages` tables. Extracts pure conversation logic out of legacy `ConversationService`, `ConversationLifecycleService`, `MessageService`, and `ConversationRepository`.
- **Core Domain Concepts:** `Conversation`, `ConversationMessage`, `MessageRole`, `SequenceNumber`, `ToolCallRecord`.
- **Entities:** `Conversation` (root), `ConversationMessage` (child entity).
- **Value Objects:** `ConversationId`, `MessageId`, `SequenceNumber`, `MessageRole`.
- **Aggregates & Aggregate Roots:**
  - `Conversation` (root) containing ordered `ConversationMessage` items.
- **Repository Interfaces:** `ConversationRepository` (scoped strictly to `conversations` and `conversation_messages`).
- **Application Use Cases:** `CreateConversation`, `GetConversation`, `ListUserConversations`, `AppendConversationMessages`, `GetConversationHistory`, `DeleteConversation`, `ClaimConversationOwnership`.
- **Domain Services:** Ownership/access policy validation if multi-actor rules expand; otherwise encapsulated on `Conversation.ensure_accessible_by(actor_id)`.
- **Infrastructure Responsibilities:** `ConversationModel`, `ConversationMessageModel`, `SqlAlchemyConversationRepository` (preserving pessimistic row lock `SELECT ... FOR UPDATE` or atomic sequence allocation during message append).
- **Dependencies on Other Bounded Contexts:** References `user_id` as a scalar ID from **Identity** (via `contracts/` or principal ID passed from API/workflow). **No dependency** on `Channel`, `Agent`, `Product Catalog`, or `Knowledge`.
- **Explicitly Excluded Responsibilities:**
  - Does **not** know about Telegram, WhatsApp, `channel_chat_id`, `channel_thread_id`, or `delivery_status`.
  - Does **not** format OpenAI prompts or call LLMs.

---

## 3. Channel

- **Business Purpose:** Bridge external messaging platforms (Telegram, Web, WhatsApp) with internal conversations and track external message delivery/idempotency.
- **Responsibilities:**
  - Binding an external chat/thread `(channel, channel_chat_id, channel_thread_id)` to an internal `conversation_id`.
  - Recording inbound external message mappings (`channel_message_id` → `internal_message_id`) and outbound delivery lifecycles (`pending` → `sent` → `failed` / `delivered`).
  - Clearing/unbinding channel conversations while coordinating deletion or detachment of the linked internal conversation.
  - Enforcing channel-specific constraints (e.g., Telegram 4000-char message splitting in the Telegram adapter).
- **Scope and Boundaries:** Owns `channel_conversations` and `channel_messages` tables, plus channel adapter boundary (`bots/telegram/` or future webhook routers). Completes `app/modules/channel/` and replaces `ChannelMessageService` + channel methods in `ConversationRepository`/`ConversationLifecycleService`.
- **Core Domain Concepts:** `ChannelConversation`, `ChannelMessage`, `ChannelType`, `DeliveryStatus`, `MessageDirection`, `ChannelMessageType`.
- **Entities:** `ChannelConversation`, `ChannelMessage`.
- **Value Objects:** `ChannelConversationId` (`int`, matching PostgreSQL `BIGINT` identity), `ExternalChatRef` (`channel`, `channel_chat_id`, `channel_thread_id`), `ChannelMessageId`.
- **Aggregates & Aggregate Roots:**
  - `ChannelConversation` (root): enforces uniqueness of `(channel, channel_chat_id, channel_thread_id)`.
  - `ChannelMessage` (root): enforces delivery state machine (`mark_as_sent`, `mark_as_failed`, etc.) and uniqueness of `(channel_conversation_id, channel_message_id)`.
- **Repository Interfaces:** `ChannelConversationRepository`, `ChannelMessageRepository` (fixing existing filename typo `channel_mesage_repository.py`).
- **Application Use Cases:** `ResolveOrCreateChannelConversation`, `RecordIncomingChannelMessage`, `RecordOutboundDelivery`, `ClearChannelConversation`.
- **Domain Services:** None currently needed; state transitions live on `ChannelMessage`.
- **Infrastructure Responsibilities:** `ChannelConversationModel`, `ChannelMessageModel`, SQLAlchemy repositories, and external channel transport adapters (`bots/telegram/`).
- **Dependencies on Other Bounded Contexts:**
  - **Conversation** (`contracts/ConversationFacade`): creates or deletes the linked internal `Conversation` when resolving or clearing a `ChannelConversation`, and validates ownership before clearing.
  - **Identity** (`contracts/IdentityFacade`): optionally resolves `channel_user_id` → `user_id` at inbound channel entry (or handled by the top-level Chat Turn Coordinator).
- **Explicitly Excluded Responsibilities:**
  - Does **not** execute LLM prompts, tool calls, or product queries.
  - Does **not** manage `conversation_messages` directly.

---

## 4. Product Catalog

- **Business Purpose:** Serve as the authoritative source of truth for laptop catalog specifications, inventory stock, pricing/currency conversion, and structured product enrichment metadata.
- **Responsibilities:**
  - Managing product CRUD/upserts (CSV seeding, catalog updates) keyed by `product_code`.
  - Structured attribute filtering (`ProductSearchCriteria`), sorting, product detail lookup, stock availability checks, and aggregate stock calculations.
  - Deterministic currency conversion (e.g., USD storage → IDR presentation, **including** converting incoming `min_price`/`max_price` filter bounds from target currency back to USD).
  - Generating and storing structured AI product enrichments (`ProductEnrichment`) for catalog items.
- **Scope and Boundaries:** Owns `products` and `product_enrichments` tables. Consolidates `ProductService`, `ProductRepository`, `ProductEnrichmentService`, `ProductEnrichmentRepository`, and `scripts/enrich_products.py`.
- **Core Domain Concepts:** `Product`, `ProductEnrichment`, `Money`, `StockLevel`, `ProductSearchCriteria`, `CurrencyConversionPolicy`.
- **Entities:** `Product` (root), `ProductEnrichment` (independent root keyed by `product_code`).
- **Value Objects:** `ProductId`, `ProductCode`, `Money` (`amount`, `currency`), `HardwareSpecs` (processor, RAM, storage, display, GPU, battery), `StockQuantity`.
- **Aggregates & Aggregate Roots:**
  - `Product` (root): owns specs, base price, and stock invariants (`stock >= 0`).
  - `ProductEnrichment` (separate root referencing `ProductCode`): has an independent asynchronous/CLI write lifecycle and versioning (`model_name`, `prompt_version`, `source_hash`) without locking `Product` stock/price updates.
- **Repository Interfaces:** `ProductRepository`, `ProductEnrichmentRepository`.
- **Application Use Cases:** `GetProductDetails`, `SearchProducts`, `CheckProductAvailability`, `GetTotalStock`, `UpsertProductsBatch`, `EnrichProduct`, `EnrichCatalogBatch`.
- **Domain Services:** `CurrencyConverter` (pure conversion for output prices and filter bounds).
- **Infrastructure Responsibilities:** `ProductModel`, `ProductEnrichmentModel`, SQLAlchemy repositories, `EnrichmentGeneratorPort` adapter (wrapping OpenAI structured output), CSV seed/enrichment CLI runners.
- **Dependencies on Other Bounded Contexts:**
  - **None** at the domain/application level! (Breaks the current reverse dependency where `ProductEnrichmentService` imports `app.agents.ai.ai_client`; instead defines its own `EnrichmentGeneratorPort` implemented in infrastructure.)
  - Emits domain events (`ProductUpserted`, `ProductEnriched`) consumed optionally by **Knowledge**.
- **Explicitly Excluded Responsibilities:**
  - Does **not** perform vector embeddings, text chunking, BM25 indexing, or semantic RAG search.
  - Does **not** depend on `Agent` or `Conversation`.

---

## 5. Knowledge

- **Business Purpose:** Transform product data, enrichments, and store knowledge into searchable lexical/vector representations to answer semantic, use-case, and recommendation queries accurately.
- **Responsibilities:**
  - Building natural-language knowledge documents from structured product + enrichment data (e.g., `ProductDocumentBuilder` planned in `development-plane.md`).
  - Splitting/chunking documents when needed, tracking `source_hash` for incremental re-indexing.
  - Generating dense embeddings (e.g., BGE-M3 or OpenAI embeddings) and maintaining BM25 lexical + vector indexes (Qdrant or Chroma).
  - Hybrid retrieval (BM25 + Vector search + Reciprocal Rank Fusion) and cross-encoder reranking.
- **Scope and Boundaries:** **Net-new module** (`app/modules/knowledge/`). Owns knowledge document metadata/chunk tables (if persisted in PostgreSQL) and vector/BM25 indexes.
- **Core Domain Concepts:** `KnowledgeDocument`, `DocumentChunk`, `RetrievalQuery`, `RetrievedPassage`, `RelevanceScore`.
- **Entities:** `KnowledgeDocument` (root), `DocumentChunk` (child entity).
- **Value Objects:** `DocumentId`, `SourceReference` (`source_type`, `source_id`/`product_code`), `ContentHash`, `EmbeddingVector`.
- **Aggregates & Aggregate Roots:**
  - `KnowledgeDocument` (root) owning its `DocumentChunk` collection and indexing status (`pending`, `indexed`, `stale`, `failed`).
- **Repository Interfaces:** `KnowledgeDocumentRepository`, `VectorIndexRepository` (port), `LexicalIndexRepository` (port).
- **Application Use Cases:** `SyncProductDocuments`, `IngestDocument`, `IndexPendingDocuments`, `SearchKnowledge` (vector/BM25/hybrid + rerank).
- **Domain Services:** `ChunkingPolicy`, `ReciprocalRankFusion` (pure ranking/fusion algorithm).
- **Infrastructure Responsibilities:** PostgreSQL metadata persistence, embedding model client (BGE-M3 / OpenAI), vector store client (Qdrant or Chroma), BM25 index (`rank-bm25`), reranker adapter.
- **Dependencies on Other Bounded Contexts:**
  - **Product Catalog** (`contracts/ProductCatalogFacade` or domain events): reads product + enrichment snapshots to build documents and optionally hydrates live stock/price during recommendation queries—never reads `products` SQL tables directly.
- **Explicitly Excluded Responsibilities:**
  - Does **not** act as the source of truth for live product prices or stock quantities.
  - Does **not** run conversational LLM loops or manage chat history.

---

## 6. Agent

- **Business Purpose:** Orchestrate multi-step AI reasoning, prompt construction, tool selection/execution, and grounded response generation.
- **Responsibilities:**
  - Assembling LLM prompt messages (`SYSTEM_PROMPT`, mapped conversation history, user query).
  - Executing the bounded iterative tool-calling loop (`AgentExecutor`, `max_iterations`).
  - Managing a generic `ToolRegistry` and dispatching requested tool calls to registered adapters.
  - Validating tool-call / tool-result sequence integrity (`ToolHistoryValidator`) before provider calls.
  - Translating LLM provider failures into typed application/domain exceptions (e.g., `ChatProviderAuthenticationError`).
- **Scope and Boundaries:** Consolidates `app/agents/` into `app/modules/agent/`, stripping out `ConversationService` persistence and Channel metadata.
- **Core Domain Concepts:** `AgentTurn`, `ToolDefinition`, `ToolCall`, `ToolResult`, `PromptPolicy`.
- **Entities / Models:** `AgentTurn` (or `AgentExecutionResult`), `ToolCall`, `ToolResult` (lightweight execution models; stateless across HTTP requests).
- **Value Objects:** `ToolName`, `ToolArguments`, `SystemPrompt`.
- **Aggregates & Aggregate Roots:** `AgentExecution` / `AgentTurn` (ephemeral orchestration aggregate per turn—not persisted as its own table unless audit tracing is introduced).
- **Repository Interfaces:** None required initially (conversational persistence belongs to **Conversation**).
- **Application Use Cases & Services:** `ExecuteAgentTurn` (accepts normalized conversation history + user message, returns final answer + generated intermediate tool messages + execution metadata), `PromptBuilder`, `MessageMapper` (application-layer mapping between contract history DTOs and `LLMPort` messages).
- **Domain Services:** `ToolHistoryValidator` (pure domain invariant checking tool-call ↔ tool-result pairing).
- **Infrastructure Responsibilities:** `OpenAIAdapter` (implementing `LLMPort`), `CatalogToolAdapter` (bridging to `ProductCatalogFacade`), `KnowledgeToolAdapter` (bridging to `KnowledgeFacade`).
- **Dependencies on Other Bounded Contexts:**
  - **Product Catalog** (`contracts/ProductCatalogFacade` via `CatalogToolAdapter`).
  - **Knowledge** (`contracts/KnowledgeFacade` via `KnowledgeToolAdapter`).
  - **No direct dependency** on `Identity`, `Channel`, or `Conversation` repositories/services. (The top-level `ChatTurnCoordinator` in `app/bootstrap/workflows/` mediates between `Identity`/`Channel`/`Conversation` and `Agent`.)
- **Explicitly Excluded Responsibilities:**
  - Does **not** resolve users, channel threads, or channel delivery records.
  - Does **not** directly own SQL queries, DB connections, or currency conversion rules.

---

## 7. Shared Concepts & Avoiding Unnecessary Duplication

To keep the Modular Monolith cohesive without creating a bloated `shared/` dumping ground:

| Concept | Current State | Target Placement & Rationale |
| --- | --- | --- |
| `ChannelType` (`telegram`, `whatsapp`, `web`) | Duplicated across `VALID_CHANNELS`, `ConversationRepository.VALID_CHANNELS`, `ChannelDeliveryRequest`, and `shared/domain/enums/channel_type.py`. | **Keep in `shared/domain/enums/channel_type.py`**. Genuinely shared by `Identity`, `Channel`, and observability. Delete all string-set duplicates. |
| `MessageRole` (`system`, `user`, `assistant`, `tool`) | Strings in `ConversationRepository` and `MessageMapper`. | **Owned by `Conversation`**, mapped at boundary into `Agent`'s `LLMRole`. Do not share ORM/domain classes across them. |
| `DeliveryStatus` & `MessageDirection` | Duplicated in `constant.py` and `modules/channel/domain/enums/`. | **Owned exclusively by `Channel`**. Delete `app/core/constants/constant.py`. |
| `ProductSearchFilters` | Duplicated between `app/schemes/product.py` and `PRODUCT_TOOLS` JSON Schema in `product_tools.py` (with type drift). | **Owned by `Product Catalog` (`contracts/ProductSearchCriteria`)**. `Agent`'s `CatalogToolAdapter` generates or derives its tool JSON schema from `ProductSearchCriteria` so schema drift is impossible. |
| `AIClient` / OpenAI SDK | Shared ad-hoc between `Agent` and `ProductEnrichmentService`. | Each context defines **only the port it needs** (`LLMPort` in `Agent`; `EnrichmentGeneratorPort` in `Product Catalog`). Infrastructure can reuse one configured `OpenAI` client instance without coupling the two domains. |
| Generic `BaseRepository[T]` | Not present; avoid adding one. | **Do not create** a generic CRUD repository base class—each aggregate has distinct query needs (e.g., `ProductRepository` rich filtering vs. `ConversationRepository` locked sequence appends). |

---

## 8. Unresolved Questions

1. **Cross-Context Clear Conversation Semantics:** When Telegram `/clear` deletes a `ChannelConversation`, should the underlying `Conversation` and `ConversationMessage` rows be hard-deleted (current behavior in `ConversationService.clear_channel_conversation`) or soft-archived/detached so historical audit data is preserved?
2. **Knowledge Persistence Scope:** Should `KnowledgeDocument` and `DocumentChunk` metadata be stored in PostgreSQL alongside the vector store (recommended for `source_hash` incremental sync and BM25 persistence), or purely in JSON/vector payloads as sketched in `development-plane.md`?
3. **Anonymous Channel Users:** When a Telegram `channel_user_id` has no entry in `channel_identities`, should **Identity** auto-provision an anonymous `User` + `ChannelIdentity`, or should `Conversation.user_id` remain `None` (current schema allows `ON DELETE SET NULL` / nullable `user_id`)?
