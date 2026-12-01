# 05 — Dependency Rules

> **Objective:** Define enforceable import, layer, and cross-context dependency boundaries so the codebase never regresses into tight coupling, circular package dependencies, or framework leakage.

---

## 1. Layer Dependency Rules (The Dependency Rule)

Within every bounded context module (`app/modules/<context>/`), source-code dependencies must point strictly **inward**:

```mermaid
flowchart LR
    API["api/ (FastAPI Routers & HTTP Schemas)"] --> APP["application/ (Use Cases & Ports)"]
    INFRA["infrastructure/ (SQLAlchemy, OpenAI, Vector DB, Security)"] --> APP
    INFRA --> DOM["domain/ (Entities, VOs, Repo ABCs)"]
    APP --> DOM
    APP --> CONTRACTS["other_module/contracts/ (Public Facades & DTOs)"]
    INFRA --> SHARED_DB["shared/database/"]
    DOM --> SHARED_DOM["shared/domain/ (minimal enums/primitives)"]
```

### Concrete Import Matrix

| From Layer | Can Import | Must NEVER Import |
| --- | --- | --- |
| **`domain/`** | Python stdlib, `shared/domain/`, own `domain/` | `application/`, `infrastructure/`, `api/`, `fastapi`, `sqlalchemy`, `psycopg`, `openai`, `httpx`, `pydantic_settings`, `app/core/configs` |
| **`application/`** | Own `domain/`, `shared/application/`, `shared/domain/`, other modules' `contracts/` | Own `infrastructure/`, `api/`, `fastapi`, `sqlalchemy`, `psycopg`, `openai`, other modules' `domain/` or `application/` |
| **`infrastructure/`** | Own `domain/`, own `application/`, `shared/database/`, `shared/config/`, third-party SDKs, other modules' `contracts/` (for adapters) | `api/`, other modules' `infrastructure/` or internal `domain/` |
| **`api/`** | Own `application/`, own `contracts/`, `fastapi`, `pydantic` (Cross-context endpoints like `POST /chat` live in `app/bootstrap/api/`, not inside a domain module's `api/`). | `infrastructure/` ORM models or concrete repos, `shared/database` sessions directly, `bootstrap/`, other modules' `domain/` or `application/`. |
| **`contracts/`** | `shared/domain/`, pure Python / Pydantic DTOs | Own `infrastructure/`, `api/`, SQLAlchemy models |

---

## 2. Bounded Context Dependency Rules (Directed Acyclic Graph)

Cross-context dependencies must form a **Directed Acyclic Graph (DAG)**. Cycles between modules are strictly forbidden.

```mermaid
flowchart TB
    BOOTSTRAP["bootstrap/ (Composition Root & ChatTurnCoordinator)"]
    AGENT["agent"]
    CHANNEL["channel"]
    CONV["conversation"]
    KNOW["knowledge"]
    PROD["product_catalog"]
    ID["identity"]

    BOOTSTRAP --> ID & CHANNEL & CONV & AGENT & PROD & KNOW
    CHANNEL -->|contracts| CONV
    CHANNEL -.->|contracts optional| ID
    AGENT -->|tool adapters -> contracts| PROD
    AGENT -->|tool adapters -> contracts| KNOW
    KNOW -->|contracts / domain events| PROD
```

### Rules
1. **Identity** and **Product Catalog** are **leaf contexts**—neither may import any other bounded context.
2. **Conversation** has **zero** runtime imports to `Channel`, `Agent`, `Product Catalog`, or `Knowledge` (it accepts `user_id` as a scalar string/UUID).
3. **Channel** may depend on `Conversation` (`contracts/`) to create/delete mapped conversations and on `Identity` (`contracts/`) if resolving channel users inside Channel; preferably coordinated via `bootstrap/workflows/ChatTurnCoordinator`.
4. **Knowledge** may read from `Product Catalog` (`contracts/` or domain events), never vice versa.
5. **Agent** may call `Product Catalog` and `Knowledge` **only** via tool adapters (`infrastructure/tools/`) implementing `ToolExecutor` against `contracts/`. `Agent` must **never** depend on `Conversation`, `Channel`, or `Identity`.

---

## 3. Repository Abstraction & ORM Isolation Rules

1. **Interface Placement:** Repository ABCs/Protocols belong in `<module>/domain/repositories/` (or `<module>/application/ports/` for query-only read projections).
2. **Return Types:** Repository interfaces must accept and return **Domain Entities** (or Value Objects / Read DTOs)—never SQLAlchemy ORM `Model` instances, `RowMapping`, or untyped `dict[str, Any]` database rows.
   - *Current violation to eliminate:* `ConversationRepository` returns raw `dict[str, Any]`; `ChannelIdentityRepository` returns raw `dict[str, Any]`.
3. **ORM Isolation:**
   - SQLAlchemy models (`DeclarativeBase` subclasses) live strictly inside `<module>/infrastructure/persistence/models/`.
   - Cross-module SQL joins or `ForeignKey` object relationships between ORM classes from different modules are forbidden (DB-level foreign keys in migrations may remain for referential integrity, but ORM models must not import another module's ORM class).
4. **Transaction Ownership:**
   - Repositories only stage changes (`session.add`, `flush`) and never call `session.commit()` directly.
   - Application services / `UnitOfWork` own commit/rollback boundaries.
   - *Current gap to fix:* `app/shared/database/session.py` (`get_session`) yields an `AsyncSession` without committing, while `SqlAlchemyUserRepository` only calls `flush()`.

---

## 4. Dependency Inversion & External Integration Rules

All external SDKs and security mechanisms sit behind application-layer **Ports** and infrastructure **Adapters**:

| Concern | Current Coupling (Forbidden) | Target Port (Application) | Target Adapter (Infrastructure) |
| --- | --- | --- | --- |
| Password Hashing | `modules/identity/application/.../authentication_service.py` imports `app.utils.security.verify_password` | `PasswordHasherPort` | `PwdlibPasswordHasher` (`pwdlib`) |
| JWT Tokens | `authentication_service.py` imports `app.utils.security.create_access_token` | `TokenProviderPort` | `JwtTokenProvider` (`PyJWT` + `Settings`) |
| Chat LLM | `AgentExecutor` uses `AIClient` Protocol, but `dependencies.py` instantiates `OpenAIAdapter` with broken `get_secret_value` | `LLMPort` (`agent/application/ports/`) | `OpenAIAdapter` (`openai` SDK) |
| Enrichment LLM | `ProductEnrichmentService` imports `app.agents.ai.ai_client.AIClient` | `EnrichmentGeneratorPort` (`product_catalog/application/ports/`) | `OpenAIEnrichmentAdapter` (`openai` SDK) |
| Embeddings & Vector DB | Unused `chromadb` in `requirements.txt` | `EmbeddingPort`, `VectorStorePort`, `RerankerPort` (`knowledge/application/ports/`) | `BgeM3EmbeddingAdapter`, `QdrantVectorStore` / `ChromaVectorStore` |

---

## 5. Layer Responsibilities

### 5.1 API Layer (`api/`) Responsibilities
- Parse/validate HTTP requests (headers, query params, JSON bodies via Pydantic HTTP schemas).
- Enforce authentication dependency (`Depends(get_current_principal)`).
- Call **one** Application Service or Workflow Coordinator per endpoint.
- Map typed Domain/Application exceptions (`ConversationNotFoundError`, `ConversationAccessDeniedError`, `AuthenticationError`, `ChatProviderAuthenticationError`) into HTTP status codes (`404`, `403`, `401`, `503`).
- **Forbidden in API Layer:**
  - Checking `conversation_user_id != user_id` inside a router (`app/api/routers/chat.py` lines 237–248).
  - Accessing repository attributes directly (`conversation_service.conversations.get_conversation(...)`).
  - Hardcoding domain state like `message_type="assistant"` (`app/api/routers/channel_message.py` line 34).
  - Reading internal service configuration attributes (`service.target_currency` in `app/api/routers/products.py` line 76).

### 5.2 Application Layer (`application/`) Responsibilities
- Orchestrate a single use case (fetch aggregate(s) from repository, invoke domain methods/services, call outbound ports, save via repository, commit `UnitOfWork`, publish domain events).
- Enforce authorization/ownership policies (`ConversationService.get_history(conversation_id, actor_user_id)`).
- Translate domain objects to contract DTOs when crossing module boundaries.

### 5.3 Domain Layer (`domain/`) Restrictions
- Must be 100% testable in memory with zero mocks for databases, HTTP frameworks, or environment files.
- Never call `get_settings()` or `os.getenv()`. Configuration values (like `conversion_rate`, `history_limit`, `max_iterations`) are passed explicitly as parameters or value objects.

---

## 6. Circular Dependency Prevention

### Current Cycle to Break
Today there is a package-level cycle:
- `app.agents` → `app.services` (`ChatbotOrchestrator`, `ChatContextBuilder`, `ToolCallHandler` import `ConversationService`; `product_tools` imports `ProductService`).
- `app.services` → `app.agents` (`ProductEnrichmentService` imports `AIClient`).

### Prevention Rules
1. `Product Catalog` defines `EnrichmentGeneratorPort` locally and never imports `Agent`.
2. `Agent` never imports `Conversation` or `Channel`; `bootstrap/workflows/ChatTurnCoordinator` orchestrates `Conversation` ↔ `Agent` ↔ `Channel`.
3. Every cross-context import must target `<other_module>/contracts/` only.
4. Enforce boundaries automatically in CI/tests (e.g., via `import-linter` contracts or a lightweight AST import test in `tests/architecture/test_boundaries.py`).

---

## 7. Allowed vs. Forbidden Dependency Examples

### Example A — Product Search & Currency Conversion
- **Forbidden (Current):** `ProductService` imports `app.schemes.product.ProductSearchFilters` (API layer) and `app.database.repositories.postgres.product_repository.ProductRepository` (concrete `psycopg` infrastructure), and calls `get_settings()` inside `__init__`.
- **Allowed (Target):**
  - `products/api/router.py` converts HTTP query params → `ProductSearchCriteria` and calls `ProductQueryService.search(criteria)`.
  - `ProductQueryService` (`product_catalog/application/`) depends on `ProductRepository` (ABC in `domain/`) and `CurrencyConverter` (`domain/services/`, initialized with `ConversionRate` from `bootstrap/container.py`).
  - `SqlAlchemyProductRepository` (`infrastructure/`) maps `ProductModel` ↔ `Product` entity.

### Example B — Agent Executing Product & Knowledge Tools
- **Forbidden (Current):** `AgentExecutor` imports `PRODUCT_TOOLS` directly from `app.agents.tools.product_tools`, and `ToolCallHandler` calls `execute_product_tool(self.product_service, ...)` and `self.conversation_service.save_tool_result(...)`.
- **Allowed (Target):**
  - `AgentExecutor` depends only on `LLMPort` and `ToolRegistry` (`agent/application/ports/`).
  - `bootstrap/container.py` registers `CatalogToolAdapter` (wrapping `ProductCatalogFacade`) and `KnowledgeToolAdapter` (wrapping `KnowledgeFacade`) into `ToolRegistry`.
  - `AgentExecutor` returns `AgentTurnOutput(answer=..., generated_messages=[...])` to `ChatTurnCoordinator`, which persists the generated tool and assistant messages via `ConversationFacade`.

### Example C — Telegram Authentication & User Resolution
- **Forbidden (Current):** `bots/telegram` logs in as `dev-user-001` via `/auth/login`, and `ChannelIdentityService.resolve_user_id` checks `if user_id is not None: return user_id`, making `channel_identities` unreachable.
- **Allowed (Target):**
  - `bots/telegram` authenticates as a `ChannelClient` principal (service role, `end_user_id = None`).
  - `ChatTurnCoordinator` inspects `principal`: if `principal.is_channel_service`, it calls `IdentityFacade.resolve_channel_user(channel, channel_user_id)` instead of treating the service account as the end user.

---

## 8. Recommended Dependency Flow (End-to-End `/chat`)

```mermaid
sequenceDiagram
    participant Router as bootstrap/api (POST /chat)
    participant Coord as bootstrap/ChatTurnCoordinator
    participant ID as identity/contracts
    participant Chan as channel/contracts
    participant Conv as conversation/contracts
    participant Agent as agent/contracts
    participant Tool as agent/infra/CatalogToolAdapter
    participant Prod as product_catalog/contracts

    Router->>Coord: HandleChatCommand(principal, payload)
    alt Channel service principal
        Coord->>ID: resolve_channel_user(channel, channel_user_id)
        ID-->>Coord: user_id | None
        Coord->>Chan: resolve_channel_conversation(channel, chat_id, thread_id, user_id)
        Chan->>Conv: create_or_get_conversation(...)
        Conv-->>Chan: conversation_id
        Chan-->>Coord: channel_conversation_id, conversation_id
    else Direct web/API user principal
        Coord->>Conv: resolve_conversation(conversation_id, user_id)
        Conv-->>Coord: conversation_id
    end
    Coord->>Conv: append_user_message(conversation_id, text) + get_history(limit)
    Conv-->>Coord: user_message_id, history
    opt Inbound channel_message_id present
        Coord->>Chan: record_incoming_message(user_message_id, channel_conv_id, channel_msg_id)
    end
    Coord->>Agent: execute_turn(history, user_message)
    Agent->>Tool: execute("search_products", args)
    Tool->>Prod: search_products(criteria)
    Prod-->>Tool: list[ProductDTO]
    Agent-->>Coord: AgentTurnOutput(answer, intermediate_tool_messages)
    Coord->>Conv: append_turn_messages(conversation_id, intermediate_tool_messages + answer)
    Conv-->>Coord: assistant_message_id
    Coord-->>Router: ChatResponseDTO
```
