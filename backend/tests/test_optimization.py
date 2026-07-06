"""Tests for the optimization engine."""

import pytest
from services.optimization_engine import OptimizationEngine


def test_score_recommendation_basic():
    engine = OptimizationEngine()
    rec = {
        "title": "Add daily protein shake",
        "description": "Increase protein intake",
        "category": "nutrition",
        "confidence": 0.8,
    }
    scored = engine.score_recommendation(rec)
    assert "score" in scored
    assert 0 <= scored["score"] <= 100
    assert "score_breakdown" in scored


def test_score_with_goal_alignment():
    engine = OptimizationEngine()
    rec = {"title": "Start running", "description": "3x per week", "category": "fitness", "confidence": 0.7}
    goals = [{"title": "Improve fitness", "category": "fitness"}]
    scored = engine.score_recommendation(rec, user_goals=goals)
    assert scored["score_breakdown"]["goal_alignment"] > 50


def test_score_with_budget():
    engine = OptimizationEngine()
    rec = {"title": "Gym membership", "description": "Join local gym", "category": "fitness", "confidence": 0.8, "estimated_cost": 50}
    scored_within = engine.score_recommendation(rec, user_budget=200)
    assert scored_within["score_breakdown"]["budget"] > 50

    rec_expensive = {**rec, "estimated_cost": 300}
    scored_over = engine.score_recommendation(rec_expensive, user_budget=200)
    assert scored_over["score_breakdown"]["budget"] < 30


def test_compare_recommendations():
    engine = OptimizationEngine()
    recs = [
        {"title": "A", "description": "x", "category": "health", "confidence": 0.5, "score": 40},
        {"title": "B", "description": "y", "category": "health", "confidence": 0.9, "score": 85},
        {"title": "C", "description": "z", "category": "health", "confidence": 0.7, "score": 60},
    ]
    ranked = engine.compare_recommendations(recs)
    assert ranked[0]["title"] == "B"
    assert ranked[-1]["title"] == "A"


def test_custom_weights():
    engine = OptimizationEngine(weights={
        "goal_alignment": 0.5,
        "efficiency": 0.1,
        "budget": 0.1,
        "sustainability": 0.1,
        "simplicity": 0.1,
        "quality": 0.1,
    })
    rec = {"title": "Test", "description": "x", "category": "health", "confidence": 0.5}
    goals = [{"title": "Health improvement", "category": "health"}]
    scored = engine.score_recommendation(rec, user_goals=goals)
    assert "score" in scored


def test_sustainability_scoring():
    engine = OptimizationEngine()
    # Sustainable recommendation (has keywords)
    rec_habit = {"title": "Daily morning walk routine", "description": "Walk 30min", "category": "health", "confidence": 0.7}
    scored = engine.score_recommendation(rec_habit)
    assert scored["score_breakdown"]["sustainability"] > 60

    # Non-habit recommendation
    rec_once = {"title": "Buy supplements", "description": "One-time purchase", "category": "health", "confidence": 0.7}
    scored2 = engine.score_recommendation(rec_once)
    assert scored2["score_breakdown"]["sustainability"] <= scored["score_breakdown"]["sustainability"]
