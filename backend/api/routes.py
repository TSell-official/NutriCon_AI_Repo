"""All REST API endpoints."""

from __future__ import annotations
from fastapi import APIRouter, HTTPException, Request
from schemas.requests import (
    UserCreateRequest, ProfileUpdateRequest, GoalCreateRequest,
    GoalUpdateRequest, PlanGenerateRequest, PlanUpdateRequest, ChatRequest,
)
from schemas.responses import (
    UserResponse, ProfileResponse, GoalResponse, PlanResponse,
    ChatResponse, AnalyticsResponse, HistoryResponse, HealthResponse,
    RecommendationResponse, MessageResponse,
)
from repositories.user_repository import UserRepository, ProfileRepository
from repositories.plan_repository import GoalRepository, PlanRepository
from repositories.analytics_repository import AnalyticsRepository, MessageRepository
from repositories.recommendation_repository import RecommendationRepository
from repositories.pantry_repository import PantryRepository
from repositories.shopping_list_repository import ShoppingListRepository
from api.dependencies import get_orchestrator
import json
import os
from fastapi.responses import FileResponse, StreamingResponse
from services.pdf_generator import PDFGenerator

router = APIRouter(prefix="/api")

user_repo = UserRepository()
profile_repo = ProfileRepository()
goal_repo = GoalRepository()
plan_repo = PlanRepository()
analytics_repo = AnalyticsRepository()
message_repo = MessageRepository()
rec_repo = RecommendationRepository()
pantry_repo = PantryRepository()
shopping_repo = ShoppingListRepository()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", version="1.0.0", database="connected")


@router.post("/user/create", response_model=UserResponse)
async def create_user(req: UserCreateRequest):
    user = await user_repo.create_user(name=req.name, email=req.email)
    return UserResponse(**user)


@router.post("/profile/update")
async def update_profile(req: ProfileUpdateRequest):
    # Ensure user exists
    user = await user_repo.find_by_id(req.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    profile = await profile_repo.upsert_profile(req.user_id, req.model_dump(exclude_none=True))

    def parse_json(val, default):
        if isinstance(val, str):
            try: return json.loads(val)
            except: return default
        return val if val is not None else default

    return {
        "id": profile["id"],
        "user_id": profile["user_id"],
        "age": profile.get("age"),
        "gender": profile.get("gender"),
        "height": profile.get("height"),
        "weight": profile.get("weight"),
        "goal_weight": profile.get("goal_weight"),
        "activity_level": profile.get("activity_level", "moderate"),
        "health_goals": parse_json(profile.get("health_goals"), []),
        "diet_type": profile.get("diet_type", "general"),
        "food_allergies": parse_json(profile.get("food_allergies"), []),
        "food_sensitivities": parse_json(profile.get("food_sensitivities"), []),
        "medical_dietary_restrictions": parse_json(profile.get("medical_dietary_restrictions"), []),
        "budget": profile.get("budget"),
        "cooking_skill": profile.get("cooking_skill", "intermediate"),
        "meal_prep_preference": profile.get("meal_prep_preference", "moderate"),
        "favorite_foods": parse_json(profile.get("favorite_foods"), []),
        "disliked_foods": parse_json(profile.get("disliked_foods"), []),
        "target_calories": profile.get("target_calories"),
        "target_protein": profile.get("target_protein"),
        "target_carbs": profile.get("target_carbs"),
        "target_fats": profile.get("target_fats"),
        "preferences": parse_json(profile.get("preferences_json"), {}),
    }


@router.post("/goal/create", response_model=GoalResponse)
async def create_goal(req: GoalCreateRequest):
    goal = await goal_repo.create_goal(req.user_id, req.model_dump())
    return GoalResponse(**goal, progress=0.0)


@router.get("/goals/{user_id}")
async def get_goals(user_id: str):
    goals = await goal_repo.get_active_goals(user_id)
    result = []
    for g in goals:
        target = g.get("target_value") or 0
        current = g.get("current_value", 0)
        progress = min(current / target * 100, 100) if target > 0 else 0
        result.append({**g, "progress": round(progress, 1)})
    return result


@router.post("/plan/generate")
async def generate_plan(req: PlanGenerateRequest):
    from services.meal_planning_engine import MealPlanningEngine
    from services.shopping_list_engine import ShoppingListEngine
    
    planner = MealPlanningEngine()
    profile = await profile_repo.get_profile(req.user_id)
    if not profile:
        raise HTTPException(status_code=400, detail="Profile required for planning")
        
    pantry = await pantry_repo.get_inventory(req.user_id)
    
    target_cals = profile.get("target_calories") or 2000
    budget = profile.get("budget") or 150.0
    diet_type = profile.get("diet_type") or "general"
    allergies = json.loads(profile.get("food_allergies", "[]")) if isinstance(profile.get("food_allergies"), str) else profile.get("food_allergies", [])
    dr = json.loads(profile.get("medical_dietary_restrictions", "[]")) if isinstance(profile.get("medical_dietary_restrictions"), str) else profile.get("medical_dietary_restrictions", [])
    
    # Generate 7-day nutrition plan
    plan_data = planner.generate_7_day_plan(
        target_calories=target_cals,
        target_macros={"protein": profile.get("target_protein") or 100},
        budget=budget,
        diet_type=diet_type,
        dietary_restrictions=dr,
        allergies=allergies,
        pantry_items=[p.to_dict() for p in pantry]
    )

    stored = await plan_repo.create_plan(req.user_id, plan_data)
    
    # Auto-generate shopping list based on the new plan
    shopping_data = ShoppingListEngine.generate_list(plan_data["weekly_plan"], [p.to_dict() for p in pantry])
    await shopping_repo.create_list(req.user_id, stored["id"], shopping_data)

    return stored


@router.get("/plans/{user_id}")
async def get_plans(user_id: str):
    plans = await plan_repo.get_active_plans(user_id)
    result = []
    for p in plans:
        items_raw = p.get("items_json", "[]")
        items = json.loads(items_raw) if isinstance(items_raw, str) else items_raw
        result.append({**p, "weekly_plan": items})
    return result


@router.get("/pantry/{user_id}")
async def get_pantry(user_id: str):
    items = await pantry_repo.get_inventory(user_id)
    return [item.to_dict() for item in items]
    
@router.post("/pantry/{user_id}")
async def add_pantry_item(user_id: str, item: dict):
    new_item = await pantry_repo.add_item(user_id, item)
    return new_item.to_dict()


@router.get("/shopping-list/{user_id}")
async def get_shopping_list(user_id: str):
    shop_list = await shopping_repo.get_latest_list(user_id)
    if not shop_list:
        return {"categories": {}, "estimated_total_cost": 0.0}
    return shop_list.to_dict()


@router.post("/chat")
async def chat(req: ChatRequest):
    orchestrator = get_orchestrator()
    return StreamingResponse(
        orchestrator.process_message_stream(
            user_id=req.user_id,
            message=req.message,
            session_id=req.session_id,
            image_url=req.image_url,
        ),
        media_type="text/event-stream"
    )


@router.get("/analytics/{user_id}")
async def get_analytics(user_id: str):
    summary = await analytics_repo.get_summary(user_id)
    # Add dummy/calculated nutrition scores for now
    return {
        **summary,
        "reuse_score": 85.0,
        "waste_reduction": 92.0,
        "goal_compliance": 88.0,
        "nutrition_quality": 95.0
    }


@router.get("/history/{user_id}", response_model=HistoryResponse)
async def get_history(user_id: str):
    messages = await message_repo.get_recent_messages(user_id, limit=200)
    return HistoryResponse(
        messages=[
            MessageResponse(
                id=m["id"], 
                role=m["role"], 
                content=m["content"], 
                intent=m.get("intent"), 
                created_at=m.get("created_at", ""),
                session_id=m.get("session_id", "")
            )
            for m in reversed(messages)
        ],
        total=len(messages),
    )


@router.delete("/messages/{msg_id}")
async def delete_message(msg_id: str):
    success = await message_repo.delete(msg_id)
    if not success:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"status": "deleted"}


