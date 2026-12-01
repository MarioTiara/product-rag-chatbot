# Project Architecture Instructions

This project follows a DDD-based Modular Monolith architecture with Clean Architecture principles.

## Mandatory Architecture References

Before implementing or modifying application code, consult:

- docs/architecture/01-current-architecture.md
- docs/architecture/02-target-architecture.md
- docs/architecture/03-bounded-contexts.md
- docs/architecture/04-domain-model.md
- docs/architecture/05-dependency-rules.md
- docs/architecture/06-migration-plan.md

## Development Rules

1. Follow the approved target architecture.
2. Respect bounded context boundaries.
3. Keep domain entities independent of infrastructure.
4. Do not introduce direct cross-context database access.
5. Do not place business logic in API routers.
6. Use repository abstractions appropriately.
7. Preserve existing business behavior.
8. Add tests for new and modified behavior.
9. Avoid unnecessary abstractions.
10. Do not change architectural decisions without explaining the impact and obtaining approval.

## Before Every Significant Implementation

1. Identify the affected bounded context.
2. Identify the affected architectural layers.
3. Review relevant architecture documentation.
4. Explain the implementation approach.
5. Identify potential architectural violations.

If the requested implementation conflicts with the documented architecture, explain the conflict before proceeding.

Architecture documentation is the primary reference for implementation decisions.