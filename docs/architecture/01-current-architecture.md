# 01 — Current Architecture

> **Scope & Accuracy Note:** This document describes the **actual implemented state** of the `product-rag-chatbot` repository as observed in the source code. It explicitly distinguishes working runtime code from partially started refactoring artifacts, broken/stale code, and planned (unimplemented) features.

---

## 1. Executive Summary

The codebase is currently a **layered monolithic Python/FastAPI application in a mid-migration state**:

1. **Primary Runtime Path (Legacy Layered Monolith):** FastAPI routers (`app/api/routers/`) call agent orchestrators (`app/agents/`) and synchronous application services (`app/services/`), which execute raw SQL against PostgreSQL via `psycopg` (v3) repositories (`app/database/repositories/postgres/`).
2. **Incomplete DDD Scaffold (`app/modules/` & `app/shared/`):** A newer asynchronous SQLAlchemy 2.x + DDD module structure was started under `app/modules/` (`identity/`, `channel/`, plus empty placeholders for `agent/`, `conversation/`, `knowledge/`, `product_catalog/`). Only `POST /auth/login` uses `app/modules/identity/`; the rest of the runtime still uses the legacy `app/services/` and `app/database/` stack.
3. **External Client Process (`bots/telegram/`):** A standalone `python-telegram-bot` polling service communicates with the FastAPI backend over HTTP (`httpx`).
4. **RAG / Knowledge Status:** Semantic retrieval, document chunking, embeddings, and vector search are **not implemented**. Although `chromadb==1.5.9` is present in `requirements.txt` and a 7-phase roadmap exists in `development-plane.md`, all current product retrieval is deterministic SQL (`ILIKE` and column filters), supplemented by an offline LLM enrichment CLI script (`scripts/enrich_products.py`).

---

## 2. Current Project Structure

```text
product-rag-chatbot/
├── app/
│   ├── main.py                                  # FastAPI bootstrap, observability middleware, router registration
│   ├── api/
│   │   ├── dependencies.py                      # DI wiring (lru_cache singletons + OAuth2 current user)
│   │   └── routers/                             # auth.py, chat.py, channel_message.py, products.py, health.py
│   ├── agents/                                  # Agent loop, context builder, OpenAI adapter, tool execution
│   │   ├── ai/                                  # AIClient Protocol, OpenAIAdapter, AIClientFactory, DTOs
│   │   ├── prompts/                             # SYSTEM_PROMPT constant
│   │   ├── schemes/                             # ChatContext, AgentExecutionResult
│   │   ├── tools/                               # PRODUCT_TOOLS JSON schema, execute_product_tool, ToolCallHandler, ToolHistoryValidator
│   │   └── utils/                               # MessageMapper, AnswerFormatter, exceptions
│   ├── core/
│   │   ├── configs/config.py                    # Pydantic Settings (env vars for OpenAI, DB, JWT, currency, memory)
│   │   ├── constants/constant.py                # VALID_CHANNELS, VALID_MESSAGE_TYPES, VALID_DELIVERY_STATUSES
│   │   ├── exceptions/exception.py              # ConversationNotFoundError
│   │   └── observability/                       # ContextVars, structured JSON logging, HTTP trace middleware
│   ├── database/
│   │   ├── connection.py                        # Sync psycopg DatabaseConnection context manager
│   │   ├── migrations/
│   │   │   ├── postgres/                        # 001_create_products.sql, 002_create_chat_schema.sql, 003_create_product_enrichment.sql
│   │   │   └── sqlite/                          # Parallel SQLite SQL migrations (legacy)
│   │   └── repositories/
│   │       ├── postgres/                        # Active raw-SQL repositories
│   │       └── sqlite/                          # Broken/stale SQLite repositories
│   ├── models/                                  # Legacy Pydantic DTOs (User, Conversation, ConversationMessage, Product, ProductEnrichment)
│   ├── schemes/                                 # API/query schemas (ChatRequest/Response, ChannelDelivery*, ProductSearchFilters, Stock/PriceResponse)
│   ├── services/                                # Legacy sync services (ConversationService, ProductService, ProductEnrichmentService, etc.)
│   ├── utils/security.py                        # pwdlib Argon2/password hashing & PyJWT encode/decode
│   ├── shared/                                  # New shared infrastructure scaffold
│   │   ├── database/                            # Async SQLAlchemy engine, DeclarativeBase, session factory, DatabaseSettings
│   │   └── domain/enums/channel_type.py         # ChannelType StrEnum
│   └── modules/                                 # Partial DDD modular monolith scaffold
│       ├── identity/                            # Partially implemented (domain/, application/, infrastructure/)
│       ├── channel/                             # Domain entities/enums/ABCs only (plus empty application/, typo 'infrasturture/')
│       ├── agent/                               # Empty directory
│       ├── conversation/                        # Empty directory
│       ├── knowledge/                           # Empty directory
│       └── product_catalog/                     # Empty directory
├── bots/telegram/                               # Standalone Telegram bot process calling FastAPI via httpx
├── scripts/                                     # migrate.py, Sqlite_migrate.py, init_database.py, data_seed.py, enrich_products.py
├── evaluation/                                  # evaluate.py, metrics.py, datasets/product_questions.json
├── tests/                                       # conftest.py + test_*.py (currently broken due to stale imports)
├── data/                                        # CSV/XLSX datasets & local SQLite file
├── development-plane.md                         # 7-phase RAG retrieval roadmap (Indonesian)
└── readme.md                                    # Project overview (still references SQLite in several sections)
```

