# 02 — Target Architecture

> **Status:** Proposed Target Architecture (pending review and approval before implementation).  
> **Style:** Domain-Driven Design (DDD) **Modular Monolith** structured with **Clean Architecture** (Ports & Adapters) per module.

---

## 1. Architectural Style and Rationale

### Why a DDD Modular Monolith?
1. **Current Pain Points:** The existing codebase mixes HTTP routing, channel routing, conversation persistence, LLM orchestration, and SQL queries across shared layers (`app/services/`, `app/database/`, `app/agents/`), while also containing an unfinished `app/modules/` refactor.
2. **Right-Sized Complexity:** A microservices split would add network serialization, distributed transactions, and deployment overhead that are unnecessary for a single FastAPI backend + Telegram client. A **Modular Monolith** enforces strict logical and code boundaries between domains inside one deployable process while preserving ACID transactions where appropriate and keeping future service extraction feasible.
3. **Why Clean Architecture Inside Each Module?**
   - Isolates core business rules (conversation sequence invariants, channel delivery state transitions, product pricing/stock rules, identity linking) from FastAPI, SQLAlchemy/psycopg, OpenAI, and vector database SDKs.
   - Prevents the repeat of the current `psycopg` vs. SQLAlchemy dual-stack lock-in by placing repository abstractions and external ports inside the module's inner layers.

---

## 2. Clean Architecture Layers (Per Module)

Every bounded context module under `app/modules/<context>/` is organized into four concentric layers plus a public contract boundary:

```text
API / Presentation  ──►  Application (Use Cases & Ports)  ──►  Domain (Entities, VOs, Rules)
        │                          ▲                                     ▲
        │                          │ implements                          │ references
        └──────────► Infrastructure (ORM, Repos, LLM, Vector DB) ────────┘
```

| Layer | Responsibility | Allowed Imports | Forbidden Imports |
| --- | --- | --- | --- |
| **`domain/`** | Entities, Aggregate Roots, Value Objects, Domain Events, Domain Exceptions, Domain Services, Repository ABCs. | Python stdlib, `shared/domain` primitives, minimal validated VOs (selective Pydantic or dataclasses). | FastAPI, SQLAlchemy, `psycopg`, `openai`, `httpx`, `Settings`, other modules. |
| **`application/`** | Use-case services / command & query handlers, application DTOs, outbound **Ports** (`LLMPort`, `PasswordHasher`, `VectorStorePort`, `UnitOfWork`). | Own `domain/`, `shared/application`, `shared/domain`, other modules' `contracts/`. | FastAPI (`Request`, `HTTPException`), SQLAlchemy `Session`/`Model`, concrete `openai`/`psycopg` adapters. |
| **`infrastructure/`** | SQLAlchemy ORM models, concrete repository implementations, external API clients (OpenAI, Qdrant/Chroma), security implementations, cross-context tool/sync adapters, module DI wiring. | Own `domain/`, `application/`, `shared/database`, external SDKs, other modules' `contracts/` (for adapters). | `api/`, other modules' `domain/`, `infrastructure/`, or internal `application/` services. |
| **`api/`** | FastAPI `APIRouter`s, HTTP request/response Pydantic schemas, status code / exception mapping, auth dependencies. | Own `application/`, `contracts/`, FastAPI, Pydantic. | Repositories, SQLAlchemy models, raw DB sessions, business/ownership logic. |
| **`contracts/`** | Public module facade interface, exported DTOs, and published Domain Events—the **only** surface exposed to other bounded contexts. | Pure DTOs / primitives / `shared/domain`. | Internal entities, ORM models, repositories. |

---

## 3. Bounded Context Overview & Boundary Evaluation

Evaluating the six proposed bounded contexts against the actual source code confirms they form a **cohesive, non-overlapping partition**:

