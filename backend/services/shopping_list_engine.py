"""Shopping list generator."""

from __future__ import annotations
from collections import defaultdict


class ShoppingListEngine:
    
    @staticmethod
    def generate_list(weekly_plan: list[dict], pantry_items: list[dict] = None) -> dict:
        """Generates a categorized shopping list."""
        if pantry_items is None:
            pantry_items = []
            
        pantry_names = [p.get("name", "").lower() for p in pantry_items]
        
        categories = defaultdict(list)
        total_cost = 0.0
        
        for day in weekly_plan:
            for item in day.get("items", []):
                recipe = item.get("recipe", {})
                # Add recipe cost to total
                total_cost += recipe.get("estimated_cost", 0) / recipe.get("servings", 1)
                
                for ing in recipe.get("ingredients_json", []):
                    name = ing.get("name", "")
                    
                    # Deduplicate or skip if in pantry
                    if name.lower() in pantry_names:
                        continue
                        
                    # Simple categorization logic
                    cat = "Pantry Items"
                    n = name.lower()
                    if "chicken" in n or "beef" in n or "salmon" in n or "turkey" in n:
                        cat = "Protein"
                    elif "broccoli" in n or "spinach" in n or "pepper" in n or "tomato" in n or "zucchini" in n:
                        cat = "Produce"
                    elif "rice" in n or "quinoa" in n or "pasta" in n:
                        cat = "Grains"
                    elif "yogurt" in n or "milk" in n or "cheese" in n:
                        cat = "Dairy"
                        
                    # Check if already added
                    exists = False
                    for existing in categories[cat]:
                        if existing["name"] == name:
                            existing["quantity"] += ing.get("quantity", 1)
                            exists = True
                            break
                            
                    if not exists:
                        categories[cat].append({
                            "name": name,
                            "quantity": ing.get("quantity", 1),
                            "unit": ing.get("unit", "units")
                        })
                        
        return {
            "categories": dict(categories),
            "estimated_total_cost": round(total_cost, 2)
        }
