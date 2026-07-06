"""Analytics data models."""

from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class AnalyticsEvent:
    id: str
    user_id: str
    event_type: str
    event_data: dict = field(default_factory=dict)
    created_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "event_type": self.event_type,
            "event_data_json": json.dumps(self.event_data),
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> AnalyticsEvent:
        ed = data.get("event_data_json", "{}")
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            event_type=data["event_type"],
            event_data=json.loads(ed) if isinstance(ed, str) else ed,
            created_at=data.get("created_at", ""),
        )


@dataclass
class AnalyticsSummary:
    """Aggregated analytics for dashboard display."""
    total_conversations: int = 0
    total_goals: int = 0
    completed_goals: int = 0
    active_plans: int = 0
    total_recommendations: int = 0
    accepted_recommendations: int = 0
    engagement_score: float = 0.0
    goal_completion_rate: float = 0.0
    recommendation_acceptance_rate: float = 0.0
    daily_activity: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "total_conversations": self.total_conversations,
            "total_goals": self.total_goals,
            "completed_goals": self.completed_goals,
            "active_plans": self.active_plans,
            "total_recommendations": self.total_recommendations,
            "accepted_recommendations": self.accepted_recommendations,
            "engagement_score": round(self.engagement_score, 2),
            "goal_completion_rate": round(self.goal_completion_rate, 2),
            "recommendation_acceptance_rate": round(self.recommendation_acceptance_rate, 2),
            "daily_activity": self.daily_activity,
        }
