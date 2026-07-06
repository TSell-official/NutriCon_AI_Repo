"""API middleware: logging, error handling."""

from __future__ import annotations
from fastapi import Request
from fastapi.responses import JSONResponse
from utils.logger import logger
import time


async def log_requests(request: Request, call_next):
    """Log all incoming requests."""
    start = time.time()
    logger.info(f"[API] {request.method} {request.url.path}")
    try:
        response = await call_next(request)
        elapsed = (time.time() - start) * 1000
        logger.info(f"[API] {request.method} {request.url.path} → {response.status_code} ({elapsed:.0f}ms)")
        return response
    except Exception as e:
        logger.error(f"[API] {request.method} {request.url.path} → Error: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error", "detail": str(e)},
        )
