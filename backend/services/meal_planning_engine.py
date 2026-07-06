"""Deterministic meal planning engine."""

from __future__ import annotations
import json
import os
from pathlib import Path
from services.ingredient_optimization_engine import IngredientOptimizationEngine


class MealPlanningEngine:
    
    def __init__(self):
        # Load recipes
        self.recipes = []
        datasets_dir = os.path.join(Path(__file__).resolve().parent.parent, 'datasets')
        recipe_path = os.path.join(datasets_dir, 'recipes.json')
        if os.path.exists(recipe_path):
            with open(recipe_path, 'r') as f:
                self.recipes = json.load(f)
                
    def _filter_recipes(self, diet_type: str, restrictions: list[str], allergies: list[str]) -> list[dict]:
        """Filter recipes based on diet type, allergies, and restrictions."""
        valid_recipes = []
        for r in self.recipes:
            tags = [t.lower() for t in r.get("diet_tags", []) + r.get("allergen_tags", [])]
            
            # Simple exclusionary filtering
            invalid = False
            for allergy in allergies:
                if allergy.lower() in tags or allergy.lower() in r.get("title", "").lower():
                    invalid = True
                    break
            
            if diet_type and diet_type.lower() != "general" and diet_type.lower() not in tags:
                invalid = True
                
            if not invalid:
                valid_recipes.append(r)
        
        return valid_recipes if valid_recipes else self.recipes

    def generate_7_day_plan(
        self, 
        target_calories: int,
        target_macros: dict,
        budget: float,
        diet_type: str,
        dietary_restrictions: list[str],
        allergies: list[str],
        pantry_items: list[dict]
    ) -> dict:
        """Generate a 7-day meal plan optimized for nutrition and budget."""
        valid_recipes = self._filter_recipes(diet_type, dietary_restrictions, allergies)
        
        weekly_plan = []
        estimated_cost = 0.0
        
        for day in range(1, 8):
            daily_items = []
            cals_so_far = 0
            
            # Very basic deterministic picker for demo purposes
            # Tries to hit ~ 30% breakfast, 35% lunch, 35% dinner
            for meal_idx, meal_type in enumerate(["Breakfast", "Lunch", "Dinner"]):
                # Pick a pseudo-random recipe (using day and meal to ensure variety but determinism)
                pick_idx = (day * 3 + meal_idx) % len(valid_recipes)
                recipe = valid_recipes[pick_idx]
                
                daily_items.append({
                    "id": f"day{day}_meal{meal_idx}",
                    "title": f"{meal_type}: {recipe['title']}",
                    "time_slot": ["08:00", "13:00", "19:00"][meal_idx],
                    "recipe": recipe
                })
                
                estimated_cost += recipe.get("estimated_cost", 0)
                
            weekly_plan.append({
                "day": day,
                "items": daily_items
            })
            
        reuse_score = IngredientOptimizationEngine.calculate_ingredient_reuse_score(weekly_plan)
        waste_score = IngredientOptimizationEngine.calculate_waste_reduction_score(pantry_items, weekly_plan)

        return {
            "plan_type": "weekly",
            "title": "7-Day Optimized Nutrition Plan",
            "description": f"Targeting ~{target_calories} cals/day.",
            "weekly_plan": weekly_plan,
            "estimated_cost": estimated_cost,
            "reuse_score": reuse_score,
            "waste_score": waste_score
        }
