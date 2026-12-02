from __future__ import annotations

import ast
from pathlib import Path

CHANNEL_ROOT = (
    Path(__file__).resolve().parents[3] / "app" / "modules" / "channel"
)

FORBIDDEN_DOMAIN_MODULES = {
    "fastapi",
    "sqlalchemy",
    "psycopg",
    "openai",
    "httpx",
    "pydantic_settings",
}

FORBIDDEN_APPLICATION_MODULES = {
    "fastapi",
    "sqlalchemy",
    "psycopg",
    "openai",
}


def _imported_roots(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    roots: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                roots.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                roots.add(node.module.split(".")[0])

    return roots


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                modules.add(node.module)

    return modules


def test_domain_layer_has_no_framework_imports() -> None:
    for path in (CHANNEL_ROOT / "domain").rglob("*.py"):
        forbidden = _imported_roots(path) & FORBIDDEN_DOMAIN_MODULES
        assert not forbidden, f"{path} imports {sorted(forbidden)}"


def test_application_layer_has_no_framework_imports() -> None:
    for path in (CHANNEL_ROOT / "application").rglob("*.py"):
        forbidden = _imported_roots(path) & FORBIDDEN_APPLICATION_MODULES
        assert not forbidden, f"{path} imports {sorted(forbidden)}"


def test_application_and_domain_do_not_import_other_context_internals() -> None:
    forbidden_prefixes = (
        "app.modules.identity.domain",
        "app.modules.identity.application",
        "app.modules.identity.infrastructure",
        "app.modules.conversation.domain",
        "app.modules.conversation.application",
        "app.modules.conversation.infrastructure",
    )

    for layer in ("domain", "application"):
        for path in (CHANNEL_ROOT / layer).rglob("*.py"):
            for module in _imported_modules(path):
                assert not module.startswith(forbidden_prefixes), (
                    f"{path} imports {module}"
                )
