"""Analytics repository with aggregation queries."""

from __future__ import annotations
from datetime import datetime, timezone, timedelta
from repositories.base_repository import BaseRepository
from database.connection import get_connection
from utils.helpers import generate_id
import json


class AnalyticsRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "analytics"

    async def track_event(self, user_id: str, event_type: str, event_data: dict | None = None) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        event = {
            "id": generate_id(),
            "user_id": user_id,
            "event_type": event_type,
            "event_data_json": json.dumps(event_data or {}),
            "created_at": now,
        }
        await self.insert(event)
        return event

    async def get_summary(self, user_id: str) -> dict:
        conn = await get_connection()
        try:
            # Total conversations (sessions)
            cursor = await conn.execute(
                "SELECT COUNT(*) FROM sessions WHERE user_id = ?", (user_id,)
            )
            total_convos = (await cursor.fetchone())[0]

            # Goals
            cursor = await conn.execute(
                "SELECT COUNT(*) FROM goals WHERE user_id = ?", (user_id,)
            )
            total_goals = (await cursor.fetchone())[0]

            cursor = await conn.execute(
                "SELECT COUNT(*) FROM goals WHERE user_id = ? AND status = 'completed'", (user_id,)
            )
            completed_goals = (await cursor.fetchone())[0]

            # Active plans
            cursor = await conn.execute(
                "SELECT COUNT(*) FROM plans WHERE user_id = ? AND status = 'active'", (user_id,)
            )
            active_plans = (await cursor.fetchone())[0]

            # Recommendations
            cursor = await conn.execute(
                "SELECT COUNT(*) FROM recommendations WHERE user_id = ?", (user_id,)
            )
            total_recs = (await cursor.fetchone())[0]

            cursor = await conn.execute(
                "SELECT COUNT(*) FROM recommendations WHERE user_id = ? AND status = 'accepted'",
                (user_id,),
            )
            accepted_recs = (await cursor.fetchone())[0]

            # Daily activity last 7 days
            seven_days_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
            cursor = await conn.execute(
                "SELECT DATE(created_at) as day, COUNT(*) as count FROM messages "
                "WHERE user_id = ? AND created_at >= ? GROUP BY DATE(created_at) ORDER BY day",
                (user_id, seven_days_ago),
            )
            daily_rows = await cursor.fetchall()
            daily_activity = [{"day": row[0], "count": row[1]} for row in daily_rows]

            goal_rate = (completed_goals / total_goals * 100) if total_goals > 0 else 0
            rec_rate = (accepted_recs / total_recs * 100) if total_recs > 0 else 0
            engagement = min(100, total_convos * 5 + total_goals * 10 + accepted_recs * 15)

            return {
                "total_conversations": total_convos,
                "total_goals": total_goals,
                "completed_goals": completed_goals,
                "active_plans": active_plans,
                "total_recommendations": total_recs,
                "accepted_recommendations": accepted_recs,
                "engagement_score": round(engagement, 2),
                "goal_completion_rate": round(goal_rate, 2),
                "recommendation_acceptance_rate": round(rec_rate, 2),
                "daily_activity": daily_activity,
            }
        finally:
            await conn.close()


class SessionRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "sessions"

    async def create_session(self, user_id: str) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        session = {
            "id": generate_id(),
            "user_id": user_id,
            "started_at": now,
            "ended_at": None,
            "message_count": 0,
        }
        await self.insert(session)
        return session

    async def increment_message_count(self, session_id: str) -> None:
        conn = await get_connection()
        try:
            await conn.execute(
                "UPDATE sessions SET message_count = message_count + 1 WHERE id = ?",
                (session_id,),
            )
            await conn.commit()
        finally:
            await conn.close()


class MessageRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "messages"

    async def add_message(
        self, session_id: str, user_id: str, role: str, content: str, intent: str = "", metadata: dict | None = None
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        msg = {
            "id": generate_id(),
            "session_id": session_id,
            "user_id": user_id,
            "role": role,
            "content": content,
            "intent": intent,
            "metadata_json": json.dumps(metadata or {}),
            "created_at": now,
        }
        await self.insert(msg)
        return msg

    async def get_session_messages(self, session_id: str, limit: int = 50) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM messages WHERE session_id = ? ORDER BY created_at ASC LIMIT ?",
                (session_id, limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def get_recent_messages(self, user_id: str, limit: int = 20) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM messages WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                (user_id, limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()
