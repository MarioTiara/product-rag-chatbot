# 06 — Incremental Migration Plan

> **Strategy:** Evolve the existing codebase incrementally via vertical module slices (**Strangler Fig inside the monolith**), avoiding a risky big-bang rewrite while keeping FastAPI HTTP endpoints and the Telegram bot functional at every step.

---

## 1. Summary of Current Architectural Gaps

1. **Mid-migration breakage:** `app/api/dependencies.py` mixes legacy `psycopg` repos with async `app/modules/identity/`, fails to `await` `get_user_by_id`, passes `Depends(...)` outside FastAPI resolution, and omits `()` on `settings.openai_api_key.get_secret_value`.
2. **Broken domain scaffolds:** `app/modules/identity/domain/entities/user.py` imports `openai.BaseModel`; `app/modules/channel/domain/entities/channel_message.py` has a `SyntaxError` (`from __future__` position) and missing `DeliveryStatus` enum values.
3. **Dual DB configs & missing async driver:** `app/shared/database/config.py` targets `postgresql+asyncpg` (not in `requirements.txt`), `get_session()` never commits, while runtime uses sync `psycopg` (`app/database/connection.py`). `app/database/repositories/sqlite/` and `scripts/data_seed.py` contain broken SQLite remnants.
4. **Monolithic coupling:** `ConversationService` + `ConversationRepository` combine Identity, Channel, and Conversation; `Agent` drives persistence and channel metadata; `ProductEnrichmentService` depends back on `app.agents.ai.ai_client`.
5. **Logic bugs & missing features:** `ProductService` fails to convert `min_price`/`max_price` filters; `ChannelIdentityService` shadows `channel_user_id` with `dev-user-001`; `/channel-messages/clear` lacks authorization; `ConversationLifecycleService` returns 400 instead of 404 for missing conversations; `Knowledge` RAG module is completely unimplemented; `tests/conftest.py` fails on stale imports.

---

## 2. Migration Phases & Dependencies

```mermaid
flowchart LR
    P0["Phase 0<br/>Baseline Stabilization & DB Decision"] --> P1["Phase 1<br/>Identity Module"]
    P0 --> P2["Phase 2<br/>Product Catalog Module"]
    P1 --> P3["Phase 3<br/>Conversation & Channel Modules"]
    P2 --> P4["Phase 4<br/>Agent Module & ChatTurnCoordinator"]
    P3 --> P4
    P2 --> P5["Phase 5<br/>Knowledge (RAG) Module"]
    P5 --> P4_RAG["Phase 6<br/>RAG Tool Integration & Legacy Cleanup"]
    P4 --> P4_RAG
```

---

### Phase 0 — Stabilize Baseline, Fix Critical Defects & Unify DB Strategy
- **Goal:** Establish a green test suite, fix immediate runtime crashes, and choose a single SQLAlchemy + UnitOfWork stack.
- **Tasks:**
  1. **Decide DB driver & concurrency:** Standardize on async SQLAlchemy (`asyncpg` or `psycopg` async) OR sync SQLAlchemy (`psycopg`). Unify `app/core/configs/config.py` and `app/shared/database/config.py` into `app/shared/config/settings.py`, and implement `UnitOfWork` commit/rollback semantics in `app/shared/database/`.
  2. **Fix immediate defects:**
     - Fix `get_current_user` and `get_ai_client` (`get_secret_value()`) in `app/api/dependencies.py`.
     - Fix `User` import (`pydantic.BaseModel`) in `app/modules/identity/domain/entities/user.py`.
     - Fix `from __future__` ordering and `DeliveryStatus` mismatch in `app/modules/channel/domain/entities/channel_message.py` (and rename `channel_mesage_repository.py` and `infrasturture/`).
     - Fix `ConversationLifecycleService.resolve_api_conversation` to raise `ConversationNotFoundError` (404) instead of `ValueError` (400).
     - Fix `tests/conftest.py` stale imports (`app.agents.chatbot_service`, `app.services.conversation_store`).
  3. **Remove dead/broken SQLite code** (`app/database/repositories/sqlite/`, `app/database/migrations/sqlite/` if PostgreSQL-only is confirmed) and fix `scripts/data_seed.py` to use `Product` entities and PostgreSQL `DatabaseConnection`.
- **Files Affected:** `app/api/dependencies.py`, `app/shared/*`, `app/core/configs/config.py`, `app/modules/identity/domain/entities/user.py`, `app/modules/channel/*`, `app/services/conversation_lifecycle_service.py`, `scripts/data_seed.py`, `tests/conftest.py`.
- **Definition of Done:** `pytest` runs cleanly and passes existing tests; `/health`, `/auth/login`, `/chat`, and `/products/*` boot and respond without DI errors.

---

