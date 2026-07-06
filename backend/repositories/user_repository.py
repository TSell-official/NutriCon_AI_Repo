"""User and Profile repository."""

from __future__ import annotations
from datetime import datetime, timezone
from repositories.base_repository import BaseRepository
from database.connection import get_connection
from utils.helpers import generate_id


class UserRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "users"

    async def create_user(self, name: str, email: str | None = None) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        user = {
            "id": generate_id(),
            "name": name,
            "email": email,
            "created_at": now,
            "updated_at": now,
        }
        await self.insert(user)
        return user

    async def find_by_email(self, email: str) -> dict | None:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            )
            row = await cursor.fetchone()
            if row:
                columns = [d[0] for d in cursor.description]
                return dict(zip(columns, row))
            return None
        finally:
            await conn.close()


class ProfileRepository(BaseRepository):
    @property
    def table_name(self) -> str:
        return "profiles"

    async def get_by_user_id(self, user_id: str) -> dict | None:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                "SELECT * FROM profiles WHERE user_id = ?", (user_id,)
            )
            row = await cursor.fetchone()
            if row:
                columns = [d[0] for d in cursor.description]
                profile = dict(zip(columns, row))
                import json
                try:
                    prefs = json.loads(profile.get("preferences_json", "{}"))
                    profile["phone_number"] = prefs.get("phone_number")
                except:
                    pass
                return profile
            return None
        finally:
            await conn.close()

    async def upsert_profile(self, user_id: str, data: dict) -> dict:
        import json
        existing = await self.get_by_user_id(user_id)
        now = datetime.now(timezone.utc).isoformat()

        if existing:
            update_data = {}
            for key in ["age", "gender", "activity_level", "budget"]:
                if key in data and data[key] is not None:
                    update_data[key] = data[key]
            if "health_goals" in data and data["health_goals"] is not None:
                update_data["health_goals"] = json.dumps(data["health_goals"])
            if "dietary_restrictions" in data and data["dietary_restrictions"] is not None:
                update_data["dietary_restrictions"] = json.dumps(data["dietary_restrictions"])
            
            prefs = json.loads(existing.get("preferences_json", "{}"))
            if "preferences" in data and data["preferences"] is not None:
                prefs.update(data["preferences"])
            if "phone_number" in data:
                prefs["phone_number"] = data["phone_number"]
            update_data["preferences_json"] = json.dumps(prefs)
                
            update_data["updated_at"] = now
            await self.update(existing["id"], update_data)
            existing.update(update_data)
            existing["phone_number"] = prefs.get("phone_number")
            return existing
        else:
            prefs = data.get("preferences", {})
            if "phone_number" in data:
                prefs["phone_number"] = data["phone_number"]
                
            profile = {
                "id": generate_id(),
                "user_id": user_id,
                "age": data.get("age"),
                "gender": data.get("gender"),
                "activity_level": data.get("activity_level", "moderate"),
                "health_goals": json.dumps(data.get("health_goals", [])),
                "dietary_restrictions": json.dumps(data.get("dietary_restrictions", [])),
                "budget": data.get("budget"),
                "preferences_json": json.dumps(prefs),
                "created_at": now,
                "updated_at": now,
            }
            await self.insert(profile)
            profile["phone_number"] = prefs.get("phone_number")
            return profile
