"""Pydantic response schemas for all API endpoints."""

from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, Any


class UserResponse(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    created_at: str = ""


class ProfileResponse(BaseModel):
    id: str
    user_id: str
    phone_number: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    activity_level: str = "moderate"
    health_goals: list[str] = []
    dietary_restrictions: list[str] = []
    budget: Optional[float] = None
    preferences: dict = {}


class GoalResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: str = ""
    category: str = "general"
    target_value: Optional[float] = None
    current_value: float = 0
    unit: str = ""
    deadline: Optional[str] = None
    status: str = "active"
    priority: int = 1
    progress: float = 0.0
    created_at: str = ""


class PlanItemResponse(BaseModel):
    id: str
    title: str
    description: str = ""
    time_slot: str = ""
    duration_minutes: int = 30
    category: str = "general"
    completed: bool = False
    order: int = 0


class PlanResponse(BaseModel):
    id: str
    user_id: str
    goal_id: Optional[str] = None
    plan_type: str = "daily"
    title: str
    description: str = ""
    items: list[PlanItemResponse] = []
    score: float = 0.0
    status: str = "active"
    version: int = 1
    completion_rate: float = 0.0
    created_at: str = ""


class RecommendationResponse(BaseModel):
    id: str
    category: str
    title: str
    description: str = ""
    reasoning: str = ""
    confidence: float = 0.5
    score: float = 0.0
    alternatives: list[dict] = []
    tradeoffs: list[dict] = []
    status: str = "pending"
    created_at: str = ""


class ChatResponse(BaseModel):
    message: str
    session_id: str
    intent: str = ""
    recommendations: list[RecommendationResponse] = []
    context_used: bool = False


class AnalyticsResponse(BaseModel):
    total_conversations: int = 0
    total_goals: int = 0
    completed_goals: int = 0
    active_plans: int = 0
    total_recommendations: int = 0
    accepted_recommendations: int = 0
    engagement_score: float = 0.0
    goal_completion_rate: float = 0.0
    recommendation_acceptance_rate: float = 0.0
    daily_activity: list[dict] = []


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    intent: Optional[str] = None
    created_at: str = ""
    session_id: str = ""


class HistoryResponse(BaseModel):
    messages: list[MessageResponse] = []
    total: int = 0


class HealthResponse(BaseModel):
    status: str = "healthy"
    version: str = "1.0.0"
    database: str = "connected"


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
