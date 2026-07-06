"""Recommendation repository."""

from __future__ import annotations
from datetime import datetime, timezone
from repositories.base_repository import BaseRepository
from database.connection import get_connection
from utils.helpers import generate_id
import json


class RecommendationRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "recommendations"

    async def create_recommendation(self, user_id: str, data: dict) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        rec = {
            "id": generate_id(),
            "user_id": user_id,
            "category": data.get("category", "general"),
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "reasoning": data.get("reasoning", ""),
            "confidence": data.get("confidence", 0.5),
            "score": data.get("score", 0.0),
            "alternatives_json": json.dumps(data.get("alternatives", [])),
            "tradeoffs_json": json.dumps(data.get("tradeoffs", [])),
            "status": "pending",
            "created_at": now,
        }
        await self.insert(rec)
        return rec

    async def get_pending(self, user_id: str, limit: int = 10) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM recommendations WHERE user_id = ? AND status = 'pending' "
                "ORDER BY score DESC LIMIT ?",
                (user_id, limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def update_status(self, rec_id: str, status: str) -> bool:
        return await self.update(rec_id, {"status": status})
