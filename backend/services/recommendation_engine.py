"""Recommendation engine — generates scored, validated recommendations."""

from __future__ import annotations
from services.optimization_engine import OptimizationEngine
from services.validation_engine import ValidationEngine
from repositories.recommendation_repository import RecommendationRepository
from utils.helpers import generate_id


class RecommendationEngine:
    """Generates recommendations with explanations, confidence, alternatives, and tradeoffs."""

    def __init__(self):
        self.optimizer = OptimizationEngine()
        self.validator = ValidationEngine()
        self.repo = RecommendationRepository()

    async def generate_recommendation(
        self,
        user_id: str,
        category: str,
        title: str,
        description: str,
        reasoning: str,
        confidence: float = 0.7,
        alternatives: list[dict] | None = None,
        tradeoffs: list[dict] | None = None,
        user_goals: list[dict] | None = None,
        user_budget: float | None = None,
        user_profile: dict | None = None,
        user_constraints: list[dict] | None = None,
    ) -> dict:
        """Create, score, validate, and store a recommendation."""
        rec = {
            "id": generate_id(),
            "user_id": user_id,
            "category": category,
            "title": title,
            "description": description,
            "reasoning": reasoning,
            "confidence": confidence,
            "alternatives": alternatives or [],
            "tradeoffs": tradeoffs or [],
        }

        # Score the recommendation
        rec = self.optimizer.score_recommendation(
            rec,
            user_goals=user_goals,
            user_budget=user_budget,
            user_preferences=[],
        )

        # Validate the recommendation
        validation = self.validator.validate_recommendation(
            rec,
            user_profile=user_profile,
            user_goals=user_goals,
            user_constraints=user_constraints,
        )

        rec["validation"] = validation

        # Store if valid
        if validation["is_valid"]:
            await self.repo.create_recommendation(user_id, rec)

        return rec

    async def get_user_recommendations(self, user_id: str, limit: int = 10) -> list[dict]:
        """Get pending recommendations for a user."""
        return await self.repo.get_pending(user_id, limit)