### Phase 1 — Complete the **Identity** Bounded Context
- **Goal:** Fully replace legacy auth and channel-identity resolution with `app/modules/identity/`.
- **Tasks:**
  1. Introduce `PasswordHasherPort` and `TokenProviderPort` in `modules/identity/application/ports/` and move `app/utils/security.py` logic into `modules/identity/infrastructure/security/`.
  2. Implement `ChannelIdentityService` inside `modules/identity/application/services/` using `ChannelIdentityRepository`.
  3. Introduce **Service Client vs. End-User** authentication (so `bots/telegram` authenticates as a service principal without impersonating `dev-user-001`, allowing `(channel, channel_user_id)` resolution to work).
  4. Expose `IdentityFacade` + DTOs in `modules/identity/contracts/` and move `auth.py` into `modules/identity/api/`.
  5. Remove legacy `app/services/authentication_service.py`, `app/services/channel_identity_service.py`, `app/models/user.py`, `app/database/repositories/postgres/{user,channel_identity}_repository.py`.
- **Dependencies:** Phase 0.
- **Definition of Done:** Unit tests verify `User`, `ChannelIdentity`, password hashing, and token verification without DB; integration tests verify `SqlAlchemyUserRepository` and `SqlAlchemyChannelIdentityRepository` against PostgreSQL; `/auth/login` and `get_current_user` pass E2E tests.

---

### Phase 2 — Extract the **Product Catalog** Bounded Context
- **Goal:** Isolate product search, pricing/currency conversion, and enrichment from Agent and API schemas.
- **Tasks:**
  1. Create `app/modules/product_catalog/` (`contracts/`, `domain/`, `application/`, `infrastructure/`, `api/`).
  2. Implement `Product`, `ProductEnrichment`, `Money`, `StockQuantity`, `ProductSearchCriteria`, and `CurrencyConverter` in `domain/`.
  3. **Fix currency filter bug:** Convert `min_price`/`max_price` in `ProductSearchCriteria` from target currency to source currency (USD) before repository query.
  4. Define `EnrichmentGeneratorPort` in `product_catalog/application/ports/` and implement `OpenAIEnrichmentAdapter` in `infrastructure/ai/`, removing `ProductEnrichmentService`'s import of `app.agents.ai.ai_client`.
  5. Implement SQLAlchemy models and repositories for `products` and `product_enrichments`.
  6. Migrate `/products/*` router and `scripts/enrich_products.py` + `scripts/data_seed.py` (which Phase 0 stabilized on legacy `ProductRepository`) to use `ProductCatalogFacade` / application services.
  7. Delete legacy `app/services/product_enrichment_service.py`, `app/models/product_enrichment.py`, and `app/database/repositories/postgres/product_enrichment_repository.py`. Keep a thin compatibility shim in `app/services/product_service.py` (delegating to `ProductCatalogFacade`) until **Phase 4**, because `app/agents/tools/product_tools.py` and `ToolCallHandler` still depend on `ProductService` until `CatalogToolAdapter` replaces them.
- **Dependencies:** Phase 0. (Can run in parallel with Phase 1.)
- **Definition of Done:** Bidirectional filter/result currency conversion verified by unit & integration tests; enrichment CLI works via `EnrichmentGeneratorPort`; zero imports from `app/agents/` inside `product_catalog`; `/products/*` and `/chat` product tool calls both pass E2E tests.

---

### Phase 3 — Split **Conversation** and **Channel** Bounded Contexts
- **Goal:** Decompose `ConversationService` and the 470-line `ConversationRepository` into separate `conversation` and `channel` modules.
- **Tasks:**
  1. Build `app/modules/conversation/`:
     - `Conversation` aggregate root + `ConversationMessage` child entity enforcing monotonic `sequence_number` and ownership (`ensure_accessible_by`).
     - `SqlAlchemyConversationRepository` owning only `conversations` and `conversation_messages` (retaining `FOR UPDATE` locking on sequence allocation).
     - `ConversationFacade` (`contracts/`) and `/chat/{conversation_id}/history` (or `/conversations/*`) thin router with **no** inline ownership checks in the router.
  2. Build `app/modules/channel/`:
     - Fix and align `ChannelConversation` (`id: int | None` matching DB `BIGINT` or migrate schema to UUID—decide explicitly in Phase 0/3) and `ChannelMessage` state transitions.
     - `SqlAlchemyChannelConversationRepository` & `SqlAlchemyChannelMessageRepository` owning `channel_conversations` and `channel_messages`.
     - `ChannelRoutingService` & `ChannelDeliveryService`, fixing `/channel-messages/clear` authorization and moving hardcoded `"assistant"` defaults out of the router.
  3. Replace the internals of `app/services/conversation_service.py` with a thin backward-compatible adapter delegating to `ConversationFacade`, `ChannelFacade`, and `IdentityFacade` so `ChatbotOrchestrator`, `ChatContextBuilder`, and `ToolCallHandler` keep working uninterrupted until Phase 4. Delete `app/services/{conversation_lifecycle,message,channel_message}_service.py` and `app/database/repositories/postgres/{conversation,channel_message}_repository.py` once no callers remain.
