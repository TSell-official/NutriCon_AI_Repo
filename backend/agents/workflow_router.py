"""Workflow Router — routes intents to appropriate service pipelines."""

from __future__ import annotations
from services.planning_engine import PlanningEngine
from services.recommendation_engine import RecommendationEngine
from repositories.plan_repository import GoalRepository, PlanRepository
from repositories.analytics_repository import AnalyticsRepository


class WorkflowRouter:
    """Routes classified intents to the appropriate services."""

    def __init__(self):
        self.planning = PlanningEngine()
        self.recommendation = RecommendationEngine()
        self.goal_repo = GoalRepository()
        self.plan_repo = PlanRepository()
        self.analytics_repo = AnalyticsRepository()

    async def route(self, intent: str, user_id: str, message: str, context: dict) -> dict:
        """Route an intent to the appropriate handler and return enrichment data."""
        handler = getattr(self, f"_handle_{intent}", self._handle_general)
        result = await handler(user_id, message, context)

        # Track analytics
        await self.analytics_repo.track_event(user_id, f"intent_{intent}", {"message_preview": message[:100]})

        return result

    async def _handle_goal_create(self, user_id: str, message: str, context: dict) -> dict:
        """User wants to create a goal — extract info for LLM to discuss."""
        active_goals = await self.goal_repo.get_active_goals(user_id)
        return {
            "action": "goal_create",
            "existing_goals": [g.get("title", "") for g in active_goals[:5]],
            "instruction": "Help the user define a clear, measurable goal. Ask clarifying questions about target, timeline, and priority.",
        }

    async def _handle_plan_request(self, user_id: str, message: str, context: dict) -> dict:
        """User wants a plan — generate one deterministically."""
        goals = await self.goal_repo.get_active_goals(user_id)
        primary_goal = goals[0] if goals else None

        plan_type = "weekly" if "week" in message.lower() else "daily"

        if plan_type == "weekly":
            plan_data = self.planning.generate_weekly_plan(goals=goals)
        else:
            plan_data = self.planning.generate_daily_plan(goal=primary_goal)

        # Store the plan
        plan_data["user_id"] = user_id
        stored = await self.plan_repo.create_plan(user_id, plan_data)

        return {
            "action": "plan_generated",
            "plan": plan_data,
            "plan_id": stored.get("id", ""),
            "instruction": "Present this plan to the user in a clear, structured format. Explain the rationale.",
        }

    async def _handle_recommendation_request(self, user_id: str, message: str, context: dict) -> dict:
        """User wants recommendations."""
        goals = await self.goal_repo.get_active_goals(user_id)
        return {
            "action": "recommendation_request",
            "goals": [g.get("title", "") for g in goals[:5]],
            "instruction": "Generate personalized recommendations based on the user's goals and context. Include reasoning.",
        }

    async def _handle_progress_check(self, user_id: str, message: str, context: dict) -> dict:
        """User wants progress update."""
        goals = await self.goal_repo.get_active_goals(user_id)
        plans = await self.plan_repo.get_active_plans(user_id)
        summary = await self.analytics_repo.get_summary(user_id)

        return {
            "action": "progress_report",
            "goals": goals,
            "plans": plans,
            "analytics": summary,
            "instruction": "Give the user a clear progress update based on this data. Be encouraging but honest.",
        }

    async def _handle_preference_update(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "preference_noted",
            "instruction": "Acknowledge the preference and explain how it will affect future recommendations.",
        }

    async def _handle_profile_update(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "profile_update",
            "instruction": "Acknowledge the profile information. Ask for any missing key details.",
        }

    async def _handle_greeting(self, user_id: str, message: str, context: dict) -> dict:
        goals = await self.goal_repo.get_active_goals(user_id)
        return {
            "action": "greeting",
            "has_goals": len(goals) > 0,
            "goal_count": len(goals),
            "instruction": "Greet the user warmly. If they have goals, briefly mention their progress. If new, introduce yourself.",
        }

    async def _handle_question(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "answer_question",
            "instruction": "Answer the question using available context. Be accurate and concise.",
        }

    async def _handle_feedback(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "feedback_received",
            "instruction": "Acknowledge the feedback. Adjust recommendations or plans if needed.",
        }

    async def _handle_pantry_update(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "pantry_update",
            "instruction": "Acknowledge the pantry update. Explain how it will reduce waste and save money in the next plan.",
        }

    async def _handle_meal_feedback(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "meal_feedback",
            "instruction": "Acknowledge the feedback on the meal or budget. Explain that their preferences have been updated for future plans.",
        }

    async def _handle_weekly_checkin(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "weekly_checkin",
            "instruction": "Conduct a weekly check-in. Ask how well they followed the plan, if they met nutrition goals, and if they stayed on budget.",
        }

    async def _handle_nutrition_question(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "nutrition_question",
            "instruction": "Answer the nutrition question accurately. NEVER invent macro values for specific foods; give general advice or refer to the plan.",
        }

    async def _handle_shopping_list(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "shopping_list",
            "instruction": "Generate or retrieve the weekly shopping list based on the active plan minus pantry items. Present it categorized.",
        }

    async def _handle_general(self, user_id: str, message: str, context: dict) -> dict:
        return {
            "action": "general_conversation",
            "instruction": "Respond helpfully. If the user seems to have a goal or need, guide them toward setting one.",
        }
