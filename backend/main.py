"""FastAPI application entry point."""

from __future__ import annotations
import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import get_settings
from database.migrations import run_migrations
from api.routes import router
from api.middleware import log_requests
from utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """App startup and shutdown events."""
    logger.info("[App] Starting NutriCon AI...")
    await run_migrations()
    logger.info("[App] Database ready.")
    yield
    logger.info("[App] Shutting down.")


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="AI Concierge Agent Platform — Intelligent personal advisor",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging
app.middleware("http")(log_requests)

# Mount routes
app.include_router(router)


@app.get("/")
async def root():
    return {"name": settings.app_name, "version": "1.0.0", "status": "running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.app_host, port=settings.app_port, reload=settings.app_debug)
