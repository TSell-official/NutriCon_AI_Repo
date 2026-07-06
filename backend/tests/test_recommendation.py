"""Tests for the recommendation engine."""

import pytest
from services.recommendation_engine import RecommendationEngine
from repositories.user_repository import UserRepository


@pytest.mark.asyncio
async def test_generate_recommendation(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    engine = RecommendationEngine()
    rec = await engine.generate_recommendation(
        user_id=user["id"],
        category="nutrition",
        title="Increase protein intake",
        description="Add a protein source to every meal",
        reasoning="Current diet may be protein-deficient based on activity level",
        confidence=0.8,
        alternatives=[{"title": "Protein supplements", "description": "Use whey protein powder"}],
        tradeoffs=[{"pro": "Better muscle recovery", "con": "Higher grocery cost"}],
    )

    assert rec["title"] == "Increase protein intake"
    assert "score" in rec
    assert rec["score"] > 0
    assert "validation" in rec
    assert rec["validation"]["is_valid"] is True


@pytest.mark.asyncio
async def test_get_user_recommendations(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    engine = RecommendationEngine()
    await engine.generate_recommendation(
        user_id=user["id"],
        category="health",
        title="Daily walk",
        description="30 minutes",
        reasoning="Improves cardiovascular health",
        confidence=0.9,
    )

    recs = await engine.get_user_recommendations(user["id"])
    assert len(recs) >= 1


@pytest.mark.asyncio
async def test_recommendation_with_budget_validation(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    engine = RecommendationEngine()
    rec = await engine.generate_recommendation(
        user_id=user["id"],
        category="nutrition",
        title="Meal prep service",
        description="Weekly meal delivery",
        reasoning="Saves time and ensures balanced nutrition",
        confidence=0.75,
        user_budget=100.0,
    )

    assert "score" in rec
    assert "validation" in rec
