"""Logic to calculate Ingredient Reuse Score and Food Waste Reduction Score."""

from __future__ import annotations
from collections import defaultdict


class IngredientOptimizationEngine:
    
    @staticmethod
    def calculate_ingredient_reuse_score(weekly_plan: list[dict]) -> float:
        """Calculate how well ingredients are reused across the week. 0-100."""
        ingredient_counts = defaultdict(int)
        total_ingredients_used = 0
        
        for day in weekly_plan:
            for item in day.get("items", []):
                recipe = item.get("recipe", {})
                for ing in recipe.get("ingredients_json", []):
                    name = ing.get("name", "").lower()
                    if name:
                        ingredient_counts[name] += 1
                        total_ingredients_used += 1
                        
        if total_ingredients_used == 0:
            return 0.0
            
        # High score if many ingredients are used > 1 time
        reused_count = sum(1 for count in ingredient_counts.values() if count > 1)
        unique_ingredients = len(ingredient_counts)
        
        # Ratio of reused ingredients to total unique ingredients
        if unique_ingredients == 0:
            return 0.0
            
        score = (reused_count / unique_ingredients) * 100.0
        # Boost score slightly to make it feel achievable (cap at 100)
        return min(100.0, score * 1.5)

    @staticmethod
    def calculate_waste_reduction_score(pantry_items: list[dict], weekly_plan: list[dict]) -> float:
        """Calculate how well the plan utilizes expiring pantry items."""
        # This compares the ingredients used in the plan against the pantry
        used_names = set()
        for day in weekly_plan:
            for item in day.get("items", []):
                recipe = item.get("recipe", {})
                for ing in recipe.get("ingredients_json", []):
                    name = ing.get("name", "").lower()
                    if name:
                        used_names.add(name)
                        
        if not pantry_items:
            return 100.0  # No pantry items to waste
            
        pantry_used = 0
        for item in pantry_items:
            name = item.get("name", "").lower()
            if any(name in un or un in name for un in used_names):
                pantry_used += 1
                
        return (pantry_used / len(pantry_items)) * 100.0
