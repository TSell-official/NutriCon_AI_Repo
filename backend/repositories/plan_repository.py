"""Plan and Goal repository."""

from __future__ import annotations
from datetime import datetime, timezone
from repositories.base_repository import BaseRepository
from database.connection import get_connection
from utils.helpers import generate_id
import json


class GoalRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "goals"

    async def create_goal(self, user_id: str, data: dict) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        goal = {
            "id": generate_id(),
            "user_id": user_id,
            "title": data["title"],
            "description": data.get("description", ""),
            "category": data.get("category", "general"),
            "target_value": data.get("target_value"),
            "current_value": data.get("current_value", 0),
            "unit": data.get("unit", ""),
            "deadline": data.get("deadline"),
            "status": "active",
            "priority": data.get("priority", 1),
            "created_at": now,
            "updated_at": now,
        }
        await self.insert(goal)
        return goal

    async def get_active_goals(self, user_id: str) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM goals WHERE user_id = ? AND status = 'active' ORDER BY priority DESC",
                (user_id,),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def update_goal(self, goal_id: str, data: dict) -> bool:
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        return await self.update(goal_id, data)


class PlanRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "plans"

    async def create_plan(self, user_id: str, data: dict) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        plan = {
            "id": generate_id(),
            "user_id": user_id,
            "goal_id": data.get("goal_id"),
            "plan_type": data.get("plan_type", "daily"),
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "items_json": json.dumps(data.get("weekly_plan", data.get("items", []))),
            "score": data.get("score", 0),
            "status": "active",
            "version": 1,
            "created_at": now,
            "updated_at": now,
        }
        await self.insert(plan)
        return plan

    async def get_active_plans(self, user_id: str) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM plans WHERE user_id = ? AND status = 'active' ORDER BY created_at DESC",
                (user_id,),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def update_plan(self, plan_id: str, data: dict) -> bool:
        if "items" in data:
            data["items_json"] = json.dumps(data.pop("items"))
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        return await self.update(plan_id, data)
