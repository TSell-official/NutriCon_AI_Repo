"""Pantry Item data model."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class PantryItem:
    id: str
    user_id: str
    name: str
    quantity: float | None = None
    unit: str | None = None
    category: str | None = None
    expiration_date: str | None = None
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "quantity": self.quantity,
            "unit": self.unit,
            "category": self.category,
            "expiration_date": self.expiration_date,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> PantryItem:
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            name=data["name"],
            quantity=data.get("quantity"),
            unit=data.get("unit"),
            category=data.get("category"),
            expiration_date=data.get("expiration_date"),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )
