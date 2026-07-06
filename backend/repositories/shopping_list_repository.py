"""Shopping List Repository."""

from __future__ import annotations
import json
from utils.helpers import generate_id
from database.connection import get_connection
from models.shopping_list import ShoppingList


class ShoppingListRepository:
    async def create_list(self, user_id: str, plan_id: str | None, list_data: dict) -> ShoppingList:
        list_id = generate_id("shop")
        items_json = json.dumps(list_data.get("categories", {}))
        est_cost = list_data.get("estimated_total_cost", 0.0)
        
        conn = await get_connection()
        try:
            await conn.execute(
                """INSERT INTO shopping_lists (id, user_id, plan_id, items_json, estimated_total_cost) 
                   VALUES (?, ?, ?, ?, ?)""",
                (list_id, user_id, plan_id, items_json, est_cost)
            )
            await conn.commit()
            
            async with conn.execute("SELECT * FROM shopping_lists WHERE id = ?", (list_id,)) as cursor:
                row = await cursor.fetchone()
                return ShoppingList.from_dict(dict(row))
        finally:
            await conn.close()

    async def get_latest_list(self, user_id: str) -> ShoppingList | None:
        conn = await get_connection()
        try:
            async with conn.execute(
                "SELECT * FROM shopping_lists WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", 
                (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                return ShoppingList.from_dict(dict(row)) if row else None
        finally:
            await conn.close()