@router.get("/export/pdf/plan/{user_id}")
async def export_plan_pdf(user_id: str):
    plans = await plan_repo.get_active_plans(user_id)
    if not plans:
        raise HTTPException(status_code=404, detail="No active plan found")
    plan = plans[0]
    os.makedirs("/tmp", exist_ok=True)
    filename = f"/tmp/plan_{user_id}.pdf"
    PDFGenerator.generate_plan_pdf(plan, filename)
    return FileResponse(filename, media_type="application/pdf", filename="NutriCon_Plan.pdf")


@router.get("/export/pdf/pantry/{user_id}")
async def export_pantry_pdf(user_id: str):
    items = await pantry_repo.get_inventory(user_id)
    os.makedirs("/tmp", exist_ok=True)
    filename = f"/tmp/pantry_{user_id}.pdf"
    PDFGenerator.generate_pantry_pdf([i.to_dict() for i in items], filename)
    return FileResponse(filename, media_type="application/pdf", filename="NutriCon_Pantry.pdf")

@router.post("/sms/webhook")
async def sms_webhook(request: Request):
    from fastapi import Response
    from twilio.twiml.messaging_response import MessagingResponse
    
    form_data = await request.form()
    sender_phone = form_data.get("From")
    body = form_data.get("Body")
    
    # Ideally, match sender_phone to a user in the database.
    # For prototype, we'll just use a generic 'sms_user' if we don't have a lookup.
    user_id = "sms_user" 
    
    if body:
        orchestrator = get_orchestrator()
        result = await orchestrator.process_message(
            user_id=user_id,
            message=body,
            session_id=None,
            image_url=None,
        )
        reply_message = result["message"]
    else:
        reply_message = "Sorry, I didn't catch that."
        
    twiml_resp = MessagingResponse()
    twiml_resp.message(reply_message)
    return Response(content=str(twiml_resp), media_type="application/xml")
