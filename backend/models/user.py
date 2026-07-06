"""User and Profile data models."""

from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class User:
    id: str
    name: str
    email: str | None = None
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> User:
        return cls(
            id=data["id"],
            name=data["name"],
            email=data.get("email"),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class Profile:
    id: str
    user_id: str
    age: int | None = None
    gender: str | None = None
    height: float | None = None
    weight: float | None = None
    goal_weight: float | None = None
    activity_level: str = "moderate"
    health_goals: list[str] = field(default_factory=list)
    diet_type: str = "general"
    food_allergies: list[str] = field(default_factory=list)
    food_sensitivities: list[str] = field(default_factory=list)
    medical_dietary_restrictions: list[str] = field(default_factory=list)
    budget: float | None = None
    cooking_skill: str = "intermediate"
    meal_prep_preference: str = "moderate"
    favorite_foods: list[str] = field(default_factory=list)
    disliked_foods: list[str] = field(default_factory=list)
    target_calories: int | None = None
    target_protein: int | None = None
    target_carbs: int | None = None
    target_fats: int | None = None
    preferences_json: dict = field(default_factory=dict)
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        import json
        return {
            "id": self.id,
            "user_id": self.user_id,
            "age": self.age,
            "gender": self.gender,
            "height": self.height,
            "weight": self.weight,
            "goal_weight": self.goal_weight,
            "activity_level": self.activity_level,
            "health_goals": json.dumps(self.health_goals) if isinstance(self.health_goals, list) else self.health_goals,
            "diet_type": self.diet_type,
            "food_allergies": json.dumps(self.food_allergies) if isinstance(self.food_allergies, list) else self.food_allergies,
            "food_sensitivities": json.dumps(self.food_sensitivities) if isinstance(self.food_sensitivities, list) else self.food_sensitivities,
            "medical_dietary_restrictions": json.dumps(self.medical_dietary_restrictions) if isinstance(self.medical_dietary_restrictions, list) else self.medical_dietary_restrictions,
            "budget": self.budget,
            "cooking_skill": self.cooking_skill,
            "meal_prep_preference": self.meal_prep_preference,
            "favorite_foods": json.dumps(self.favorite_foods) if isinstance(self.favorite_foods, list) else self.favorite_foods,
            "disliked_foods": json.dumps(self.disliked_foods) if isinstance(self.disliked_foods, list) else self.disliked_foods,
            "target_calories": self.target_calories,
            "target_protein": self.target_protein,
            "target_carbs": self.target_carbs,
            "target_fats": self.target_fats,
            "preferences_json": json.dumps(self.preferences_json) if isinstance(self.preferences_json, dict) else self.preferences_json,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Profile:
        import json
        def load_json(field_data):
            if isinstance(field_data, str):
                try:
                    return json.loads(field_data)
                except Exception:
                    return []
            return field_data if field_data is not None else []
            
        def load_json_dict(field_data):
            if isinstance(field_data, str):
                try:
                    return json.loads(field_data)
                except Exception:
                    return {}
            return field_data if field_data is not None else {}

        return cls(
            id=data["id"],
            user_id=data["user_id"],
            age=data.get("age"),
            gender=data.get("gender"),
            height=data.get("height"),
            weight=data.get("weight"),
            goal_weight=data.get("goal_weight"),
            activity_level=data.get("activity_level", "moderate"),
            health_goals=load_json(data.get("health_goals")),
            diet_type=data.get("diet_type", "general"),
            food_allergies=load_json(data.get("food_allergies")),
            food_sensitivities=load_json(data.get("food_sensitivities")),
            medical_dietary_restrictions=load_json(data.get("medical_dietary_restrictions")),
            budget=data.get("budget"),
            cooking_skill=data.get("cooking_skill", "intermediate"),
            meal_prep_preference=data.get("meal_prep_preference", "moderate"),
            favorite_foods=load_json(data.get("favorite_foods")),
            disliked_foods=load_json(data.get("disliked_foods")),
            target_calories=data.get("target_calories"),
            target_protein=data.get("target_protein"),
            target_carbs=data.get("target_carbs"),
            target_fats=data.get("target_fats"),
            preferences_json=load_json_dict(data.get("preferences_json")),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )
