"""Rule-based Validation Engine — validates before recommendations or plans are delivered."""

from __future__ import annotations
from services.nutrition_engine import NutritionEngine


class ValidationEngine:
    """Validates nutrition targets, budgets, and allergies."""

    def __init__(self):
        pass

    def validate_plan(
        self, 
        plan: dict, 
        target_calories: int, 
        target_protein: int, 
        budget: float, 
        allergies: list[str]
    ) -> dict:
        """Strict validation of a meal plan."""
        issues = []
        warnings = []
        
        # Check weekly calories
        weekly_totals = NutritionEngine.aggregate_weekly_calories(plan.get("weekly_plan", []))
        avg_daily_calories = weekly_totals["calories"] / 7.0
        avg_daily_protein = weekly_totals["protein"] / 7.0
        
        # 10% variance allowed for calories
        if avg_daily_calories > target_calories * 1.1:
            issues.append(f"Average daily calories ({avg_daily_calories:.0f}) exceeds target ({target_calories}) by more than 10%.")
        elif avg_daily_calories < target_calories * 0.9:
            warnings.append(f"Average daily calories ({avg_daily_calories:.0f}) is more than 10% below target ({target_calories}).")
            
        # Protein should be met or exceeded, but warn if way over
        if avg_daily_protein < target_protein * 0.9:
            issues.append(f"Average daily protein ({avg_daily_protein:.0f}g) falls short of target ({target_protein}g).")
            
        # Check budget
        est_cost = plan.get("estimated_cost", 0.0)
        if est_cost > budget:
            issues.append(f"Plan cost (${est_cost:.2f}) exceeds weekly budget (${budget:.2f}).")
        elif est_cost > budget * 0.9:
            warnings.append(f"Plan cost (${est_cost:.2f}) is approaching the weekly budget (${budget:.2f}).")
            
        # Check allergies
        allergy_violation = False
        for day in plan.get("weekly_plan", []):
            for item in day.get("items", []):
                recipe = item.get("recipe", {})
                tags = [t.lower() for t in recipe.get("allergen_tags", [])]
                for allergy in allergies:
                    if allergy.lower() in tags:
                        allergy_violation = True
                        issues.append(f"Recipe '{recipe.get('title')}' contains allergen: {allergy}.")
                        break
                        
        return {
            "is_valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "metrics": {
                "avg_daily_calories": avg_daily_calories,
                "avg_daily_protein": avg_daily_protein,
                "total_cost": est_cost
            }
        }
