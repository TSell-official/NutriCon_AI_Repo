"""Shopping List data model."""

from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class ShoppingList:
    id: str
    user_id: str
    plan_id: str | None = None
    items_json: list[dict] = field(default_factory=list)
    estimated_total_cost: float | None = None
    status: str = "active"
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "plan_id": self.plan_id,
            "items_json": json.dumps(self.items_json) if isinstance(self.items_json, list) else self.items_json,
            "estimated_total_cost": self.estimated_total_cost,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> ShoppingList:
        items = data.get("items_json", "[]")
        if isinstance(items, str):
            try:
                items = json.loads(items)
            except Exception:
                items = []

        return cls(
            id=data["id"],
            user_id=data["user_id"],
            plan_id=data.get("plan_id"),
            items_json=items,
            estimated_total_cost=data.get("estimated_total_cost"),
            status=data.get("status", "active"),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )
