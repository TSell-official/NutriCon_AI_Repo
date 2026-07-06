"""Short-term memory: recent conversations, active goals, current plans."""

from __future__ import annotations
from repositories.memory_repository import MemoryRepository
from repositories.plan_repository import GoalRepository, PlanRepository
from repositories.analytics_repository import MessageRepository


class ShortTermMemory:
    def __init__(self):
        self.memory_repo = MemoryRepository()
        self.goal_repo = GoalRepository()
        self.plan_repo = PlanRepository()
        self.message_repo = MessageRepository()

    async def get_context(self, user_id: str, session_id: str | None = None) -> dict:
        """Retrieve short-term context: recent messages, active goals, current plans."""
        recent_messages = await self.message_repo.get_recent_messages(user_id, limit=10)
        active_goals = await self.goal_repo.get_active_goals(user_id)
        current_plans = await self.plan_repo.get_active_plans(user_id)

        return {
            "recent_messages": recent_messages,
            "active_goals": active_goals,
            "current_plans": current_plans,
        }

    async def store_message(self, user_id: str, content: str) -> None:
        """Store a message as short-term memory."""
        await self.memory_repo.store_memory(
            user_id=user_id,
            memory_type="short_term",
            category="conversation",
            content=content[:500],
            importance=0.3,
        )
