# Project Instructions — Product RAG Chatbot

## Project Overview

This project is a Python FastAPI application built using Domain-Driven Design (DDD), Modular Monolith, and Clean Architecture.

The target architecture is documented in:

- `docs/architecture/02-target-architecture.md`
- `docs/architecture/03-bounded-contexts.md`

These documents are the authoritative architectural references.

## Architectural References

Before implementing or modifying any module:

1. Read `02-target-architecture.md` to understand the overall architecture and dependency rules.
2. Read `03-bounded-contexts.md` to understand bounded context ownership, domain responsibilities, aggregate boundaries, and cross-context dependencies.
3. Inspect the existing implementation before proposing changes.
4. Follow the documented target architecture unless an explicit architectural decision supersedes it.

Do not invent new architectural patterns that conflict with these documents.

If the existing code contradicts the target architecture, identify the discrepancy before changing anything.

## General Architecture Rules

- Follow DDD and Clean Architecture.
- Maintain strict bounded context boundaries.
- Each module owns its domain, application, infrastructure, API, and contracts.
- Cross-context communication must use published contracts or domain events.
- Never import another module's internal domain entities, repositories, ORM models, or application services.
- Use dependency injection.
- Keep infrastructure and framework dependencies outside the domain layer.
- Avoid unnecessary abstractions and generic CRUD repositories.

## Implementation Rules

- Work incrementally, one bounded context or architectural concern at a time.
- Inspect existing code before modifying it.
- Do not refactor unrelated modules.
- Do not modify multiple bounded contexts unless explicitly required.
- Preserve existing functionality and API compatibility unless instructed otherwise.
- Write tests for new domain behavior and application use cases.
- Run relevant tests after implementation.
- Do not silently change architectural decisions.

## Task Execution Workflow

For every implementation task:

1. Identify the target bounded context.
2. Read its responsibilities in `03-bounded-contexts.md`.
3. Read the relevant dependency rules in `02-target-architecture.md`.
4. Inspect existing code and tests.
5. Present an implementation plan before making significant changes.
6. Implement only the approved scope.
7. Run relevant tests.
8. Summarize modified files, architectural decisions, and test results.

## Handling Architectural Conflicts

If a requested implementation conflicts with the architecture documentation:

- Do not automatically choose a different design.
- Explain the conflict.
- Describe the implications.
- Propose a solution.
- Wait for approval before changing the documented architecture.

## Communication

When discussing implementation:

- Explain architectural decisions and trade-offs.
- Distinguish existing implementation from proposed implementation.
- Do not assume that a proposed architecture is already implemented.
- Prefer simple, maintainable solutions over unnecessary abstractions.