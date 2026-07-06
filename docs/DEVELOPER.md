# Developer Guide

## Project Structure
```
NutriCon AI/
├── backend/          # FastAPI entry point, config, .env
├── database/         # Connection, migrations, schema
├── models/           # Data models (dataclasses)
├── schemas/          # Pydantic request/response schemas
├── repositories/     # Database CRUD operations
├── memory/           # Memory engine (short-term, long-term, profile)
├── services/         # Business logic (LLM, planning, optimization, validation, recommendation)
├── agents/           # AI orchestrator, intent, routing, response generation
├── prompts/          # System prompt and templates
├── api/              # FastAPI routes, middleware, dependencies
├── utils/            # Helpers, logger, security
├── tests/            # pytest test suite
├── frontend/         # React/TypeScript/TailwindCSS app
├── docker/           # Docker configuration
└── docs/             # Documentation
```

## Code Style
- Python: PEP 8, type hints everywhere, `from __future__ import annotations`
- TypeScript: Strict mode, no `any` types
- Components: Functional React with hooks

## Adding a New Feature

1. **Model**: Add dataclass to `models/`
2. **Schema**: Add Pydantic models to `schemas/`
3. **Repository**: Add CRUD to `repositories/`
4. **Service**: Add business logic to `services/`
5. **Route**: Add API endpoint to `api/routes.py`
6. **Frontend**: Add page/component in `frontend/src/`
7. **Test**: Add tests to `tests/`

## Key Design Decisions
- **Token Optimization**: LLMs are used only for reasoning and natural language. All calculations, scoring, planning, and validation are deterministic Python.
- **Memory-First**: Context is retrieved from memory before every AI response.
- **Validation-Before-Delivery**: Every recommendation passes through the validation engine.
- **Provider Abstraction**: LLM provider can be swapped with a single env var change.
