"""Tests for Nutrition Engine math."""

from services.nutrition_engine import NutritionEngine


def test_calculate_bmr_male():
    # Mifflin-St Jeor: (10 * 80) + (6.25 * 180) - (5 * 30) + 5 = 800 + 1125 - 150 + 5 = 1780
    bmr = NutritionEngine.calculate_bmr(80, 180, 30, "male")
    assert bmr == 1780.0


def test_calculate_bmr_female():
    # Mifflin-St Jeor: (10 * 65) + (6.25 * 165) - (5 * 28) - 161 = 650 + 1031.25 - 140 - 161 = 1380.25
    bmr = NutritionEngine.calculate_bmr(65, 165, 28, "female")
    assert bmr == 1380.25


def test_tdee_calculation():
    bmr = 1500
    tdee = NutritionEngine.calculate_tdee(bmr, "moderate")
    assert tdee == 1500 * 1.55


def test_aggregate_meal_calories():
    plan = {
        "items": [
            {"recipe": {"calories": 300, "protein": 20, "carbs": 30, "fat": 10}},
            {"recipe": {"calories": 500, "protein": 40, "carbs": 50, "fat": 15}},
        ]
    }
    totals = NutritionEngine.aggregate_meal_calories(plan)
    assert totals["calories"] == 800
    assert totals["protein"] == 60
    assert totals["carbs"] == 80
    assert totals["fat"] == 25
