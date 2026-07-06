# NutriCon AI — System Architecture

This document describes the high-level architecture of NutriCon AI, including component relationships, data flow, and design decisions.

---

## Architecture Overview

NutriCon AI follows a **layered architecture** with clear separation of concerns:

```mermaid
graph TB
    subgraph Client["🖥️ Client Layer"]
        UI["React SPA<br/>(Vite + TypeScript)"]
    end

    subgraph Proxy["🔀 Reverse Proxy"]
        NGINX["nginx"]
    end

    subgraph API["⚡ API Layer"]
        FastAPI["FastAPI Application<br/>(Async Python)"]
        Middleware["Middleware Stack<br/>CORS · Logging · Error Handling"]
    end

    subgraph Agents["🤖 Agent Layer"]
        Orchestrator["Orchestrator Agent"]
    end

    subgraph Engines["⚙️ Engine Layer"]
        Memory["Memory Engine"]
        Planning["Planning Engine"]
        Recommendation["Recommendation Engine"]
        Optimization["Optimization Engine"]
        Validation["Validation Engine"]
    end

    subgraph LLM["🧠 LLM Layer"]
        Cerebras["Cerebras API<br/>(Llama 4 Scout)"]
        OpenAI["OpenAI API<br/>(GPT-4o-mini)"]
        Local["Local Ollama<br/>(Llama 3)"]
    end

    subgraph Data["💾 Data Layer"]
        Repos["Repository Layer"]
        DB["SQLite Database"]
    end

    UI -->|HTTP/JSON| NGINX
    NGINX -->|/api/*| FastAPI
    NGINX -->|static| UI
    FastAPI --> Middleware
    Middleware --> Orchestrator
    Orchestrator --> Memory
    Orchestrator --> Planning
    Orchestrator --> Recommendation
    Planning --> Optimization
    Planning --> Validation
    Memory --> Repos
    Planning --> Repos
    Recommendation --> Repos
    Orchestrator -->|LLM calls| Cerebras
    Orchestrator -.->|fallback| OpenAI
    Orchestrator -.->|fallback| Local
    Repos --> DB
```

---

## Layer Descriptions

### 1. Client Layer

**Technology:** React 18 + TypeScript + Vite + Tailwind CSS

The frontend is a single-page application (SPA) that provides:
- A conversational chat interface for interacting with the AI concierge
- Dashboard views for goals, meal plans, and analytics
- Responsive design that works on mobile and desktop

The SPA communicates with the backend exclusively through the REST API. All state management is handled client-side with React hooks. The build output is a set of static files served by nginx.

### 2. Reverse Proxy (nginx)

**Technology:** nginx 1.25

nginx serves two purposes:
1. **Static file server** — serves the Vite-built frontend assets with aggressive caching
2. **API reverse proxy** — routes `/api/*` requests to the FastAPI backend

This separation allows independent scaling of frontend and backend containers and provides a single entry point with consistent security headers.

### 3. API Layer

**Technology:** FastAPI (Python 3.11)

The API layer handles:
- **Route definition** — RESTful endpoints for all platform operations
- **Request validation** — Pydantic schemas validate all inbound payloads
- **Response serialization** — Consistent JSON response format
- **Middleware** — CORS, request logging, error handling, rate limiting
- **Dependency injection** — Database sessions and services injected per-request

Key design decisions:
- All endpoints are async (`async def`) for non-blocking I/O
- Pydantic models enforce strict typing at API boundaries
- Centralized error handling returns consistent error shapes

### 4. Agent Layer

**Technology:** Custom Python orchestration

The **Orchestrator** is the central coordinator that:
1. Receives processed requests from the API layer
2. Determines intent (chat, plan, goal, recommendation)
3. Retrieves relevant context from the Memory Engine
4. Dispatches to the appropriate engine(s)
5. Manages LLM calls with provider fallback logic
6. Assembles final responses

```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI
    participant Orch as Orchestrator
    participant Mem as Memory Engine
    participant LLM as LLM Provider
    participant Plan as Planning Engine

    User->>API: POST /api/chat
    API->>Orch: process(request)
    Orch->>Mem: retrieve_context(user_id)
    Mem-->>Orch: relevant memories
    Orch->>LLM: generate_response(context + query)
    LLM-->>Orch: AI response
    Orch->>Mem: store_interaction(query, response)

    Note over Orch: If plan-related intent detected:
    Orch->>Plan: generate_plan(user_context)
    Plan-->>Orch: meal plan
    Orch-->>API: ChatResponse
    API-->>User: JSON response
```

### 5. Engine Layer

The engine layer contains the core business logic, organized into single-responsibility engines:

#### Memory Engine (`memory/memory_engine.py`)
- **Store memories** — saves user preferences, dietary info, conversation summaries
- **Retrieve context** — semantic and recency-based retrieval of relevant memories
- **Summarize** — compresses old conversation history into concise summaries
- **Forget** — handles explicit user requests to delete stored information

#### Planning Engine (`services/planning_engine.py`)
- **Daily plans** — generates single-day meal plans targeting nutritional goals
- **Weekly plans** — creates 7-day plans with variety optimization
- **Plan adjustment** — modifies existing plans based on feedback
- **Nutritional balancing** — ensures macro/micro nutrient targets are met

