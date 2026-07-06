"""Database migration runner."""

from __future__ import annotations

import os
from pathlib import Path
from database.connection import get_connection


SCHEMA_PATH = os.path.join(Path(__file__).resolve().parent, "schema.sql")


async def run_migrations() -> None:
    """Run all SQL schema migrations."""
    with open(SCHEMA_PATH, "r") as f:
        schema_sql = f.read()

    conn = await get_connection()
    try:
        statements = [s.strip() for s in schema_sql.split(";") if s.strip()]
        for stmt in statements:
            await conn.execute(stmt)
        await conn.commit()
        print("[DB] Migrations completed successfully.")
    finally:
        await conn.close()


async def reset_database() -> None:
    """Drop all tables and re-run migrations. USE ONLY IN DEV/TEST."""
    tables = [
        "messages", "sessions", "analytics", "recommendations",
        "shopping_lists", "pantry_items", "recipes",
        "plans", "goals", "memories", "preferences", "profiles", "users"
    ]
    conn = await get_connection()
    try:
        for table in tables:
            await conn.execute(f"DROP TABLE IF EXISTS {table}")
        await conn.commit()
    finally:
        await conn.close()
    await run_migrations()
