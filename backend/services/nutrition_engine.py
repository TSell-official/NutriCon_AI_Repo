"""Deterministic mathematical foundations for nutrition. No LLM used here."""

from __future__ import annotations


class NutritionEngine:
    """Calculates TDEE, BMR, and macro breakdowns."""

    @staticmethod
    def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
        """Mifflin-St Jeor Equation for BMR."""
        if not weight_kg or not height_cm or not age or not gender:
            return 2000.0  # Fallback
            
        is_male = gender.lower() in ['male', 'm', 'man']
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
        return bmr + 5 if is_male else bmr - 161

    @staticmethod
    def get_activity_multiplier(activity_level: str) -> float:
        multipliers = {
            "sedentary": 1.2,        # Little or no exercise
            "light": 1.375,          # Light exercise 1-3 days/week
            "moderate": 1.55,        # Moderate exercise 3-5 days/week
            "active": 1.725,         # Heavy exercise 6-7 days/week
            "very_active": 1.9       # Very heavy exercise, physical job
        }
        return multipliers.get(activity_level.lower(), 1.55)

    @staticmethod
    def calculate_tdee(bmr: float, activity_level: str) -> float:
        return bmr * NutritionEngine.get_activity_multiplier(activity_level)

    @staticmethod
    def aggregate_meal_calories(meal_plan: dict) -> dict:
        """Sums up the calories and macros for a daily plan."""
        totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}
        
        for item in meal_plan.get("items", []):
            if "recipe" in item:
                recipe = item["recipe"]
                totals["calories"] += recipe.get("calories", 0)
                totals["protein"] += recipe.get("protein", 0)
                totals["carbs"] += recipe.get("carbs", 0)
                totals["fat"] += recipe.get("fat", 0)
                
        return totals

    @staticmethod
    def aggregate_weekly_calories(weekly_plan: list[dict]) -> dict:
        """Sums up the calories and macros across 7 days."""
        totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0}
        
        for daily_plan in weekly_plan:
            daily_totals = NutritionEngine.aggregate_meal_calories(daily_plan)
            for k, v in daily_totals.items():
                totals[k] += v
                
        return totals