- **Dependencies:** Phase 1 (Identity contracts).
- **Definition of Done:** `Conversation` unit tests verify sequence & ownership invariants; `ChannelMessage` unit tests verify state transitions; `/chat/{id}/history` and `/channel-messages/{delivery,clear}` pass integration/E2E tests.

---

### Phase 4 — Refactor **Agent** Module & Introduce `ChatTurnCoordinator`
- **Goal:** Make `Agent` purely responsible for LLM prompting and tool execution, removing all `Conversation` and `Channel` coupling.
- **Tasks:**
  1. Create `app/modules/agent/` (`contracts/`, `domain/`, `application/`, `infrastructure/`).
  2. Introduce `LLMPort` and `ToolRegistry` / `ToolExecutor` ports in `agent/application/ports/`.
  3. Move `OpenAIAdapter` into `agent/infrastructure/llm/` and wrap `openai.AuthenticationError` into a single `ChatProviderAuthenticationError`.
  4. Replace `PRODUCT_TOOLS` + `execute_product_tool` with `CatalogToolAdapter` in `agent/infrastructure/tools/`, generating tool JSON Schema from `ProductCatalogFacade`'s `ProductSearchCriteria` (`model_json_schema()`) so schema drift is impossible.
  5. Implement `ChatTurnCoordinator` in `app/bootstrap/workflows/chat_turn_coordinator.py` and the thin `POST /chat` router in `app/bootstrap/api/chat_router.py`, coordinating `IdentityFacade` → `ChannelFacade` → `ConversationFacade` → `AgentFacade` → `ConversationFacade` without creating any dependency from `agent` back to `bootstrap`.
  6. Remove the Phase 2/3 compatibility shims (`app/services/product_service.py`, `app/services/conversation_service.py`), `app/models/{product,conversation}.py`, `app/schemes/`, legacy `app/agents/`, and legacy `app/api/` once all routes live inside modules or `app/bootstrap/api/` and `app/main.py` acts solely as the composition root.
- **Dependencies:** Phase 2 and Phase 3.
- **Definition of Done:** `AgentExecutor` runs with mocked `LLMPort` + `ToolRegistry` with zero DB or channel dependencies; multi-turn memory and Telegram bot E2E flows pass identically to baseline.

---

### Phase 5 — Build the **Knowledge** Bounded Context (RAG)
- **Goal:** Implement document construction, chunking, embeddings, hybrid retrieval (BM25 + Vector), and reranking.
- **Tasks:**
  1. Choose and provision vector store (**Qdrant** per `development-plane.md`, or **Chroma** per `requirements.txt`) and embedding model (**BGE-M3** or OpenAI embeddings).
  2. Create `app/modules/knowledge/` (`contracts/`, `domain/`, `application/`, `infrastructure/`, `api/`):
     - `KnowledgeDocument` + `DocumentChunk` entities with `ContentHash` change detection.
     - `ProductDocumentBuilder` consuming `ProductDTO` + `ProductEnrichmentDTO` via `ProductCatalogFacade` / `ProductEnriched` domain event.
     - `BM25Retriever`, `VectorRetriever` (`VectorStorePort`), `HybridRetriever` (Reciprocal Rank Fusion), and `Reranker` (`RerankerPort`).
  3. Add CLI/admin sync command (`scripts/sync_knowledge.py` or `POST /knowledge/sync`) and measure Recall@K, Precision@K, MRR, NDCG@K via `evaluation/`.
- **Dependencies:** Phase 2 (`Product Catalog` contracts/events).
- **Definition of Done:** Hybrid retrieval outperforms SQL-only baseline on semantic/use-case queries in `evaluation/evaluate.py` without returning stale price/stock data.

---

### Phase 6 — Connect **Knowledge** to **Agent** & Final Cleanup
- **Goal:** Expose semantic/hybrid product recommendation to the chatbot and verify architectural compliance.
- **Tasks:**
  1. Implement `KnowledgeToolAdapter` (e.g., `recommend_products`) in `agent/infrastructure/tools/` combining `KnowledgeFacade.search(...)` with live SQL hydration from `ProductCatalogFacade`.
  2. Wire domain event handlers in `app/bootstrap/event_handlers.py` (`ProductCatalogUpdated` / `ProductEnriched` → `Knowledge` re-index).
  3. Remove any remaining unused legacy directories (`app/services/`, `app/models/`, `app/schemes/`, `app/database/repositories/`, `app/core/constants/`) and update `readme.md`.
  4. Add automated architecture boundary tests (`import-linter` or AST checks) enforcing the rules in `05-dependency-rules.md`.
- **Dependencies:** Phase 4 and Phase 5.
- **Definition of Done:** Zero legacy `app/services/` or `app/database/repositories/` files remain; architecture boundary tests, unit/integration/E2E suites, and `evaluation/evaluate.py` all pass.

---

## 3. Testing Strategy & Regression Prevention

| Test Layer | Scope | Tooling / Isolation |
| --- | --- | --- |
| **Domain Unit Tests** (`tests/unit/<module>/domain/`) | Entity invariants, `ChannelMessage` state machine, `Conversation` sequence & ownership, `CurrencyConverter`, `ToolHistoryValidator`, RRF fusion. | Pure Python `pytest`, 0 DB / 0 network. |
| **Application Unit Tests** (`tests/unit/<module>/application/`) | Use cases (`AuthService`, `ProductQueryService`, `AgentExecutor`, `ChatTurnCoordinator`). | In-memory fake repositories & fake `LLMPort` / `VectorStorePort`. |
| **Infrastructure Integration Tests** (`tests/integration/<module>/`) | SQLAlchemy ORM mappings, `FOR UPDATE` sequence locking, JSONB enrichment serialization, vector store queries. | Real PostgreSQL (Docker / testcontainers) rolled back per test. |
| **API & Bot E2E Tests** (`tests/e2e/`) | HTTP contracts (`/auth/login`, `/chat`, `/chat/{id}/history`, `/products/*`, `/channel-messages/*`) and Telegram handler payload contract. | FastAPI `TestClient` / `httpx.AsyncClient` with fake LLM. |
| **RAG Evaluation** (`evaluation/evaluate.py`) | End-to-end retrieval & answer accuracy across SQL, semantic, and hybrid queries. | Dataset in `evaluation/datasets/product_questions.json`. |

**Regression Prevention Guardrails:**
- Preserve existing HTTP endpoint paths and JSON response shapes (`/chat`, `/chat/{id}/history`, `/products/*`, `/channel-messages/*`, `/auth/login`) across Phases 0–4 so `bots/telegram/` and `evaluation/evaluate.py` continue working uninterrupted.
- Fix `tests/conftest.py` in **Phase 0** before moving any module code.

---

## 4. Risks and Mitigation

| Risk | Impact | Mitigation |
| --- | --- | --- |
| **Sync vs. Async mixing during migration** | Deadlocks or `MissingGreenlet` / blocking event loop in FastAPI. | Decide sync vs. async once in **Phase 0**. Until a route's full call stack is async, keep its router `def` (FastAPI threadpool) and isolate SQLAlchemy async sessions to async routes. |
| **Breaking Telegram bot integration** | Channel users lose chat or delivery tracking. | Keep HTTP request/response DTOs backwards-compatible and run contract tests matching `bots/telegram/handlers.py` payloads. |
| **ID type mismatch (`UUID` vs `BIGINT` in `ChannelConversation`)** | Runtime type errors during Phase 3 SQLAlchemy mapping. | Align domain entity `ChannelConversation.id` to `int` (matching `002_create_chat_schema.sql` `BIGINT GENERATED BY DEFAULT AS IDENTITY`) unless a DB migration to UUID is explicitly approved. |
| **Stale price/stock in Knowledge vector store** | Chatbot recommends out-of-stock or mispriced laptops. | Never store price/stock as authoritative in vector payloads; `KnowledgeToolAdapter` / `ProductCatalogFacade` always hydrates current price & stock from PostgreSQL. |
| **Scope creep (building RAG before fixing foundation)** | Deepens technical debt inside `ConversationService` and `AgentExecutor`. | Complete Phases 0–4 (clean boundaries + ToolRegistry) before implementing `Knowledge` in Phase 5. |

---

## 5. Decisions Requiring Human Approval Before Execution

1. **Async vs. Sync SQLAlchemy:** Confirm whether to standardize on **async SQLAlchemy (`asyncpg` or `psycopg` async)** across all modules (requires making `AgentExecutor` / `ProductService` / `ConversationService` `async`) or synchronous SQLAlchemy with `psycopg`.
2. **Vector Database & Embedding Stack:** Confirm whether **Qdrant + BGE-M3** (per `development-plane.md`) or **ChromaDB** (currently in `requirements.txt`) should be used for Phase 5.
3. **Channel Authentication Model:** Approve introducing a dedicated service/channel client auth mechanism for `bots/telegram` so it stops authenticating as `dev-user-001`.
4. **SQLite Removal:** Confirm whether `app/database/repositories/sqlite/`, `app/database/migrations/sqlite/`, and SQLite CLI flags can be permanently removed in Phase 0.
5. **Channel Conversation Clear Behavior:** Confirm whether `DELETE /channel-messages/clear` should hard-delete the internal `Conversation` (current behavior) or soft-delete/detach it.
