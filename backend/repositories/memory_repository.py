"""Memory repository for all memory types."""

from __future__ import annotations
from datetime import datetime, timezone
from repositories.base_repository import BaseRepository
from database.connection import get_connection
from utils.helpers import generate_id
import json


class MemoryRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "memories"

    async def store_memory(
        self,
        user_id: str,
        memory_type: str,
        category: str,
        content: str,
        importance: float = 0.5,
        metadata: dict | None = None,
        expires_at: str | None = None,
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        memory = {
            "id": generate_id(),
            "user_id": user_id,
            "memory_type": memory_type,
            "category": category,
            "content": content,
            "metadata_json": json.dumps(metadata or {}),
            "importance": importance,
            "created_at": now,
            "expires_at": expires_at,
        }
        await self.insert(memory)
        return memory

    async def get_memories_by_type(
        self, user_id: str, memory_type: str, limit: int = 50
    ) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM memories WHERE user_id = ? AND memory_type = ? "
                "ORDER BY importance DESC, created_at DESC LIMIT ?",
                (user_id, memory_type, limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def get_memories_by_category(
        self, user_id: str, category: str, limit: int = 20
    ) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM memories WHERE user_id = ? AND category = ? "
                "ORDER BY importance DESC, created_at DESC LIMIT ?",
                (user_id, category, limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def search_memories(self, user_id: str, query: str, limit: int = 10) -> list[dict]:
        """Simple keyword search in memory content."""
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM memories WHERE user_id = ? AND content LIKE ? "
                "ORDER BY importance DESC LIMIT ?",
                (user_id, f"%{query}%", limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def cleanup_expired(self) -> int:
        now = datetime.now(timezone.utc).isoformat()
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "DELETE FROM memories WHERE expires_at IS NOT NULL AND expires_at < ?",
                (now,),
            )
            await conn.commit()
            return cursor.rowcount
        finally:
            await conn.close()


class PreferenceRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "preferences"

    async def set_preference(
        self, user_id: str, category: str, key: str, value: str, confidence: float = 0.5
    ) -> dict:
        # Upsert pattern
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT id FROM preferences WHERE user_id = ? AND category = ? AND key = ?",
                (user_id, category, key),
            )
            existing = await cursor.fetchone()

            if existing:
                await conn.execute(
                    "UPDATE preferences SET value = ?, confidence = ? WHERE id = ?",
                    (value, confidence, existing[0]),
                )
                await conn.commit()
                return {"id": existing[0], "user_id": user_id, "category": category, "key": key, "value": value}
            else:
                pref_id = generate_id()
                now = datetime.now(timezone.utc).isoformat()
                await conn.execute(
                    "INSERT INTO preferences (id, user_id, category, key, value, confidence, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (pref_id, user_id, category, key, value, confidence, now),
                )
                await conn.commit()
                return {"id": pref_id, "user_id": user_id, "category": category, "key": key, "value": value}
        finally:
            await conn.close()

    async def get_preferences(self, user_id: str, category: str | None = None) -> list[dict]:
        conn = await get_connection()
        try:
            if category:
                cursor = await conn.execute(
                    "SELECT * FROM preferences WHERE user_id = ? AND category = ? ORDER BY confidence DESC",
                    (user_id, category),
                )
            else:
                cursor = await conn.execute(
                    "SELECT * FROM preferences WHERE user_id = ? ORDER BY confidence DESC",
                    (user_id,),
                )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()
