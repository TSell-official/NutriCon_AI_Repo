"""Abstract base repository for CRUD operations."""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Optional
from database.connection import get_connection


class BaseRepository(ABC):
    """Abstract base with common CRUD patterns."""

    @property
    @abstractmethod
    def table_name(self) -> str:
        ...

    async def find_by_id(self, record_id: str) -> Optional[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                f"SELECT * FROM {self.table_name} WHERE id = ?", (record_id,)
            )
            row = await cursor.fetchone()
            if row:
                columns = [d[0] for d in cursor.description]
                return dict(zip(columns, row))
            return None
        finally:
            await conn.close()

    async def find_all(self, limit: int = 100, offset: int = 0) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                f"SELECT * FROM {self.table_name} ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def find_by_user_id(self, user_id: str, limit: int = 100) -> list[dict]:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                f"SELECT * FROM {self.table_name} WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                (user_id, limit),
            )
            rows = await cursor.fetchall()
            columns = [d[0] for d in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
        finally:
            await conn.close()

    async def insert(self, data: dict) -> str:
        columns = ", ".join(data.keys())
        placeholders = ", ".join("?" for _ in data)
        values = tuple(data.values())
        conn = await get_connection()
        try:
            await conn.execute(
                f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})",
                values,
            )
            await conn.commit()
            return data.get("id", "")
        finally:
            await conn.close()

    async def update(self, record_id: str, data: dict) -> bool:
        if not data:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in data.keys())
        values = tuple(data.values()) + (record_id,)
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?",
                values,
            )
            await conn.commit()
            return cursor.rowcount > 0
        finally:
            await conn.close()

    async def delete(self, record_id: str) -> bool:
        conn = await get_connection()
        try:
            cursor = await conn.execute(
                f"DELETE FROM {self.table_name} WHERE id = ?", (record_id,)
            )
            await conn.commit()
            return cursor.rowcount > 0
        finally:
            await conn.close()

    async def count(self, user_id: str | None = None) -> int:
        conn = await get_connection()
        try:
            if user_id:
                cursor = await conn.execute(
                    f"SELECT COUNT(*) FROM {self.table_name} WHERE user_id = ?",
                    (user_id,),
                )
            else:
                cursor = await conn.execute(f"SELECT COUNT(*) FROM {self.table_name}")
            row = await cursor.fetchone()
            return row[0] if row else 0
        finally:
            await conn.close()