---

## 3. Main Application Modules

| Module / Package | Status | Primary Responsibility |
| --- | --- | --- |
| `app/api/` | **Active** | FastAPI HTTP routes (`health`, `auth`, `chat`, `products`, `channel_message`) and `@lru_cache` dependency wiring. |
| `app/agents/` | **Active** | Chat orchestration (`ChatbotOrchestrator`), prompt/history assembly (`ChatContextBuilder`), LLM tool-calling loop (`AgentExecutor`, `ToolCallHandler`), and OpenAI integration (`OpenAIAdapter`). |
| `app/services/` | **Active (except auth)** | Business coordination for conversations, messages, channel mappings, product search/pricing, and offline LLM enrichment. |
| `app/database/` | **Active (Postgres)** | Synchronous `psycopg` connection wrapper, SQL migrations, and raw SQL repositories. (`sqlite/` subfolder is stale/broken.) |
| `app/models/` & `app/schemes/` | **Active** | Pydantic models used simultaneously as internal transfer objects, DB row mappers, and API contracts. |
| `app/core/` | **Active** | Settings, constants, structured JSON logging, request-ID middleware, and `ConversationNotFoundError`. |
| `app/modules/identity/` | **Partially Active** | New async SQLAlchemy DDD module; wired only into `POST /auth/login` and brokenly referenced by `get_current_user`. |
| `app/modules/channel/` | **Scaffold / Unwired** | Contains domain entities, enums, and repository ABCs (with syntax/enum bugs); no infrastructure or application implementations. |
| `app/modules/{agent,conversation,knowledge,product_catalog}/` | **Empty** | Placeholder directories only. |
| `bots/telegram/` | **Active (External)** | Separate polling process translating Telegram updates into `/chat`, `/channel-messages/delivery`, and `/channel-messages/clear` HTTP requests. |

---

## 4. Existing Entities and Models

### 4.1 Legacy Pydantic Models (`app/models/`)

- `app/models/user.py` — `User(BaseModel)` (`frozen=True`): `id`, `display_name`, `email`, `created_at`, `updated_at`. Pure data transfer object; `password_hash` is intentionally excluded and queried separately.
- `app/models/conversation.py`:
  - `Conversation(BaseModel)`: `conversation_id` (aliased to `"id"`), `title`, `created_at`, `updated_at`. Note: `user_id` is absent from this Pydantic model even though the `conversations` table stores `user_id` and `chat.py` reads `conversation.get("user_id")`.
  - `ConversationMessage(BaseModel)`: `id`, `conversation_id`, `role`, `content`, `tool_calls`, `tool_call_id`, `tool_name`, `created_at`.
- `app/models/product.py` — `Product(BaseModel)`: 23 laptop attributes (`product_id`, `brand`, `model`, `product_code`, `name`, `os`, `price`, processor/RAM/display/GPU/storage/battery/tags/stock, `currency="USD"`), plus `from_row(cls, row)`.
- `app/models/product_enrichment.py`:
  - `ProductEnrichment(BaseModel)`: `id`, `product_code`, `description`, `use_cases`, `target_users`, `key_features`, `limitations`, `normalized_attributes`, `status`, `model_name`, `prompt_version`, `source_hash`, timestamps.
  - `ProductEnrichmentInput`, `ProductEnrichmentOutput`, `NormalizedAttribute`: LLM structured-output input/output schemas.

