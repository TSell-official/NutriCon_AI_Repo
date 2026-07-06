"""LLM response cache with TTL."""

from __future__ import annotations
import hashlib
import time
from collections import OrderedDict


class LLMCache:
    """In-memory LRU cache for LLM responses."""

    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        self.max_size = max_size
        self.ttl = ttl
        self._cache: OrderedDict[str, tuple[str, float]] = OrderedDict()

    def _make_key(self, messages: list[dict], temperature: float) -> str:
        content = str(messages) + str(temperature)
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, messages: list[dict], temperature: float = 0.7) -> str | None:
        key = self._make_key(messages, temperature)
        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < self.ttl:
                self._cache.move_to_end(key)
                return value
            else:
                del self._cache[key]
        return None

    def set(self, messages: list[dict], temperature: float, response: str) -> None:
        key = self._make_key(messages, temperature)
        self._cache[key] = (response, time.time())
        self._cache.move_to_end(key)
        while len(self._cache) > self.max_size:
            self._cache.popitem(last=False)

    def clear(self) -> None:
        self._cache.clear()

    @property
    def size(self) -> int:
        return len(self._cache)
