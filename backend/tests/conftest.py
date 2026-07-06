"""Shared test fixtures."""

import sys
import os
import pytest
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Override database to use in-memory SQLite for tests
os.environ["DATABASE_URL"] = "sqlite:///./test_nutricon.db"
os.environ["CEREBRAS_API_KEY"] = "test-key-not-real"
os.environ["LLM_PROVIDER"] = "cerebras"
os.environ["APP_ENV"] = "test"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def setup_database():
    """Create fresh database tables before each test."""
    from database.migrations import run_migrations, reset_database
    await run_migrations()
    yield
    # Cleanup
    import os
    try:
        os.remove("test_nutricon.db")
    except OSError:
        pass


@pytest.fixture
def sample_user_data():
    return {"name": "Test User", "email": "test@nutricon.ai"}


@pytest.fixture
def sample_goal_data():
    return {
        "title": "Lose 5kg",
        "description": "Reach target weight",
        "category": "health",
        "target_value": 5.0,
        "unit": "kg",
        "priority": 1,
    }


@pytest.fixture
def sample_profile_data():
    return {
        "age": 30,
        "gender": "male",
        "activity_level": "active",
        "health_goals": ["lose weight", "build muscle"],
        "dietary_restrictions": ["gluten-free"],
        "budget": 200.0,
    }
