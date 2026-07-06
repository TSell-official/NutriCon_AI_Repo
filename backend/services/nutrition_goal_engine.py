"""Calculates optimal targets for different nutrition goals."""

from __future__ import annotations
from services.nutrition_engine import NutritionEngine


class NutritionGoalEngine:
    """Generates daily targets based on goals."""

    @staticmethod
    def generate_targets(
        goal: str, 
        weight_kg: float, 
        height_cm: float, 
        age: int, 
        gender: str, 
        activity_level: str
    ) -> dict:
        """Calculate macro targets based on the specific goal."""
        bmr = NutritionEngine.calculate_bmr(weight_kg, height_cm, age, gender)
        tdee = NutritionEngine.calculate_tdee(bmr, activity_level)
        
        target_cals = tdee
        protein_mult = 1.6  # Default g per kg
        fat_pct = 0.30      # Default 30% of calories from fat
        
        goal_norm = goal.lower()
        if "fat loss" in goal_norm or "weight loss" in goal_norm:
            target_cals = tdee - 500  # 500 calorie deficit
            protein_mult = 2.0        # Higher protein to preserve muscle
        elif "muscle gain" in goal_norm or "bulk" in goal_norm:
            target_cals = tdee + 300  # 300 calorie surplus
            protein_mult = 2.2
        elif "keto" in goal_norm:
            fat_pct = 0.70            # 70% fat
            protein_mult = 1.2
            
        protein_g = weight_kg * protein_mult
        fat_g = (target_cals * fat_pct) / 9
        
        # Remainder is carbs
        carbs_cals = target_cals - (protein_g * 4) - (fat_g * 9)
        carbs_g = max(0, carbs_cals / 4)
        
        if "keto" in goal_norm:
            carbs_g = 30  # Hard limit for keto
            protein_g = (target_cals - (fat_g * 9) - (carbs_g * 4)) / 4
            
        # Water intake estimate in ml (approx 35ml per kg)
        water_ml = weight_kg * 35

        return {
            "calories": int(target_cals),
            "protein": int(protein_g),
            "carbs": int(carbs_g),
            "fat": int(fat_g),
            "water_ml": int(water_ml)
        }
