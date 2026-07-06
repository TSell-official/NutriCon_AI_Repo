"""Recommendation data model."""

from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class Recommendation:
    id: str
    user_id: str
    category: str
    title: str
    description: str = ""
    reasoning: str = ""
    confidence: float = 0.5
    score: float = 0.0
    alternatives: list[dict] = field(default_factory=list)
    tradeoffs: list[dict] = field(default_factory=list)
    status: str = "pending"
    created_at: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "reasoning": self.reasoning,
            "confidence": self.confidence,
            "score": self.score,
            "alternatives_json": json.dumps(self.alternatives),
            "tradeoffs_json": json.dumps(self.tradeoffs),
            "status": self.status,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Recommendation:
        alt = data.get("alternatives_json", "[]")
        trd = data.get("tradeoffs_json", "[]")
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            category=data.get("category", "general"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            reasoning=data.get("reasoning", ""),
            confidence=data.get("confidence", 0.5),
            score=data.get("score", 0.0),
            alternatives=json.loads(alt) if isinstance(alt, str) else alt,
            tradeoffs=json.loads(trd) if isinstance(trd, str) else trd,
            status=data.get("status", "pending"),
            created_at=data.get("created_at", ""),
        )

    def to_response_dict(self) -> dict:
        """Format for API response (human-friendly)."""
        return {
            "id": self.id,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "reasoning": self.reasoning,
            "confidence": round(self.confidence, 2),
            "score": round(self.score, 2),
            "alternatives": self.alternatives,
            "tradeoffs": self.tradeoffs,
            "status": self.status,
            "created_at": self.created_at,
        }
