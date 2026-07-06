"""Tests for Coaching Engine adaptive feedback."""

from services.coaching_engine import CoachingEngine


def test_budget_adaptation():
    profile = {"budget": 100.0}
    updates = CoachingEngine.extract_feedback_and_adapt("user123", "That meal was too expensive", profile)
    assert "budget" in updates
    assert updates["budget"] < 100.0


def test_cooking_skill_adaptation():
    profile = {"cooking_skill": "advanced"}
    updates = CoachingEngine.extract_feedback_and_adapt("user123", "I spent too much cooking time", profile)
    assert updates["cooking_skill"] == "beginner"
    assert updates["meal_prep_preference"] == "high"


def test_breakfast_adaptation():
    profile = {"preferences_json": {}}
    updates = CoachingEngine.extract_feedback_and_adapt("user123", "I skipped breakfast again today", profile)
    assert updates["preferences_json"]["skip_breakfast"] is True