### 4.2 New Domain Entities (`app/modules/*/domain/entities/`)

- `app/modules/identity/domain/entities/user.py` — `User`: **Contains a bug** (`from openai import BaseModel` instead of `from pydantic import BaseModel`). Fields: `id`, `display_name`, `email`, `created_at`, `updated_at`. No domain methods.
- `app/modules/identity/domain/entities/channel_identity.py` — `ChannelIdentity(BaseModel)` (`frozen=True`): `id`, `user_id`, `channel: ChannelType`, `channel_user_id`, `created_at`. No domain methods.
- `app/modules/channel/domain/entities/channel_conversation.py` — `ChannelConversation(BaseModel)` (`frozen=True`): `id: UUID`, `conversation_id: UUID`, `channel: ChannelType`, `channel_chat_id`, `channel_thread_id`, `created_at`.
- `app/modules/channel/domain/entities/channel_message.py` — `ChannelMessage(BaseModel)` (`frozen=True`): Rich entity with state transition methods (`mark_as_sent`, `mark_as_delivered`, `mark_as_read`, `mark_as_failed`). **Currently broken:** `from __future__ import annotations` appears on line 5 after other imports (`SyntaxError`), and methods reference `DeliveryStatus.DELIVERED` / `DeliveryStatus.READ` which do not exist in `DeliveryStatus`.

### 4.3 SQLAlchemy ORM Models (`app/modules/identity/infrastructure/persistence/models/`)

- `UserModel(Base)` (`users` table) and `ChannelIdentityModel(Base)` (`channel_identities` table with `CheckConstraint` and `UniqueConstraint`). These are separate from the Pydantic entities and mapped via `_to_entity()` in the SQLAlchemy repositories.

---

## 5. Existing Services

| Service | Location | Dependencies | Responsibilities & Observations |
| --- | --- | --- | --- |
| `ConversationService` | `app/services/conversation_service.py` | Instantiates/wraps `ConversationRepository`, `UserRepository` (unused), `ChannelIdentityRepository`, `ChannelMessageRepository`, `ConversationLifecycleService`, `MessageService`, `ChannelIdentityService`, `ChannelMessageService` | **God-facade** returning raw `dict[str, Any]`. Orchestrates `prepare_message`, message saving, channel message mapping, channel clearing, and history retrieval. |
| `ConversationLifecycleService` | `app/services/conversation_lifecycle_service.py` | `ConversationRepository` (concrete), `VALID_CHANNELS` | Resolves/creates channel and API conversations, sets initial `title = message[:80]`, and enforces `validate_ownership`. Raises `ValueError("Conversation not found")` instead of `ConversationNotFoundError`. |
| `MessageService` | `app/services/message_service.py` | `ConversationRepository` (concrete) | Reads bounded history (`history_limit = 12`) and writes `user`, `assistant`, and `tool` messages. |
| `ChannelIdentityService` | `app/services/channel_identity_service.py` | `ChannelIdentityRepository` (concrete), `VALID_CHANNELS` | Resolves internal `user_id` from `(channel, channel_user_id)` — **but** short-circuits to `user_id` whenever `user_id is not None`. |
| `ChannelMessageService` | `app/services/channel_message_service.py` | `ChannelMessageRepository` (concrete), `VALID_MESSAGE_TYPES`, `VALID_DELIVERY_STATUSES` | Validates and stores `channel_messages` records; maps incoming user messages. |
| `ProductService` | `app/services/product_service.py` | `ProductRepository` (concrete), `get_settings()`, `ProductSearchFilters` | Applies `price * conversion_rate` (USD → IDR) on results; delegates `get_product_details`, `search_products`, `check_product_availability`, `get_total_stock`. **Bug:** does not convert `min_price`/`max_price` filter bounds back to USD. |
| `ProductEnrichmentService` | `app/services/product_enrichment_service.py` | `ProductRepository`, `ProductEnrichmentRepository`, `AIClient` | CLI-only batch/single LLM enrichment with retry loop, `time.sleep`, and an embedded 115-line laptop-analyst prompt. |
| `AuthenticationService` (legacy) | `app/services/authentication_service.py` | `UserRepository` (legacy `psycopg`), `app.utils.security` | Sync auth/JWT login. Superseded in `auth.py`, still exists on disk. |
| `AuthenticationService` (new) | `app/modules/identity/application/services/authentication_service.py` | `UserRepository` (ABC), `app.utils.security` | Async auth/JWT login; still coupled directly to concrete `app.utils.security` functions. |
| `UserService` (new) | `app/modules/identity/application/services/user_service.py` | `UserRepository` (ABC) | Async user CRUD; unused by any router; `create_user` cannot accept a password. |

