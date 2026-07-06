"""Adaptive coaching engine."""

from __future__ import annotations


class CoachingEngine:
    
    @staticmethod
    def extract_feedback_and_adapt(user_id: str, message: str, current_profile: dict) -> dict:
        """Analyze user feedback and update profile/preferences."""
        msg_lower = message.lower()
        updates = {}
        
        # Adaptive budgeting
        if "spent too much" in msg_lower or "too expensive" in msg_lower:
            # Lower the budget slightly
            current_budget = current_profile.get("budget") or 100.0
            updates["budget"] = max(20.0, current_budget * 0.9)
            
        # Meal prep preferences
        if "too much cooking" in msg_lower or "too long" in msg_lower:
            updates["cooking_skill"] = "beginner"
            updates["meal_prep_preference"] = "high" # Wants easy meals
            
        if "skipped breakfast" in msg_lower:
            # Note for future planning
            prefs = current_profile.get("preferences_json", {})
            prefs["skip_breakfast"] = True
            updates["preferences_json"] = prefs
            
        return updates
