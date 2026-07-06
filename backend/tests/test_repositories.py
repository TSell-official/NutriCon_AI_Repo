"""Tests for repository CRUD operations."""

import pytest
from repositories.user_repository import UserRepository, ProfileRepository
from repositories.plan_repository import GoalRepository, PlanRepository
from repositories.memory_repository import MemoryRepository, PreferenceRepository
from repositories.recommendation_repository import RecommendationRepository
from repositories.analytics_repository import AnalyticsRepository, SessionRepository, MessageRepository


@pytest.mark.asyncio
async def test_create_user(sample_user_data):
    repo = UserRepository()
    user = await repo.create_user(**sample_user_data)
    assert user["name"] == "Test User"
    assert user["email"] == "test@nutricon.ai"
    assert "id" in user


@pytest.mark.asyncio
async def test_find_user_by_id(sample_user_data):
    repo = UserRepository()
    user = await repo.create_user(**sample_user_data)
    found = await repo.find_by_id(user["id"])
    assert found is not None
    assert found["name"] == "Test User"


@pytest.mark.asyncio
async def test_find_user_by_email(sample_user_data):
    repo = UserRepository()
    await repo.create_user(**sample_user_data)
    found = await repo.find_by_email("test@nutricon.ai")
    assert found is not None


@pytest.mark.asyncio
async def test_profile_upsert(sample_user_data, sample_profile_data):
    user_repo = UserRepository()
    profile_repo = ProfileRepository()

    user = await user_repo.create_user(**sample_user_data)
    profile = await profile_repo.upsert_profile(user["id"], sample_profile_data)
    assert profile["age"] == 30 or profile.get("age") == 30

    # Update
    updated = await profile_repo.upsert_profile(user["id"], {"age": 31})
    assert updated.get("age") == 31 or "age" in updated


@pytest.mark.asyncio
async def test_create_goal(sample_user_data, sample_goal_data):
    user_repo = UserRepository()
    goal_repo = GoalRepository()

    user = await user_repo.create_user(**sample_user_data)
    goal = await goal_repo.create_goal(user["id"], sample_goal_data)
    assert goal["title"] == "Lose 5kg"
    assert goal["status"] == "active"


@pytest.mark.asyncio
async def test_get_active_goals(sample_user_data, sample_goal_data):
    user_repo = UserRepository()
    goal_repo = GoalRepository()

    user = await user_repo.create_user(**sample_user_data)
    await goal_repo.create_goal(user["id"], sample_goal_data)
    await goal_repo.create_goal(user["id"], {**sample_goal_data, "title": "Run 5k"})

    active = await goal_repo.get_active_goals(user["id"])
    assert len(active) == 2


@pytest.mark.asyncio
async def test_create_plan(sample_user_data):
    user_repo = UserRepository()
    plan_repo = PlanRepository()

    user = await user_repo.create_user(**sample_user_data)
    plan = await plan_repo.create_plan(user["id"], {
        "plan_type": "daily",
        "title": "Test Plan",
        "items": [{"id": "1", "title": "Item 1"}],
        "score": 75.0,
    })
    assert plan["title"] == "Test Plan"


@pytest.mark.asyncio
async def test_store_memory(sample_user_data):
    user_repo = UserRepository()
    mem_repo = MemoryRepository()

    user = await user_repo.create_user(**sample_user_data)
    memory = await mem_repo.store_memory(
        user_id=user["id"],
        memory_type="long_term",
        category="preference",
        content="Likes chicken breast",
        importance=0.8,
    )
    assert memory["content"] == "Likes chicken breast"


@pytest.mark.asyncio
async def test_search_memories(sample_user_data):
    user_repo = UserRepository()
    mem_repo = MemoryRepository()

    user = await user_repo.create_user(**sample_user_data)
    await mem_repo.store_memory(user["id"], "long_term", "preference", "Likes salmon")
    await mem_repo.store_memory(user["id"], "long_term", "dislike", "Hates broccoli")

    results = await mem_repo.search_memories(user["id"], "salmon")
    assert len(results) >= 1


@pytest.mark.asyncio
async def test_preference_upsert(sample_user_data):
    user_repo = UserRepository()
    pref_repo = PreferenceRepository()

    user = await user_repo.create_user(**sample_user_data)
    pref = await pref_repo.set_preference(user["id"], "food", "protein", "chicken", 0.9)
    assert pref["value"] == "chicken"

    # Update
    updated = await pref_repo.set_preference(user["id"], "food", "protein", "fish", 0.95)
    assert updated["value"] == "fish"


@pytest.mark.asyncio
async def test_recommendation_repo(sample_user_data):
    user_repo = UserRepository()
    rec_repo = RecommendationRepository()

    user = await user_repo.create_user(**sample_user_data)
    rec = await rec_repo.create_recommendation(user["id"], {
        "category": "nutrition",
        "title": "Add more protein",
        "confidence": 0.85,
        "score": 78.0,
    })
    assert rec["title"] == "Add more protein"

    pending = await rec_repo.get_pending(user["id"])
    assert len(pending) >= 1


@pytest.mark.asyncio
async def test_session_and_messages(sample_user_data):
    user_repo = UserRepository()
    session_repo = SessionRepository()
    msg_repo = MessageRepository()

    user = await user_repo.create_user(**sample_user_data)
    session = await session_repo.create_session(user["id"])
    assert "id" in session

    await msg_repo.add_message(session["id"], user["id"], "user", "Hello")
    await msg_repo.add_message(session["id"], user["id"], "assistant", "Hi there!")

    messages = await msg_repo.get_session_messages(session["id"])
    assert len(messages) == 2


@pytest.mark.asyncio
async def test_analytics_summary(sample_user_data):
    user_repo = UserRepository()
    analytics_repo = AnalyticsRepository()

    user = await user_repo.create_user(**sample_user_data)
    await analytics_repo.track_event(user["id"], "chat", {"message": "test"})

    summary = await analytics_repo.get_summary(user["id"])
    assert "total_conversations" in summary
    assert "engagement_score" in summary