---

## 6. Existing Repositories

### 6.1 Active PostgreSQL Repositories (`app/database/repositories/postgres/`)

All six repositories use synchronous `psycopg` (`DatabaseConnection`) and return either `dict[str, Any]` or Pydantic DTOs:

1. `UserRepository` (`user_repository.py`): `users` CRUD + `get_password_hash_by_email`.
2. `ChannelIdentityRepository` (`channel_identity_repository.py`): `channel_identities` CRUD returning raw `dict`.
3. `ChannelMessageRepository` (`channel_message_repository.py`): `channel_messages` CRUD + `list_by_chat` (joining `channel_conversations`).
4. `ConversationRepository` (`conversation_repository.py`, 470 lines): **God repository** spanning 4 tables (`conversations`, `conversation_messages`, `channel_conversations`, `channel_messages`). Serializes `sequence_number` allocation using `SELECT ... FROM conversations WHERE id = %s FOR UPDATE` followed by `MAX(sequence_number) + 1`.
5. `ProductRepository` (`product_repository.py`, 576 lines): Dynamic parameterized SQL filter builder (`_build_filter_clauses`, `_build_order_by`), `get_by_id`, `get_by_code`, `get_by_name`, `search`, `get_total_stock`, `insert`, `get_all`, `upsert_many`.
6. `ProductEnrichmentRepository` (`product_enrichment_repository.py`): `product_enrichments` CRUD + `upsert` serializing JSONB columns via `psycopg.types.json.Jsonb`.

### 6.2 New SQLAlchemy Repositories (`app/modules/identity/infrastructure/persistence/repositories/`)

- `SqlAlchemyUserRepository` and `SqlAlchemyChannelIdentityRepository` implement the `identity/domain/repositories/` ABCs using `AsyncSession`. Both call `flush()` + `refresh()` without `commit()`.

### 6.3 Stale / Unused Repositories

- `app/database/repositories/sqlite/*.py`: Legacy SQLite repositories that import PostgreSQL `DatabaseConnection` (`psycopg`) while executing SQLite `?`-parameterized queries.
- `app/modules/channel/domain/repositories/`: `ChannelConversationRepository` and `ChannelMessageRepository` (misspelled file `channel_mesage_repository.py`) ABCs with no implementations.

---

## 7. Database Architecture

Two parallel database stacks exist in the repository:

1. **Active Stack (PostgreSQL via `psycopg` 3.3.9):**
   - Configured via `Settings.database_url` in `app/core/configs/config.py`.
   - Managed by `app/database/connection.py` (`DatabaseConnection.connect()` opens and closes a new `psycopg.connect(...)` per context manager call—no connection pooling).
   - Schema defined by raw SQL migrations in `app/database/migrations/postgres/`:
     - `001_create_products.sql`: `products` (UUID `id`, unique `product_code`, specs, `price NUMERIC(12,2)`, `stock`).
     - `002_create_chat_schema.sql`: `users`, `channel_identities`, `conversations`, `channel_conversations`, `conversation_messages` (`JSONB` `tool_calls_json`, `(conversation_id, sequence_number)` unique), `channel_messages`.
     - `003_create_product_enrichment.sql`: `product_enrichments` (`FK product_code -> products.product_code`, `JSONB` arrays/attributes).
   - Applied via `python -m scripts.migrate`, tracked in `schema_migrations`.

