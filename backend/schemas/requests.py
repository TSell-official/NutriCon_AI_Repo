"""Pydantic request schemas for all API endpoints."""

from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional


class UserCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: Optional[str] = Field(None, max_length=200)


class ProfileUpdateRequest(BaseModel):
    user_id: str
    phone_number: Optional[str] = None
    age: Optional[int] = Field(None, ge=1, le=150)
    gender: Optional[str] = None
    activity_level: Optional[str] = Field("moderate", pattern="^(sedentary|light|moderate|active|very_active)$")
    health_goals: Optional[list[str]] = None
    dietary_restrictions: Optional[list[str]] = None
    budget: Optional[float] = Field(None, ge=0)
    preferences: Optional[dict] = None


class GoalCreateRequest(BaseModel):
    user_id: str
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = ""
    category: str = "general"
    target_value: Optional[float] = None
    unit: Optional[str] = ""
    deadline: Optional[str] = None
    priority: int = Field(1, ge=1, le=5)


class GoalUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    current_value: Optional[float] = None
    target_value: Optional[float] = None
    status: Optional[str] = Field(None, pattern="^(active|completed|paused|cancelled)$")
    priority: Optional[int] = Field(None, ge=1, le=5)


class PlanGenerateRequest(BaseModel):
    user_id: str
    goal_id: Optional[str] = None
    plan_type: str = Field("daily", pattern="^(daily|weekly)$")
    preferences: Optional[dict] = None


class PlanUpdateRequest(BaseModel):
    title: Optional[str] = None
    items: Optional[list[dict]] = None
    status: Optional[str] = Field(None, pattern="^(active|completed|archived)$")


class ChatRequest(BaseModel):
    user_id: str
    message: str = Field(..., min_length=1, max_length=5000)
    session_id: Optional[str] = None
    image_url: Optional[str] = None
