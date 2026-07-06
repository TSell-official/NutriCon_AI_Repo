"""Tests for Meal Planning Engine."""

from services.meal_planning_engine import MealPlanningEngine


def test_weekly_plan_generation():
    engine = MealPlanningEngine()
    
    # Mocking recipes to ensure test stability even if recipes.json changes
    engine.recipes = [
        {"title": "Chicken Rice", "diet_tags": ["high protein"], "allergen_tags": [], "estimated_cost": 5.0, "ingredients_json": [{"name": "Chicken"}]},
        {"title": "Peanut Noodles", "diet_tags": ["vegan"], "allergen_tags": ["peanuts"], "estimated_cost": 3.0, "ingredients_json": [{"name": "Peanuts"}]}
    ]
    
    plan = engine.generate_7_day_plan(
        target_calories=2000,
        target_macros={"protein": 150},
        budget=100.0,
        dietary_restrictions=[],
        allergies=["peanuts"],
        pantry_items=[]
    )
    
    assert plan["plan_type"] == "weekly"
    assert len(plan["weekly_plan"]) == 7
    
    # Check that allergy filter worked
    for day in plan["weekly_plan"]:
        for item in day["items"]:
            assert "Peanut" not in item["recipe"]["title"]
