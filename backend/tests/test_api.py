"""Tests for FastAPI endpoints."""

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_pantry_endpoints_mocked(monkeypatch):
    class MockPantryRepo:
        async def get_inventory(self, user_id):
            return []
        
        async def add_item(self, user_id, item):
            from models.pantry import PantryItem
            return PantryItem(id="pan_123", user_id=user_id, name=item["name"], quantity=item.get("quantity"))

    monkeypatch.setattr("api.routes.pantry_repo", MockPantryRepo())
    
    response = client.get("/api/pantry/user123")
    assert response.status_code == 200
    assert response.json() == []


def test_shopping_list_mocked(monkeypatch):
    class MockShoppingRepo:
        async def get_latest_list(self, user_id):
            return None

    monkeypatch.setattr("api.routes.shopping_repo", MockShoppingRepo())
    
    response = client.get("/api/shopping-list/user123")
    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert "estimated_total_cost" in data