| Bounded Context | Core Responsibility | Evaluation Against Current Codebase |
| --- | --- | --- |
| **1. Identity** | Users, credentials, JWT/token authentication, `ChannelIdentity` linking (`(channel, channel_user_id)` → `user_id`). | Matches `app/modules/identity/` + legacy `ChannelIdentityService`. Must separate **channel client auth** from **end-user identity**. |
| **2. Conversation** | `Conversation` lifecycle, `ConversationMessage` ordered history, ownership enforcement, memory windowing. | Extracts pure conversation & message management out of the 470-line `ConversationRepository` and `ConversationService` god-facade. |
| **3. Channel** | `ChannelConversation` (`(channel, chat_id, thread_id)` → `conversation_id`), `ChannelMessage` delivery tracking, channel-specific normalization. | Extracts channel routing/delivery out of `ConversationService`, `ConversationLifecycleService`, and `channel_message.py`. Completes `app/modules/channel/`. |
| **4. Product Catalog** | Authoritative laptop catalog specs, structured filtering, inventory/stock queries, currency conversion, LLM product enrichment generation. | Consolidates `ProductService`, `ProductRepository`, and `ProductEnrichmentService` (decoupled from `app/agents` via a port). |
| **5. Knowledge** | Document construction from catalog/enrichment data, text chunking, embeddings, BM25 + vector storage, hybrid retrieval (RRF) & reranking. | Currently missing (`app/modules/knowledge/` is empty). Isolates RAG retrieval from SQL product CRUD so price/stock stay authoritative in SQL. |
| **6. Agent** | Prompt assembly, LLM loop (`LLMPort`), tool registry/execution, tool-history validation, RAG/catalog tool orchestration. | Strips channel/persistence concerns out of `ChatbotOrchestrator` & `ChatContextBuilder` and breaks hardcoded `PRODUCT_TOOLS` coupling. |

> **Key Boundary Refinement:** In the current code, `ChatbotOrchestrator` acts as the entry point for `/chat`, calling `ConversationService` which calls `Channel` and `Identity`. In the target architecture, **Agent must not know about Channels or Conversations**. The cross-context `/chat` HTTP endpoint and its application-level **Chat Turn Coordinator** live in `app/bootstrap/` (`bootstrap/api/chat_router.py` + `bootstrap/workflows/chat_turn_coordinator.py`), coordinating **Identity → Channel → Conversation → Agent → Conversation → Channel** via `contracts/` so `Agent` remains purely focused on AI reasoning and tool execution without any circular dependency back to `bootstrap/`.

---

## 4. Module Responsibilities & Interaction Diagram

```mermaid
flowchart TB
    subgraph Clients["External Clients"]
        WEB[Web / API Client]
        TG[bots/telegram<br/>Channel Adapter]
    end

    subgraph API["FastAPI Composition Root & Gateway (app/main.py + bootstrap/)"]
        HEALTH_API[bootstrap/api/health]
        CHAT_API[bootstrap/api/chat +<br/>ChatTurnCoordinator]
        AUTH_API[identity/api]
        PROD_API[product_catalog/api]
        CHAN_API[channel/api]
        CONV_API[conversation/api]
        KNOW_API[knowledge/api]
    end

    subgraph Modules["Modular Monolith Bounded Contexts"]
        ID[Identity]
        CHAN[Channel]
        CONV[Conversation]
        AGENT[Agent]
        PROD[Product Catalog]
        KNOW[Knowledge]
    end

    subgraph Infra["Backing Infrastructure"]
        PG[(PostgreSQL)]
        LLM[(OpenAI / LLM API)]
        VDB[(Vector DB<br/>Qdrant / Chroma)]
    end

    WEB --> AUTH_API & PROD_API & CONV_API & CHAT_API
    TG --> AUTH_API & CHAT_API & CHAN_API

    AUTH_API --> ID
    PROD_API --> PROD
    CONV_API --> CONV
    CHAN_API --> CHAN
    KNOW_API --> KNOW

    CHAT_API -->|contracts| ID & CHAN & CONV & AGENT
    AGENT -->|tool adapters / contracts| PROD & KNOW
    KNOW -.->|event / contract sync| PROD

    ID & CHAN & CONV & PROD & KNOW --> PG
    AGENT & PROD --> LLM
    KNOW --> VDB
```

---

## 5. Communication Patterns

### 5.1 Internal Module Communication (Within a Bounded Context)
- **API router → Application use case:** Direct dependency injection via FastAPI `Depends` wired to the module's composition provider.
- **Application use case → Domain entities & Repository ABCs:** Application loads an Aggregate Root from the repository, invokes domain behavior on the entity/domain service, and persists via the repository within a `UnitOfWork` transaction.
- **Infrastructure → Domain/Application:** Implements repository ABCs and outbound ports; translates between SQLAlchemy ORM models (or external SDK responses) and domain entities via dedicated mappers.

