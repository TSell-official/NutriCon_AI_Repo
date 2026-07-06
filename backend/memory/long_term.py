"""Long-term memory: preferences, dislikes, constraints, patterns."""

from __future__ import annotations
from repositories.memory_repository import MemoryRepository, PreferenceRepository
import re


class LongTermMemory:
    def __init__(self):
        self.memory_repo = MemoryRepository()
        self.pref_repo = PreferenceRepository()

    async def get_context(self, user_id: str) -> dict:
        """Retrieve long-term memory context."""
        preferences = await self.memory_repo.get_memories_by_category(user_id, "preference", limit=10)
        dislikes = await self.memory_repo.get_memories_by_category(user_id, "dislike", limit=5)
        constraints = await self.memory_repo.get_memories_by_category(user_id, "constraint", limit=5)
        patterns = await self.memory_repo.get_memories_by_category(user_id, "pattern", limit=5)

        return {
            "preferences": preferences,
            "dislikes": dislikes,
            "constraints": constraints,
            "patterns": patterns,
        }

    async def extract_and_store(self, user_id: str, message: str, intent: str = "") -> None:
        """Extract preferences, dislikes, and constraints from user message using rules."""
        msg_lower = message.lower()

        # Detect preferences
        like_patterns = [
            r"i (?:like|love|enjoy|prefer)\s+(.+?)(?:\.|,|$)",
            r"i'm (?:into|a fan of)\s+(.+?)(?:\.|,|$)",
            r"my favorite (?:is|are)\s+(.+?)(?:\.|,|$)",
        ]
        for pattern in like_patterns:
            matches = re.findall(pattern, msg_lower)
            for match in matches:
                await self.memory_repo.store_memory(
                    user_id=user_id,
                    memory_type="long_term",
                    category="preference",
                    content=match.strip()[:200],
                    importance=0.7,
                )

        # Detect dislikes
        dislike_patterns = [
            r"i (?:don'?t like|hate|dislike|can'?t stand|avoid)\s+(.+?)(?:\.|,|$)",
            r"i'm (?:allergic to|intolerant to)\s+(.+?)(?:\.|,|$)",
            r"no\s+(.+?)(?:\s+please|\.|,|$)",
        ]
        for pattern in dislike_patterns:
            matches = re.findall(pattern, msg_lower)
            for match in matches:
                await self.memory_repo.store_memory(
                    user_id=user_id,
                    memory_type="long_term",
                    category="dislike",
                    content=match.strip()[:200],
                    importance=0.8,
                )

        # Detect constraints
        constraint_patterns = [
            r"i (?:can'?t|cannot|am unable to)\s+(.+?)(?:\.|,|$)",
            r"my budget is\s+(.+?)(?:\.|,|$)",
            r"i (?:only have|have only)\s+(.+?)(?:\.|,|$)",
        ]
        for pattern in constraint_patterns:
            matches = re.findall(pattern, msg_lower)
            for match in matches:
                await self.memory_repo.store_memory(
                    user_id=user_id,
                    memory_type="long_term",
                    category="constraint",
                    content=match.strip()[:200],
                    importance=0.9,
                )