#### Recommendation Engine (`services/recommendation_engine.py`)
- **Food scoring** — scores foods against user profile and goals
- **Alternative suggestions** — finds substitutes for restricted ingredients
- **Contextual recommendations** — considers time of day, season, recent meals

#### Optimization Engine (`services/optimization_engine.py`)
- **Multi-criteria scoring** — balances nutrition, cost, prep time, variety
- **Constraint satisfaction** — ensures plans meet hard constraints (allergies, calories)
- **Pareto optimization** — finds non-dominated solutions across objectives

#### Validation Engine (`services/validation_engine.py`)
- **Rule checking** — validates plans against dietary rules and restrictions
- **Conflict detection** — identifies contradictory goals or preferences
- **Allergen verification** — cross-checks ingredients against known allergens
- **Completeness checks** — ensures plans cover all required meals/nutrients

### 6. Data Layer

**Technology:** SQLite + aiosqlite + Repository Pattern

The data layer uses the **Repository Pattern** to abstract database operations:

```
┌──────────────┐     ┌──────────────────────┐     ┌─────────┐
│   Engines    │ ──▶ │  Repository Layer     │ ──▶ │ SQLite  │
│              │     │                      │     │   DB    │
│ - Memory     │     │ - UserRepository     │     │         │
│ - Planning   │     │ - PlanRepository     │     │ Tables: │
│ - Recommend  │     │ - MemoryRepository   │     │ users   │
│              │     │ - RecommendRepository │     │ plans   │
│              │     │ - AnalyticsRepository │     │ ...     │
└──────────────┘     └──────────────────────┘     └─────────┘
```

Design decisions:
- **SQLite** chosen for simplicity and zero-dependency deployment
- **Repository pattern** enables easy migration to PostgreSQL if needed
- **Async I/O** via aiosqlite for non-blocking database access
- **Migration system** for schema versioning and evolution

### 7. LLM Layer

**Technology:** Cerebras API (primary), OpenAI API (fallback), Ollama (local)

The LLM layer provides AI capabilities with graceful degradation:

1. **Primary: Cerebras** — Llama 4 Scout 17B via Cerebras inference API (fastest)
2. **Fallback: OpenAI** — GPT-4o-mini for reliability
3. **Local: Ollama** — Self-hosted Llama 3 for offline/privacy scenarios

All providers use the OpenAI-compatible API format, making provider switching transparent.

---

## Data Flow

### Chat Request Flow

```mermaid
flowchart LR
    A["User sends message"] --> B["API validates request"]
    B --> C["Orchestrator receives"]
    C --> D["Retrieve user memories"]
    D --> E["Build LLM prompt with context"]
    E --> F["LLM generates response"]
    F --> G["Store new memory"]
    G --> H["Return response to user"]
```

### Plan Generation Flow

```mermaid
flowchart TD
    A["Plan request"] --> B["Load user profile & goals"]
    B --> C["Retrieve dietary preferences"]
    C --> D["Generate candidate plans"]
    D --> E["Optimization Engine scores plans"]
    E --> F["Validation Engine checks conflicts"]
    F --> G{"Valid?"}
    G -->|Yes| H["Save & return plan"]
    G -->|No| I["Adjust & regenerate"]
    I --> D
```

### Memory Lifecycle

```mermaid
flowchart TD
    A["New interaction"] --> B["Extract key information"]
    B --> C["Store as memory record"]
    C --> D{"Memory count > threshold?"}
    D -->|Yes| E["Summarize older memories"]
    E --> F["Archive summaries"]
    D -->|No| G["Keep all memories"]
    F --> H["Available for future retrieval"]
    G --> H
```

---

## Cross-Cutting Concerns

### Error Handling
- All exceptions are caught at the middleware level
- Consistent error response format: `{ "error": "message", "code": "ERROR_CODE" }`
- Engine-level errors are logged and wrapped in user-friendly messages

### Logging
- Structured JSON logging via Python `logging` module
- Request/response logging at API boundary
- Engine operation logging for debugging

### Security
- CORS configured per environment
- Input validation on all endpoints via Pydantic
- SQL injection prevention via parameterized queries
- Non-root Docker containers
- Security headers via nginx

### Performance
- Async throughout the stack (FastAPI + aiosqlite)
- In-memory caching for frequently accessed data
- Connection pooling for database access
- Efficient memory retrieval with indexed queries

---

## Design Decisions & Tradeoffs

| Decision | Rationale | Tradeoff |
|----------|-----------|----------|
| SQLite over PostgreSQL | Zero-config, single-file, great for single-server | No concurrent write scaling |
| Repository pattern | Clean separation, testable, swappable backends | Slight overhead vs. direct SQL |
| Cerebras as primary LLM | Fastest inference, cost-effective | Less ecosystem tooling than OpenAI |
| Multi-stage Docker builds | Small production images, security | Longer build times |
| SPA over SSR | Simpler deployment, faster interactions | Slower initial load, SEO challenges |
| In-memory caching | Simple, fast, no Redis dependency | Lost on restart, not shared across workers |
