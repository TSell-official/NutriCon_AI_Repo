"""Pantry Repository."""

from __future__ import annotations
from utils.helpers import generate_id
from database.connection import get_connection
from models.pantry import PantryItem


class PantryRepository:
    async def add_item(self, user_id: str, item_data: dict) -> PantryItem:
        item_id = generate_id("pan")
        conn = await get_connection()
        try:
            await conn.execute(
                """INSERT INTO pantry_items (id, user_id, name, quantity, unit, category, expiration_date) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    item_id, user_id, item_data.get("name"), item_data.get("quantity"),
                    item_data.get("unit"), item_data.get("category"), item_data.get("expiration_date")
                )
            )
            await conn.commit()
            
            async with conn.execute("SELECT * FROM pantry_items WHERE id = ?", (item_id,)) as cursor:
                row = await cursor.fetchone()
                return PantryItem.from_dict(dict(row))
        finally:
            await conn.close()

    async def get_inventory(self, user_id: str) -> list[PantryItem]:
        conn = await get_connection()
        try:
            async with conn.execute("SELECT * FROM pantry_items WHERE user_id = ?", (user_id,)) as cursor:
                rows = await cursor.fetchall()
                return [PantryItem.from_dict(dict(r)) for r in rows]
        finally:
            await conn.close()

    async def get_expiring_items(self, user_id: str, days: int = 7) -> list[PantryItem]:
        conn = await get_connection()
        try:
            # For sqlite, date('now', '+7 days') gets the date in 7 days.
            query = """
                SELECT * FROM pantry_items 
                WHERE user_id = ? 
                  AND expiration_date IS NOT NULL 
                  AND expiration_date <= date('now', ?)
                  AND expiration_date >= date('now')
            """
            async with conn.execute(query, (user_id, f'+{days} days')) as cursor:
                rows = await cursor.fetchall()
                return [PantryItem.from_dict(dict(r)) for r in rows]
        finally:
            await conn.close()
            
    async def delete_item(self, item_id: str) -> None:
        conn = await get_connection()
        try:
            await conn.execute("DELETE FROM pantry_items WHERE id = ?", (item_id,))
            await conn.commit()
        finally:
            await conn.close()