2. **Scaffolded Stack (Async SQLAlchemy via `app/shared/database/`):**
   - Configured via a **separate** `DatabaseSettings` (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`) constructing `postgresql+asyncpg` URLs.
   - **Gap:** `asyncpg` is not installed in `requirements.txt`, `get_session()` never commits transactions, and no Alembic migrations exist.

---

## 8. API and Presentation Layer

- `app/main.py` registers `register_observability_middleware(app)` (assigning `X-Request-ID` and `X-Client-Channel` contextvars) and mounts five routers:
  - `GET /health` (`app/api/routers/health.py`) — Unauthenticated health check.
  - `POST /auth/login` (`app/api/routers/auth.py`) — `async def`, OAuth2 password form, delegates to new `modules.identity` `AuthenticationService`, returns JWT bearer token.
  - `POST /chat` & `GET /chat/{conversation_id}/history` (`app/api/routers/chat.py`) — Protected by `Depends(get_current_user)`. `chat()` delegates to `ChatbotOrchestrator.chat()`. `get_conversation_history()` **bypasses** `ConversationService.get_conversation_history()`, directly calling `conversation_service.conversations.get_conversation()` and checking `user_id` ownership inline in the router.
  - `POST /channel-messages/delivery` & `DELETE /channel-messages/clear` (`app/api/routers/channel_message.py`) — Protected by `Depends(get_current_user)`, injects `ConversationService` (not a Channel service), hardcodes `message_type="assistant"` in `/delivery`, and performs no ownership check in `/clear`.
  - `GET /products/{details,search,stock,price,stock/total}` (`app/api/routers/products.py`) — Protected by `Depends(get_current_user)`, delegates to `ProductService`, reads `service.target_currency` directly in `/price`.

---

## 9. External Integrations

1. **OpenAI Chat Completions (`app/agents/ai/`):**
   - `OpenAIAdapter` wraps `openai.OpenAI` behind `AIClient` `Protocol` (`create_completion` for tool-calling chat; `create_structured_completion` via `completions.parse` for product enrichment).
   - **Bug:** `app/api/dependencies.py` line 86 passes `api_key=settings.openai_api_key.get_secret_value` (missing `()`).
   - **Gap:** `OpenAIAdapter` does not translate `openai.AuthenticationError` into `ChatProviderAuthenticationError`.
2. **Telegram Bot (`bots/telegram/`):**
   - Separate process using `python-telegram-bot` polling (`main.py`, `handlers.py`) and `ProductApiClient` (`api_client.py` with `httpx.AsyncClient`).
   - Authenticates using a shared bot credential (`API_AUTH_USERNAME`/`API_AUTH_PASSWORD`) via `/auth/login`, forwards messages to `POST /chat` with `channel="telegram"`, `channel_chat_id`, `channel_thread_id`, `channel_user_id`, `channel_message_id`, splits replies at 4000 chars, and calls `POST /channel-messages/delivery` or `DELETE /channel-messages/clear`.
3. **Vector Database / Knowledge Retrieval:**
   - **Not implemented.** `chromadb==1.5.9` is in `requirements.txt` (unused), while `development-plane.md` plans Qdrant + BGE-M3 + BM25 + cross-encoder reranking.

---

## 10. Current Dependency Relationships

```mermaid
flowchart TB
    subgraph External
        TG[bots/telegram<br/>python-telegram-bot + httpx]
        OAI[(OpenAI API)]
        PG[(PostgreSQL)]
    end

    subgraph API["API Layer (app/api)"]
        R_AUTH[routers/auth.py]
        R_CHAT[routers/chat.py]
        R_CM[routers/channel_message.py]
        R_PROD[routers/products.py]
        DEPS[dependencies.py]
    end

    subgraph Agents["Agent Layer (app/agents)"]
        ORCH[ChatbotOrchestrator]
        CTX[ChatContextBuilder]
        EXEC[AgentExecutor]
        TCH[ToolCallHandler]
        PT[product_tools.py]
        OA[OpenAIAdapter]
    end

    subgraph Services["Legacy Services (app/services)"]
        CS[ConversationService]
        CLS[ConversationLifecycleService]
        MS[MessageService]
        CIS[ChannelIdentityService]
        CMS[ChannelMessageService]
        PS[ProductService]
        PES[ProductEnrichmentService]
    end

    subgraph LegacyDB["Legacy Repositories (app/database/repositories/postgres)"]
        CR_PG[ConversationRepository]
        PR_PG[ProductRepository]
        PER_PG[ProductEnrichmentRepository]
        CIR_PG[ChannelIdentityRepository]
        CMR_PG[ChannelMessageRepository]
        UR_PG[UserRepository]
    end

    subgraph NewModules["Partial New Scaffold (app/modules/identity)"]
        ID_AUTH[AuthenticationService]
        ID_SA[SqlAlchemyUserRepository]
    end

    TG -->|HTTP| R_AUTH & R_CHAT & R_CM
    R_AUTH --> DEPS
    R_CHAT & R_CM & R_PROD --> DEPS

    DEPS -->|Broken sync/Depends call| ID_AUTH
    DEPS --> ORCH & CS & PS & OA

    ORCH --> CTX & EXEC & CS
    CTX --> CS
    EXEC --> OA & TCH & PT
    OA --> OAI
    TCH --> CS & PS & PT
    PT --> PS

    CS --> CLS & MS & CIS & CMS & UR_PG
    CLS & MS --> CR_PG
    CIS --> CIR_PG
    CMS --> CMR_PG
    PS --> PR_PG
    PES --> PR_PG & PER_PG
    PES -.->|Reverse dependency: services -> agents| OA

    CR_PG & PR_PG & PER_PG & CIR_PG & CMR_PG & UR_PG --> PG
    ID_AUTH --> ID_SA --> PG
```

---

## 11. Existing Business Workflows

### 11.1 Inbound Chat & Tool-Calling Workflow (`POST /chat`)
1. Client (Web or Telegram bot) sends `ChatRequest` with `Authorization: Bearer <jwt>`.
2. `get_current_user` validates JWT (currently broken due to sync/Depends call into async `AuthenticationService`).
3. `chat.py` extracts `user_id` and calls `ChatbotOrchestrator.chat(...)`.
4. `ChatContextBuilder.build()` calls `ConversationService.prepare_message()`:
   - If `channel` is set: `ChannelIdentityService.resolve_user_id()` runs, then `ConversationLifecycleService.resolve_channel_conversation()` looks up or creates `(conversations, channel_conversations)`.
   - Otherwise: `ConversationLifecycleService.resolve_api_conversation()` creates or loads a conversation and checks `user_id` ownership.
   - Loads prior `history` (`limit=12`), persists the incoming `user` message (assigning `sequence_number` under `FOR UPDATE`), and—if `channel_message_id` is present—creates a `channel_messages` row (`type='user'`, `status='received'`).
5. `AgentExecutor.invoke()` validates message sequence via `ToolHistoryValidator`, then loops up to `max_iterations=5`:
   - Calls `OpenAIAdapter.create_completion(messages, tools=PRODUCT_TOOLS)`.
   - If tool calls are returned: `ToolCallHandler.handle()` appends the assistant tool-call message to in-memory `messages`, persists it via `ConversationService.save_tool_call_message()`, executes `execute_product_tool()`, appends each `role="tool"` message, and persists it via `ConversationService.save_tool_result()`.
   - When no tool calls remain, returns final `answer`.
6. `ChatbotOrchestrator.chat()` persists the final assistant message via `ConversationService.save_assistant_message()` and returns `ChatbotResult`.
7. If originating from Telegram, `bots/telegram/handlers.py` replies in Telegram and calls `POST /channel-messages/delivery` to record `channel_message_id` and `delivery_status="sent"`.

### 11.2 Offline Product Enrichment Workflow (`scripts/enrich_products.py`)
1. CLI loads products via `ProductRepository`, checks `ProductEnrichmentRepository` for existing enrichments (unless `--force`), formats a prompt in `ProductEnrichmentService`, calls `AIClient.create_structured_completion(..., ProductEnrichmentOutput)`, and upserts JSONB enrichments into `product_enrichments`.

---

## 12. Architectural Problems, Technical Debt & Implementation Status Matrix

### Implementation Status Summary
| Capability | Status | Details |
| --- | --- | --- |
| FastAPI HTTP shell & observability | **Implemented** | `main.py`, request ID & structured JSON logging middleware work. |
| SQL-based product catalog & stock | **Implemented** | `ProductRepository` + `ProductService` (with filter currency bug). |
| Conversational memory & tool history | **Implemented** | `ConversationRepository` + `ToolHistoryValidator` + `MessageMapper`. |
| Telegram channel integration | **Implemented** | External bot + `/chat` + `/channel-messages/{delivery,clear}`. |
| Product LLM enrichment | **Implemented (CLI only)** | `ProductEnrichmentService` + `scripts/enrich_products.py`; unused at chat time. |
| User / Auth DDD module (`app/modules/identity`) | **Partial / Broken** | Wired in `/auth/login`, broken in `get_current_user`, missing `asyncpg`, `User` entity imports `openai.BaseModel`. |
| Channel DDD module (`app/modules/channel`) | **Scaffold / Broken** | Domain entities/enums only, `SyntaxError` & missing enum values in `ChannelMessage`, empty app/infra. |
| Conversation / Agent / Product DDD modules | **Not Started** | Empty directories under `app/modules/`. |
| Knowledge / RAG (chunking, embeddings, vector DB) | **Not Implemented** | `app/modules/knowledge/` is empty; `chromadb` unused; Qdrant/BM25/reranker only in `development-plane.md`. |

### Critical Problems & Technical Debt
1. **Broken DI & Runtime Defects (`app/api/dependencies.py`):**
   - `get_current_user` calls `get_authentication_service().get_user_by_id(user_id)` without `Depends` and without `await`.
   - `get_ai_client` passes `settings.openai_api_key.get_secret_value` without `()`.
   - `app/modules/identity/domain/entities/user.py` imports `BaseModel` from `openai`.
   - `app/modules/channel/domain/entities/channel_message.py` has a misplaced `from __future__` import and references missing `DeliveryStatus.DELIVERED` / `DeliveryStatus.READ`.
2. **Dual Database Stacks & Broken SQLite Legacy:** Sync `psycopg` (active), async SQLAlchemy + `asyncpg` (incomplete, `asyncpg` not in `requirements.txt`, `get_session` never commits), and broken `sqlite/` repositories importing Postgres `DatabaseConnection`. Also `scripts/data_seed.py` passes a `Path` to Postgres `DatabaseConnection` and dicts to `ProductRepository.upsert_many`.
3. **Telegram Service-Account Identity Shadowing:** `bots/telegram` authenticates as `dev-user-001`, causing `ChannelIdentityService.resolve_user_id` to always return `dev-user-001` instead of resolving `channel_user_id` via `channel_identities`.
4. **Missing Authorization & Router Leaks:** `DELETE /channel-messages/clear` performs no ownership verification; `chat.py` reaches into `conversation_service.conversations` directly and enforces ownership inside the router; `ConversationLifecycleService.resolve_api_conversation` raises `ValueError` instead of `ConversationNotFoundError` (returning HTTP 400 instead of 404).
5. **God Coordinator & God Repository:** `ConversationService` and `ConversationRepository` conflate Identity, Conversation, and Channel responsibilities.
6. **Agent ↔ Service Coupling:** `Agent` directly drives `ConversationService` and Channel metadata, while `ProductEnrichmentService` depends back on `app.agents.ai.ai_client`.
7. **Product Filter Currency Mismatch:** `ProductService.search_products` converts output prices USD → IDR, but never converts `min_price`/`max_price` filters IDR → USD before querying `ProductRepository`.
8. **Broken Test Suite:** `tests/conftest.py` imports removed modules (`app.agents.chatbot_service`, `app.services.conversation_store`).

---

## 13. Unresolved Questions

1. **Runtime Concurrency Model:** Should the refactored application standardize on **async SQLAlchemy (`asyncpg` / `psycopg` async)** across all modules, or synchronous SQLAlchemy + `psycopg`? (Currently `auth.py` is `async`, while `chat.py` and `products.py` are sync.)
2. **Vector Store Choice:** `requirements.txt` contains `chromadb==1.5.9`, whereas `development-plane.md` specifies **Qdrant + BGE-M3**. Which vector backend is the target for the `Knowledge` context?
3. **Telegram Bot Authentication Model:** Should `bots/telegram` authenticate with a dedicated service/channel credential (API key or `service` role JWT) so end-user resolution via `channel_identities` works cleanly without impersonating `dev-user-001`?
4. **SQLite Support:** Is SQLite still required for local development/tests, or should PostgreSQL (plus testcontainers / in-memory fakes for unit tests) be the sole supported database?
