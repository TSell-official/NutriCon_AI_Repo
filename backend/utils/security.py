"""Input sanitization and security utilities."""

from __future__ import annotations
import re
import html


def sanitize_input(text: str) -> str:
    """Sanitize user input: strip dangerous chars, limit length."""
    text = html.escape(text.strip())
    text = re.sub(r"<[^>]+>", "", text)  # strip HTML tags
    return text[:5000]  # hard limit


def validate_api_key(key: str) -> bool:
    """Basic API key format validation."""
    return bool(key and len(key) >= 10 and key.startswith("csk-") or key.startswith("sk-"))
