"""Plan data models."""

from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class PlanItem:
    """A single item within a plan."""
    id: str
    title: str
    description: str = ""
    time_slot: str = ""  # e.g., "08:00", "morning"
    duration_minutes: int = 30
    category: str = "general"
    completed: bool = False
    order: int = 0
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "time_slot": self.time_slot,
            "duration_minutes": self.duration_minutes,
            "category": self.category,
            "completed": self.completed,
            "order": self.order,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> PlanItem:
        return cls(
            id=data.get("id", ""),
            title=data.get("title", ""),
            description=data.get("description", ""),
            time_slot=data.get("time_slot", ""),
            duration_minutes=data.get("duration_minutes", 30),
            category=data.get("category", "general"),
            completed=data.get("completed", False),
            order=data.get("order", 0),
            metadata=data.get("metadata", {}),
        )


@dataclass
class Plan:
    id: str
    user_id: str
    plan_type: str = "daily"  # daily or weekly
    title: str = ""
    description: str = ""
    goal_id: str | None = None
    items: list[PlanItem] = field(default_factory=list)
    score: float = 0.0
    status: str = "active"
    version: int = 1
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "goal_id": self.goal_id,
            "plan_type": self.plan_type,
            "title": self.title,
            "description": self.description,
            "items_json": json.dumps([i.to_dict() for i in self.items]),
            "score": self.score,
            "status": self.status,
            "version": self.version,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Plan:
        items_raw = data.get("items_json", "[]")
        if isinstance(items_raw, str):
            items_raw = json.loads(items_raw)
        items = [PlanItem.from_dict(i) for i in items_raw]
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            goal_id=data.get("goal_id"),
            plan_type=data.get("plan_type", "daily"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            items=items,
            score=data.get("score", 0.0),
            status=data.get("status", "active"),
            version=data.get("version", 1),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )

    @property
    def completion_rate(self) -> float:
        if not self.items:
            return 0.0
        done = sum(1 for i in self.items if i.completed)
        return done / len(self.items)


@dataclass
class Goal:
    id: str
    user_id: str
    title: str
    description: str = ""
    category: str = "general"
    target_value: float | None = None
    current_value: float = 0
    unit: str = ""
    deadline: str | None = None
    status: str = "active"
    priority: int = 1
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "target_value": self.target_value,
            "current_value": self.current_value,
            "unit": self.unit,
            "deadline": self.deadline,
            "status": self.status,
            "priority": self.priority,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Goal:
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            title=data["title"],
            description=data.get("description", ""),
            category=data.get("category", "general"),
            target_value=data.get("target_value"),
            current_value=data.get("current_value", 0),
            unit=data.get("unit", ""),
            deadline=data.get("deadline"),
            status=data.get("status", "active"),
            priority=data.get("priority", 1),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )

    @property
    def progress(self) -> float:
        if not self.target_value or self.target_value == 0:
            return 0.0
        return min(self.current_value / self.target_value, 1.0)
