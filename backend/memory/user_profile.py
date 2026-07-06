"""User profile memory: demographics, objectives, budgets, restrictions."""

from __future__ import annotations
from repositories.user_repository import UserRepository, ProfileRepository
import json


class UserProfileMemory:
    def __init__(self):
        self.user_repo = UserRepository()
        self.profile_repo = ProfileRepository()

    async def get_context(self, user_id: str) -> dict:
        """Retrieve user profile context."""
        user = await self.user_repo.find_by_id(user_id)
        profile = await self.profile_repo.get_by_user_id(user_id)

        if not user:
            return {"summary": "Unknown user."}

        summary_parts = [f"Name: {user.get('name', 'Unknown')}"]

        if profile:
            if profile.get("age"):
                summary_parts.append(f"Age: {profile['age']}")
            if profile.get("gender"):
                summary_parts.append(f"Gender: {profile['gender']}")
            if profile.get("activity_level"):
                summary_parts.append(f"Activity level: {profile['activity_level']}")

            health_goals = profile.get("health_goals", "[]")
            if isinstance(health_goals, str):
                health_goals = json.loads(health_goals)
            if health_goals:
                summary_parts.append(f"Health goals: {', '.join(health_goals)}")

            dietary = profile.get("dietary_restrictions", "[]")
            if isinstance(dietary, str):
                dietary = json.loads(dietary)
            if dietary:
                summary_parts.append(f"Dietary restrictions: {', '.join(dietary)}")

            if profile.get("budget"):
                summary_parts.append(f"Budget: ${profile['budget']}")

        return {
            "summary": "\n".join(summary_parts),
            "user": user,
            "profile": profile,
        }