### 5.2 Cross-Context Communication (Between Bounded Contexts)
1. **Synchronous Contracts (Request/Response):**
   - When Module A needs data or actions from Module B during a request, A depends **only** on B's `contracts/` package (a Python `Protocol` / Facade + immutable contract DTOs).
   - Example: `Agent`'s `CatalogToolAdapter` calls `ProductCatalogFacade.search_products(criteria)` and receives `ProductDTO`s—never touching `ProductRepository` or `ProductModel`.
2. **In-Process Domain Events (Decoupled Side Effects):**
   - For asynchronous or decoupled reactions inside the monolith (e.g., `ProductUpserted` or `ProductEnriched` emitted by **Product Catalog**), an in-process `EventBus` dispatches the event to **Knowledge** handlers to rebuild/re-index product documents without creating a direct dependency from `Product Catalog` to `Knowledge`.
3. **ID References Only Across Aggregates:**
   - Cross-context relationships store scalar identifiers (`user_id: UUID/str`, `conversation_id: UUID/str`, `product_code: str`), never ORM relationships or foreign entity objects.

---

## 6. Infrastructure Integration Strategy

1. **Unified Database Stack:**
   - Standardize on **one** SQLAlchemy 2.x approach across all modules (recommended: async SQLAlchemy with `psycopg` async or `asyncpg`, paired with Alembic or unified SQL migrations).
   - Every module owns its own ORM models under `<module>/infrastructure/persistence/models/` inheriting from `shared.database.Base`, enforcing schema ownership per bounded context while sharing one PostgreSQL database and transaction boundary (`UnitOfWork`).
2. **LLM Provider Abstraction:**
   - Define `LLMPort` (or `ChatCompletionPort` inside `agent` and `StructuredGenerationPort` inside `product_catalog` or a thin shared AI adapter) so OpenAI SDK types (`openai.OpenAI`, `openai.AuthenticationError`) never leak out of `infrastructure/`.
3. **Vector & Lexical Retrieval Strategy (`Knowledge`):**
   - `Knowledge` hides embedding generation, BM25 indexing, vector storage (Qdrant or Chroma), and reranking behind `VectorStorePort`, `EmbeddingPort`, and `RerankerPort`.
   - Authoritative mutable fields (**price, stock, availability**) remain exclusively in `Product Catalog` SQL and are hydrated/verified at query time, never trusted as stale vector payload data.
4. **External Channels (`bots/telegram/`):**
   - `bots/telegram/` remains an independent process/adapter communicating via HTTP (or in the future, webhook routes in `channel/api/`), authenticating as a Channel Client rather than impersonating an end user.

---

## 7. Proposed Target Folder Structure

