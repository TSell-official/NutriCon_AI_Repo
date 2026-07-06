"""Pantry inventory and utilization engine."""

from __future__ import annotations


class PantryEngine:
    
    @staticmethod
    def calculate_utilization_score(pantry_items: list[dict], weekly_plan: list[dict]) -> float:
        """Calculate what percentage of the pantry is utilized in the plan."""
        if not pantry_items:
            return 0.0
            
        used_pantry_ids = set()
        for day in weekly_plan:
            for item in day.get("items", []):
                recipe = item.get("recipe", {})
                for ing in recipe.get("ingredients_json", []):
                    # Simple name matching logic for utilization
                    name = ing.get("name", "").lower()
                    for p in pantry_items:
                        if name in p.get("name", "").lower() or p.get("name", "").lower() in name:
                            used_pantry_ids.add(p.get("id"))
                            
        return (len(used_pantry_ids) / len(pantry_items)) * 100.0

    @staticmethod
    def estimate_savings(pantry_items: list[dict], weekly_plan: list[dict]) -> float:
        """Estimate dollars saved by using pantry items."""
        # For demo purposes, assume each reused pantry item saves $2.50
        score = PantryEngine.calculate_utilization_score(pantry_items, weekly_plan)
        items_used = (score / 100.0) * len(pantry_items)
        return items_used * 2.50
