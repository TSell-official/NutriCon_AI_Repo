"""Central Memory Engine — retrieves and assembles context before every AI response."""

from __future__ import annotations
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory
from memory.user_profile import UserProfileMemory
from utils.logger import logger


class MemoryEngine:
    """Coordinates all memory subsystems to build rich user context."""

    def __init__(self):
        self.short_term = ShortTermMemory()
        self.long_term = LongTermMemory()
        self.user_profile = UserProfileMemory()

    async def get_full_context(self, user_id: str, session_id: str | None = None) -> dict:
        """Retrieve all relevant memory before generating a response."""
        logger.info(f"[Memory] Retrieving full context for user={user_id}")

        profile_ctx = await self.user_profile.get_context(user_id)
        short_ctx = await self.short_term.get_context(user_id, session_id)
        long_ctx = await self.long_term.get_context(user_id)

        return {
            "profile": profile_ctx,
            "short_term": short_ctx,
            "long_term": long_ctx,
        }

    def build_context_prompt(self, context: dict) -> str:
        """Build a condensed context string for LLM system prompt injection."""
        parts = []

        profile = context.get("profile", {})
        if profile:
            parts.append("=== USER PROFILE ===")
            parts.append(profile.get("summary", "No profile data."))

        short = context.get("short_term", {})
        if short:
            parts.append("\n=== CURRENT CONTEXT ===")
            if short.get("active_goals"):
                goals_text = "; ".join(g.get("title", "") for g in short["active_goals"][:5])
                parts.append(f"Active goals: {goals_text}")
            if short.get("current_plans"):
                plans_text = "; ".join(p.get("title", "") for p in short["current_plans"][:3])
                parts.append(f"Current plans: {plans_text}")

        long = context.get("long_term", {})
        if long:
            parts.append("\n=== LEARNED PREFERENCES ===")
            if long.get("preferences"):
                prefs = "; ".join(p.get("content", "")[:80] for p in long["preferences"][:8])
                parts.append(f"Likes: {prefs}")
            if long.get("dislikes"):
                dis = "; ".join(d.get("content", "")[:80] for d in long["dislikes"][:5])
                parts.append(f"Dislikes: {dis}")
            if long.get("constraints"):
                cons = "; ".join(c.get("content", "")[:80] for c in long["constraints"][:5])
                parts.append(f"Constraints: {cons}")

        return "\n".join(parts) if parts else "No user context available yet."

    async def store_from_conversation(self, user_id: str, message: str, role: str, intent: str = "") -> None:
        """Extract and store relevant memories from a conversation turn."""
        if role == "user":
            await self.short_term.store_message(user_id, message)
            # Extract preferences and facts from user messages
            await self.long_term.extract_and_store(user_id, message, intent)
