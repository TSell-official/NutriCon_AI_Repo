"""Memory data models."""

from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class Memory:
    id: str
    user_id: str
    memory_type: str  # short_term, long_term, profile
    category: str
    content: str
    metadata_json: dict = field(default_factory=dict)
    importance: float = 0.5
    created_at: str = ""
    expires_at: str | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "memory_type": self.memory_type,
            "category": self.category,
            "content": self.content,
            "metadata_json": json.dumps(self.metadata_json) if isinstance(self.metadata_json, dict) else self.metadata_json,
            "importance": self.importance,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Memory:
        md = data.get("metadata_json", "{}")
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            memory_type=data["memory_type"],
            category=data["category"],
            content=data["content"],
            metadata_json=json.loads(md) if isinstance(md, str) else md,
            importance=data.get("importance", 0.5),
            created_at=data.get("created_at", ""),
            expires_at=data.get("expires_at"),
        )


@dataclass
class ShortTermContext:
    """Aggregated short-term context for a user session."""
    recent_messages: list[dict] = field(default_factory=list)
    active_goals: list[dict] = field(default_factory=list)
    current_plans: list[dict] = field(default_factory=list)

    def to_prompt_text(self) -> str:
        parts = []
        if self.active_goals:
            goals_str = "; ".join(g.get("title", "") for g in self.active_goals[:5])
            parts.append(f"Active goals: {goals_str}")
        if self.current_plans:
            plans_str = "; ".join(p.get("title", "") for p in self.current_plans[:3])
            parts.append(f"Current plans: {plans_str}")
        if self.recent_messages:
            parts.append(f"Recent conversation: {len(self.recent_messages)} messages")
        return "\n".join(parts) if parts else "No recent context."


@dataclass
class LongTermContext:
    """Aggregated long-term memory context."""
    preferences: list[dict] = field(default_factory=list)
    dislikes: list[dict] = field(default_factory=list)
    constraints: list[dict] = field(default_factory=list)
    patterns: list[dict] = field(default_factory=list)

    def to_prompt_text(self) -> str:
        parts = []
        if self.preferences:
            prefs = "; ".join(p.get("content", "") for p in self.preferences[:10])
            parts.append(f"User preferences: {prefs}")
        if self.dislikes:
            dis = "; ".join(d.get("content", "") for d in self.dislikes[:5])
            parts.append(f"User dislikes: {dis}")
        if self.constraints:
            cons = "; ".join(c.get("content", "") for c in self.constraints[:5])
            parts.append(f"Constraints: {cons}")
        return "\n".join(parts) if parts else "No long-term preferences recorded."


@dataclass
class UserProfileContext:
    """User profile context for personalization."""
    profile: dict = field(default_factory=dict)

    def to_prompt_text(self) -> str:
        if not self.profile:
            return "No profile information available."
        parts = []
        if self.profile.get("age"):
            parts.append(f"Age: {self.profile['age']}")
        if self.profile.get("gender"):
            parts.append(f"Gender: {self.profile['gender']}")
        if self.profile.get("activity_level"):
            parts.append(f"Activity level: {self.profile['activity_level']}")
        if self.profile.get("health_goals"):
            goals = self.profile["health_goals"]
            if isinstance(goals, str):
                import json as _json
                goals = _json.loads(goals)
            if goals:
                parts.append(f"Health goals: {', '.join(goals)}")
        if self.profile.get("dietary_restrictions"):
            dr = self.profile["dietary_restrictions"]
            if isinstance(dr, str):
                import json as _json
                dr = _json.loads(dr)
            if dr:
                parts.append(f"Dietary restrictions: {', '.join(dr)}")
        if self.profile.get("budget"):
            parts.append(f"Budget: ${self.profile['budget']}")
        return "\n".join(parts) if parts else "No profile details."
