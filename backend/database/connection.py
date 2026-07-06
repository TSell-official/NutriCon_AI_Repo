"""Database connection layer with SQLite/PostgreSQL abstraction."""

from __future__ import annotations

import aiosqlite
import sqlite3
import os
from pathlib import Path
from typing import Any

_db_path: str | None = None


def _resolve_db_path() -> str:
    """Resolve database file path from settings."""
    global _db_path
    if _db_path:
        return _db_path
    try:
        from config import get_settings
        settings = get_settings()
        raw = settings.database_url
    except Exception:
        raw = os.getenv("DATABASE_URL", "sqlite:///./nutricon.db")
    if raw.startswith("sqlite:///"):
        path = raw.replace("sqlite:///", "")
        if path.startswith("./"):
            path = os.path.join(Path(__file__).resolve().parent.parent, path[2:])
        _db_path = str(path)
    else:
        _db_path = raw
    return _db_path


async def get_connection() -> aiosqlite.Connection:
    """Get an async SQLite connection with row factory."""
    db_path = _resolve_db_path()
    conn = await aiosqlite.connect(db_path)
    conn.row_factory = aiosqlite.Row
    await conn.execute("PRAGMA journal_mode=WAL")
    await conn.execute("PRAGMA foreign_keys=ON")
    return conn


def get_sync_connection() -> sqlite3.Connection:
    """Get a synchronous SQLite connection."""
    db_path = _resolve_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


async def execute_query(query: str, params: tuple = ()) -> list[dict[str, Any]]:
    """Execute a query and return results as list of dicts."""
    conn = await get_connection()
    try:
        cursor = await conn.execute(query, params)
        rows = await cursor.fetchall()
        if rows and len(rows) > 0:
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        return []
    finally:
        await conn.close()


async def execute_write(query: str, params: tuple = ()) -> str | None:
    """Execute a write query and return lastrowid."""
    conn = await get_connection()
    try:
        cursor = await conn.execute(query, params)
        await conn.commit()
        return str(cursor.lastrowid) if cursor.lastrowid else None
    finally:
        await conn.close()


async def execute_many(query: str, params_list: list[tuple]) -> None:
    """Execute many write queries."""
    conn = await get_connection()
    try:
        await conn.executemany(query, params_list)
        await conn.commit()
    finally:
        await conn.close()
