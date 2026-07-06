# NutriCon AI — Project Documentation

## Overview

**NutriCon AI** is an intelligent nutrition concierge platform that combines conversational AI with evidence-based nutritional science to deliver personalized dietary guidance. The system learns from each interaction, builds a persistent memory of user preferences and health contexts, and generates adaptive meal plans and recommendations tailored to individual goals.

Unlike static calorie-counting apps, NutriCon AI acts as a proactive dietary advisor — it remembers what you told it last week, understands why you dislike certain foods, and optimizes plans around your schedule, budget, and taste preferences.

---

## Features

### 🧠 Conversational AI Agent
- Natural language chat interface powered by Cerebras/OpenAI LLMs
- Multi-turn conversations with full context awareness
- Understands complex dietary questions, ingredient substitutions, and nutritional tradeoffs

### 🗂️ Persistent Memory Engine
- Stores and retrieves user preferences, dietary restrictions, and conversation history
- Automatic summarization of long-term context
- Semantic search over past interactions for relevant recall

### 📋 Adaptive Meal Planning
- Daily and weekly meal plan generation optimized for nutritional goals
- Multi-criteria optimization: macros, calories, cost, prep time, variety
- Conflict detection (allergen checks, religious/cultural dietary rules)

### 🎯 Goal Tracking & Analytics
- Track nutritional goals (weight loss, muscle gain, heart health, etc.)
- Progress analytics with trend visualization
- Goal-adaptive recommendations that evolve with progress

### 💡 Smart Recommendations
- Ingredient alternatives for allergies, budget, or availability
- Recipe suggestions scored by nutritional fit and personal preference
- Seasonal and regional food awareness

### ✅ Validation Engine
- Rule-based conflict detection across dietary restrictions
- Allergen cross-contamination warnings
- Nutritional completeness verification for generated plans

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python 3.11 + FastAPI | REST API, async request handling |
| **LLM** | Cerebras (Llama 4 Scout) | Primary AI model for conversation |
| **LLM Fallback** | OpenAI GPT-4o-mini | Secondary model, local Ollama support |
| **Database** | SQLite (aiosqlite) | Lightweight persistent storage |
| **ORM/Query** | Raw SQL + repositories | Type-safe data access layer |
| **Frontend** | React + TypeScript + Vite | SPA user interface |
| **Styling** | Tailwind CSS | Utility-first responsive design |
| **Deployment** | Docker + Docker Compose | Containerized deployment |
| **Web Server** | nginx | Static file serving, API proxy |
| **Testing** | pytest + pytest-asyncio | Comprehensive test suite |

---

## Project Structure

```
NutriCon AI/
├── backend/                 # FastAPI application entry point
│   ├── main.py              # App factory, middleware, route mounting
│   └── config.py            # Settings from environment variables
├── agents/                  # AI agent orchestration
│   └── orchestrator.py      # Routes requests to appropriate engines
├── memory/                  # Memory management
│   └── memory_engine.py     # Store, retrieve, summarize memories
├── services/                # Business logic engines
│   ├── planning_engine.py   # Meal plan generation & optimization
│   ├── recommendation_engine.py  # Smart food recommendations
│   ├── optimization_engine.py    # Multi-criteria scoring
│   └── validation_engine.py      # Rule checking & conflict detection
├── models/                  # Data models (dataclasses / Pydantic)
│   ├── user.py              # User, Profile
│   ├── memory.py            # Memory
│   ├── plan.py              # Plan, PlanItem
│   └── recommendation.py    # Recommendation
├── schemas/                 # API request/response schemas
│   ├── requests.py          # Inbound payload validation
│   └── responses.py         # Outbound response shapes
├── repositories/            # Database access layer
│   ├── user_repository.py
│   ├── plan_repository.py
│   ├── memory_repository.py
│   ├── recommendation_repository.py
│   └── analytics_repository.py
├── database/                # Database setup
│   ├── connection.py        # Connection factory
│   └── migrations.py        # Schema migrations
├── frontend/                # React SPA
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
├── docker/                  # Docker configuration
│   ├── docker-compose.yml
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── nginx.conf
├── docs/                    # Documentation
│   ├── README.md            # This file
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API.md
│   ├── DEPLOYMENT.md
│   └── DEVELOPER.md
├── tests/                   # Test suite
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_memory.py
│   ├── test_planning.py
│   ├── test_recommendation.py
│   ├── test_optimization.py
│   ├── test_validation.py
│   └── test_repositories.py
├── .env.example             # Environment template
├── .gitignore
├── requirements.txt
└── README.md                # Quick start
```

---

## Quickstart

### Prerequisites

- **Python 3.11+** (backend)
- **Node.js 20+** (frontend)
- **Docker & Docker Compose** (optional, for containerized deployment)
- A **Cerebras API key** (or OpenAI key, or local Ollama instance)

### 1. Clone and configure

```bash
git clone https://github.com/your-org/nutricon-ai.git
cd nutricon-ai
cp .env.example .env
# Edit .env with your API keys and preferences
```

### 2. Start the backend

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API is now available at `http://localhost:8000`. Check health at `http://localhost:8000/api/health`.

### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

The UI is now available at `http://localhost:5173`.

### 4. Or use Docker (recommended)

```bash
cd docker
docker compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

---

## Configuration

All configuration is done through environment variables. See [`.env.example`](../.env.example) for the full list.

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_ENV` | `development` | Runtime environment |
| `APP_PORT` | `8000` | Backend server port |
| `DATABASE_URL` | `sqlite:///./nutricon.db` | Database connection string |
| `LLM_PROVIDER` | `cerebras` | AI model provider |
| `CEREBRAS_API_KEY` | — | Cerebras API key (required) |
| `CEREBRAS_MODEL` | `llama-4-scout-17b-16e-instruct` | Model name |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

See [DEPLOYMENT.md](./DEPLOYMENT.md) for production configuration guidance.

---

## Documentation Index

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System architecture, component diagram, data flow |
| [DATABASE.md](./DATABASE.md) | Full schema documentation, relationships, indexes |
| [API.md](./API.md) | Complete API reference with examples |
| [DEPLOYMENT.md](./DEPLOYMENT.md) | Docker deployment, scaling, production config |
| [DEVELOPER.md](./DEVELOPER.md) | Contributing guide, code style, development setup |

---

## License

This project is proprietary software. All rights reserved.
