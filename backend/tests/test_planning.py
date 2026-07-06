"""Tests for the planning engine."""

import pytest
from services.planning_engine import PlanningEngine


def test_generate_daily_plan():
    engine = PlanningEngine()
    plan = engine.generate_daily_plan()
    assert plan["plan_type"] == "daily"
    assert len(plan["items"]) > 0
    assert plan["score"] > 0
    assert plan["title"].startswith("Daily Plan")


def test_generate_daily_plan_with_goal():
    engine = PlanningEngine()
    goal = {"id": "g1", "title": "Lose 5kg", "category": "health"}
    plan = engine.generate_daily_plan(goal=goal)
    assert plan["plan_type"] == "daily"
    assert "Lose 5kg" in plan["description"]

    # Check that some items reference the goal
    goal_items = [i for i in plan["items"] if i.get("metadata", {}).get("goal_id") == "g1"]
    assert len(goal_items) > 0


def test_generate_weekly_plan():
    engine = PlanningEngine()
    goals = [
        {"id": "g1", "title": "Lose weight", "category": "health"},
        {"id": "g2", "title": "Read more", "category": "learning"},
    ]
    plan = engine.generate_weekly_plan(goals=goals)
    assert plan["plan_type"] == "weekly"
    assert len(plan["items"]) == 28  # 7 days × 4 items each
    assert "2 goals" in plan["description"]


def test_adjust_plan_complete_items():
    engine = PlanningEngine()
    plan = engine.generate_daily_plan()

    item_ids = [plan["items"][0]["id"], plan["items"][1]["id"]]
    adjusted = engine.adjust_plan(plan, {"complete_items": item_ids})

    completed = [i for i in adjusted["items"] if i["completed"]]
    assert len(completed) >= 2
    assert adjusted["version"] == 2


def test_adjust_plan_remove_items():
    engine = PlanningEngine()
    plan = engine.generate_daily_plan()
    original_count = len(plan["items"])

    remove_id = plan["items"][0]["id"]
    adjusted = engine.adjust_plan(plan, {"remove_items": [remove_id]})
    assert len(adjusted["items"]) == original_count - 1


def test_adjust_plan_add_items():
    engine = PlanningEngine()
    plan = engine.generate_daily_plan()
    original_count = len(plan["items"])

    new_items = [{"title": "Meditation", "duration_minutes": 15, "category": "rest"}]
    adjusted = engine.adjust_plan(plan, {"add_items": new_items})
    assert len(adjusted["items"]) == original_count + 1


def test_plan_score_range():
    engine = PlanningEngine()
    plan = engine.generate_daily_plan()
    assert 0 <= plan["score"] <= 100


def test_plan_items_have_required_fields():
    engine = PlanningEngine()
    plan = engine.generate_daily_plan()
    for item in plan["items"]:
        assert "id" in item
        assert "title" in item
        assert "duration_minutes" in item
        assert "category" in item
        assert "order" in item
