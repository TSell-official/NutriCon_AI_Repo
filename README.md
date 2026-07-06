# NutriCon AI — Intelligent Personal Concierge Platform

<div align="center">

**A Production-Quality Agentic AI Platform that helps users achieve personal health goals through deterministic planning, LLM optimization, and evidence-based recommendations.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB.svg)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.8-blue.svg)](https://typescriptlang.org)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-4-06B6D4.svg)](https://tailwindcss.com)

</div>

---

## 🚀 The Problem & Solution

**The Problem:** Traditional diet apps are static spreadsheets. Standard AI chatbots forget your preferences the moment you refresh the page. Users lack a personalized, persistent agent that actively manages their nutrition, budget, and pantry across long periods of time.

**The Solution:** NutriCon AI bridges the gap between static planners and stateless LLMs. It utilizes an **Agentic Workflow Architecture** featuring intent routing, real-time token streaming, and a unified Long-Term Memory Engine that persists user preferences, dislikes, and constraints across sessions.

---

## 🧠 Technical Architecture

NutriCon AI is built on a modern, decoupled tech stack designed for low-latency streaming and high-reliability deterministic logic.

### 1. Agentic Orchestration Engine
Unlike simple LLM wrappers, NutriCon parses every user message through a multi-step orchestration pipeline:
- **Intent Classification:** Uses Regex heuristics backed by LLM fallback to categorize user intent (e.g., `goal_create`, `plan_request`, `pantry_update`).
- **Workflow Routing:** Directs intents to specialized Python engines (`PlanningEngine`, `RecommendationEngine`) which execute deterministic, hard-coded logic *before* consulting the LLM.
- **Memory Injection:** Retrieves and injects relevant context (allergies, budget, past feedback) into the prompt dynamically.

### 2. High-Performance Token Streaming
To combat the high latency of multi-step AI orchestration, the backend utilizes an asynchronous generator that streams the final LLM response token-by-token over **Server-Sent Events (SSE)**. The React frontend consumes this stream, parsing markdown and interactive `chart.js` widgets in real-time.

### 3. Unified Memory Engine
- **Short-Term Context:** Maintains rolling conversation history for natural dialogue.
- **Long-Term Memory:** Actively monitors the conversation stream to extract and persist implicit user preferences (e.g., "I hate broccoli") into a vector-like SQLite database for future sessions.

---

## 🛠️ Stack & Infrastructure

| Layer | Component | Technology |
|-------|-----------|------------|
| **UI / Frontend** | Chat, Dashboard, Goal Tracker | React, TypeScript, TailwindCSS, Chart.js, Framer Motion |
| **Orchestrator** | Intent → Routing → Memory → SSE Stream | Python, FastAPI, Uvicorn |
| **Business Logic** | Deterministic Planning & Validation | Pure Python |
| **AI Models** | Pluggable LLM Provider | OpenAI (`gpt-4o-mini`), Cerebras (`llama-3`) |
| **Database** | Persistent Memory, Plans, Analytics | SQLite, `aiosqlite` |

---

## 💻 Quick Start (Local Demo)

To run NutriCon AI locally for a Capstone presentation:

### 1. Start the Backend (Terminal 1)
```bash
cd backend
pip install -r requirements.txt
# Ensure your .env file is configured with your API Keys
python -m uvicorn main:app --reload
```

### 2. Start the Frontend (Terminal 2)
```bash
cd frontend
npm install
npm run dev
```

### 3. Launch
Navigate to `http://localhost:5173` in your browser.

---

## 📚 Documentation
- [System Architecture](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

*Built for Capstone 2026.*
