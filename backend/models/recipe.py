"""Recipe data model."""

from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class Recipe:
    id: str
    title: str
    description: str | None = None
    ingredients_json: list[dict] = field(default_factory=list)
    servings: int = 1
    calories: int | None = None
    protein: int | None = None
    carbs: int | None = None
    fat: int | None = None
    prep_time: int | None = None
    cook_time: int | None = None
    difficulty: str = "medium"
    diet_tags: list[str] = field(default_factory=list)
    allergen_tags: list[str] = field(default_factory=list)
    estimated_cost: float | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "ingredients_json": json.dumps(self.ingredients_json) if isinstance(self.ingredients_json, list) else self.ingredients_json,
            "servings": self.servings,
            "calories": self.calories,
            "protein": self.protein,
            "carbs": self.carbs,
            "fat": self.fat,
            "prep_time": self.prep_time,
            "cook_time": self.cook_time,
            "difficulty": self.difficulty,
            "diet_tags": json.dumps(self.diet_tags) if isinstance(self.diet_tags, list) else self.diet_tags,
            "allergen_tags": json.dumps(self.allergen_tags) if isinstance(self.allergen_tags, list) else self.allergen_tags,
            "estimated_cost": self.estimated_cost,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Recipe:
        def load_json(field_data):
            if isinstance(field_data, str):
                try:
                    return json.loads(field_data)
                except Exception:
                    return []
            return field_data if field_data is not None else []

        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description"),
            ingredients_json=load_json(data.get("ingredients_json", "[]")),
            servings=data.get("servings", 1),
            calories=data.get("calories"),
            protein=data.get("protein"),
            carbs=data.get("carbs"),
            fat=data.get("fat"),
            prep_time=data.get("prep_time"),
            cook_time=data.get("cook_time"),
            difficulty=data.get("difficulty", "medium"),
            diet_tags=load_json(data.get("diet_tags", "[]")),
            allergen_tags=load_json(data.get("allergen_tags", "[]")),
            estimated_cost=data.get("estimated_cost"),
        )