```text
product-rag-chatbot/
├── app/
│   ├── main.py                              # FastAPI app creation, lifespan, middleware, router mounting
│   ├── bootstrap/                           # Composition root: DI assembly, cross-context gateway & event wiring
│   │   ├── container.py                     # Wires facades, ports, repositories, and tool registry
│   │   ├── event_handlers.py                # Registers cross-context event listeners (e.g. Catalog -> Knowledge)
│   │   ├── api/
│   │   │   ├── health_router.py             # GET /health
│   │   │   └── chat_router.py               # POST /chat (delegates to ChatTurnCoordinator)
│   │   └── workflows/
│   │       └── chat_turn_coordinator.py     # Cross-context chat orchestration (Identity+Channel+Conv+Agent)
│   ├── shared/                              # Minimal Shared Kernel & technical cross-cutting infrastructure
│   │   ├── config/
│   │   │   └── settings.py                  # Single unified Pydantic Settings
│   │   ├── database/
│   │   │   ├── base.py                      # SQLAlchemy DeclarativeBase
│   │   │   ├── engine.py                    # Single async/sync SQLAlchemy engine
│   │   │   └── unit_of_work.py              # Transaction/session lifecycle abstraction & SQLAlchemy implementation
│   │   ├── domain/
│   │   │   ├── entities.py                  # Optional lightweight base entity / aggregate root mixins
│   │   │   ├── events.py                    # DomainEvent base & EventBus protocol
│   │   │   └── enums/
│   │   │       └── channel_type.py          # ChannelType (telegram, whatsapp, web)
│   │   └── observability/                   # Logging config, contextvars, request-ID middleware
│   └── modules/
│       ├── identity/
│       │   ├── contracts/                   # IdentityFacade, AuthenticatedUserDTO, ChannelUserResolutionDTO
│       │   ├── domain/                      # User, ChannelIdentity, Email/PasswordHash VOs, repo ABCs
│       │   ├── application/                 # AuthService, UserService, ChannelIdentityService, security ports
│       │   ├── infrastructure/              # UserModel, ChannelIdentityModel, SQLAlchemy repos, pwdlib/JWT adapters
│       │   └── api/                         # /auth/* & /users/* routers, HTTP schemas
│       ├── conversation/
│       │   ├── contracts/                   # ConversationFacade, ConversationDTO, ConversationMessageDTO
│       │   ├── domain/                      # Conversation (aggregate root), ConversationMessage, MessageRole, repo ABC
│       │   ├── application/                 # ConversationService (start, append_messages, get_history, delete)
│       │   ├── infrastructure/              # ConversationModel, ConversationMessageModel, SQLAlchemy repo + mapper
│       │   └── api/                         # /conversations/* (or /chat/{id}/history) router, HTTP schemas
│       ├── channel/
│       │   ├── contracts/                   # ChannelFacade, ChannelConversationDTO, DeliveryRecordDTO
│       │   ├── domain/                      # ChannelConversation, ChannelMessage, DeliveryStatus, MessageDirection, repo ABCs
│       │   ├── application/                 # ChannelRoutingService, ChannelDeliveryService
│       │   ├── infrastructure/              # ChannelConversationModel, ChannelMessageModel, SQLAlchemy repos
│       │   └── api/                         # /channel-messages/* routers, HTTP schemas
│       ├── product_catalog/
│       │   ├── contracts/                   # ProductCatalogFacade, ProductDTO, ProductSearchCriteria
│       │   ├── domain/                      # Product, ProductEnrichment, Money/Stock VOs, CurrencyConverter, repo ABCs
│       │   ├── application/                 # ProductQueryService, ProductEnrichmentService, EnrichmentGeneratorPort
│       │   ├── infrastructure/              # ProductModel, ProductEnrichmentModel, SQLAlchemy repos, OpenAI enrichment adapter
│       │   └── api/                         # /products/* router, HTTP schemas
│       ├── knowledge/
│       │   ├── contracts/                   # KnowledgeFacade, KnowledgeSearchQuery, KnowledgeHitDTO
│       │   ├── domain/                      # KnowledgeDocument (root), DocumentChunk, repo/vector ABCs
│       │   ├── application/                 # DocumentIngestionService, HybridRetrievalService, Embedding/Reranker ports
│       │   ├── infrastructure/              # DocumentModel, ChunkModel, BM25 index, Qdrant/Chroma & BGE-M3 adapters
│       │   └── api/                         # /knowledge/* admin/sync endpoints
│       └── agent/
│           ├── contracts/                   # AgentFacade, AgentTurnInput, AgentTurnOutput
│           ├── domain/                      # AgentTurn, ToolCall, ToolDefinition, ToolHistoryValidator
│           ├── application/                 # AgentExecutor, PromptBuilder, MessageMapper, LLMPort, ToolRegistry
│           └── infrastructure/              # OpenAIAdapter, CatalogToolAdapter, KnowledgeToolAdapter
├── bots/telegram/                           # Telegram polling client calling backend HTTP API
├── scripts/                                 # Thin CLI entry points (migrate, seed, enrich, reindex)
├── evaluation/                              # Retrieval & chat evaluation harness
└── tests/
    ├── unit/                                # Fast domain & application tests per module (no DB/network)
    ├── integration/                         # Repository & adapter tests against real Postgres / vector store
    └── e2e/                                 # FastAPI endpoint & multi-turn workflow tests
```

---

## 8. Unresolved Questions

1. **API Backward Compatibility:** Should `/chat/{conversation_id}/history` and `/channel-messages/{delivery,clear}` keep their exact existing URL paths during migration, or introduce versioned routes (`/api/v1/...`)?
2. **Product Enrichment Ownership Split:** Should `ProductEnrichment` stay inside **Product Catalog** (publishing enriched attributes via event) or move partially into **Knowledge** as a `ProductDocumentBuilder`? (Recommended: structured catalog enrichment stays in `Product Catalog`, while chunkable/indexable retrieval documents live in `Knowledge`.)
3. **Agent Tool Persistence Granularity:** Should `Conversation` continue storing intermediate `tool_calls` and `tool` result rows in `conversation_messages` (for exact OpenAI replay across turns), or store clean user/assistant turns separately from agent execution traces? (Current tests in `tests/test_chat_memory.py` assert `assistant` tool-call and `tool` messages appear in `/history`.)
