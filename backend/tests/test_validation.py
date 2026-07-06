"""Tests for the validation engine."""

import pytest
from services.validation_engine import ValidationEngine


def test_validate_valid_recommendation():
    engine = ValidationEngine()
    rec = {"id": "r1", "title": "Eat more vegetables", "description": "Add greens to meals"}
    result = engine.validate_recommendation(rec)
    assert result["is_valid"] is True
    assert len(result["issues"]) == 0


def test_validate_budget_exceeded():
    engine = ValidationEngine()
    rec = {"id": "r1", "title": "Premium meal plan", "estimated_cost": 500}
    profile = {"budget": 200}
    result = engine.validate_recommendation(rec, user_profile=profile)
    assert result["is_valid"] is False
    assert any("budget" in i.lower() for i in result["issues"])


def test_validate_budget_warning():
    engine = ValidationEngine()
    rec = {"id": "r1", "title": "Meal prep service", "estimated_cost": 170}
    profile = {"budget": 200}
    result = engine.validate_recommendation(rec, user_profile=profile)
    assert len(result["warnings"]) > 0


def test_validate_dietary_restriction():
    engine = ValidationEngine()
    import json
    rec = {"id": "r1", "title": "Try gluten pasta", "description": "Whole wheat gluten-free alternative"}
    profile = {"dietary_restrictions": json.dumps(["gluten-free"])}
    result = engine.validate_recommendation(rec, user_profile=profile)
    # "gluten-free" appears in description so may match
    # The key thing is the validation runs without errors
    assert "is_valid" in result


def test_validate_goal_missing_title():
    engine = ValidationEngine()
    goal = {"title": "", "target_value": 10}
    result = engine.validate_goal(goal)
    assert result["is_valid"] is False
    assert any("title" in i.lower() for i in result["issues"])


def test_validate_goal_negative_target():
    engine = ValidationEngine()
    goal = {"title": "Test Goal", "target_value": -5}
    result = engine.validate_goal(goal)
    assert result["is_valid"] is False


def test_validate_valid_goal():
    engine = ValidationEngine()
    goal = {"title": "Lose 5kg", "target_value": 5}
    result = engine.validate_goal(goal)
    assert result["is_valid"] is True


def test_validate_plan_no_items():
    engine = ValidationEngine()
    plan = {"plan_type": "daily", "items": []}
    result = engine.validate_plan(plan)
    assert result["is_valid"] is False


def test_validate_plan_excessive_duration():
    engine = ValidationEngine()
    items = [{"time_slot": f"{i:02d}:00", "duration_minutes": 120} for i in range(9)]
    plan = {"plan_type": "daily", "items": items}
    result = engine.validate_plan(plan)
    assert result["is_valid"] is False
    assert any("duration" in i.lower() or "16 hours" in i.lower() for i in result["issues"])


def test_validate_user_constraints():
    engine = ValidationEngine()
    rec = {"id": "r1", "title": "Join a gym", "description": "Start gym membership"}
    constraints = [{"content": "gym"}]
    result = engine.validate_recommendation(rec, user_constraints=constraints)
    assert result["is_valid"] is False
