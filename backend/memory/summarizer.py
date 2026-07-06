"""Memory summarization and context compression."""

from __future__ import annotations
from utils.helpers import truncate_text


class MemorySummarizer:
    """Compresses conversation history and memory for token efficiency."""

    @staticmethod
    def summarize_messages(messages: list[dict], max_messages: int = 6) -> list[dict]:
        """Keep only the most recent messages, summarize older ones."""
        if len(messages) <= max_messages:
            return messages

        # Keep last max_messages, summarize the rest
        old_messages = messages[:-max_messages]
        recent = messages[-max_messages:]

        summary_content = "; ".join(
            f"{m.get('role', 'user')}: {truncate_text(m.get('content', ''), 80)}"
            for m in old_messages[-5:]
        )

        summary_msg = {
            "role": "system",
            "content": f"[Earlier conversation summary: {summary_content}]",
        }

        return [summary_msg] + recent

    @staticmethod
    def compress_context(context_text: str, max_chars: int = 1500) -> str:
        """Compress context text to fit within token budget."""
        if len(context_text) <= max_chars:
            return context_text
        return truncate_text(context_text, max_chars)
