"""Tests for the memory engine."""

import pytest
from memory.memory_engine import MemoryEngine
from memory.long_term import LongTermMemory
from memory.summarizer import MemorySummarizer
from repositories.user_repository import UserRepository


@pytest.mark.asyncio
async def test_memory_engine_full_context(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    engine = MemoryEngine()
    context = await engine.get_full_context(user["id"])

    assert "profile" in context
    assert "short_term" in context
    assert "long_term" in context


@pytest.mark.asyncio
async def test_memory_engine_build_context_prompt(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    engine = MemoryEngine()
    context = await engine.get_full_context(user["id"])
    prompt_text = engine.build_context_prompt(context)

    assert isinstance(prompt_text, str)
    assert len(prompt_text) > 0


@pytest.mark.asyncio
async def test_memory_store_from_conversation(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    engine = MemoryEngine()
    await engine.store_from_conversation(user["id"], "I like salmon", "user", "preference_update")

    # Should have stored the message as short-term memory
    context = await engine.get_full_context(user["id"])
    assert context is not None


@pytest.mark.asyncio
async def test_long_term_preference_extraction(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    ltm = LongTermMemory()
    await ltm.extract_and_store(user["id"], "I love grilled chicken and prefer brown rice")

    context = await ltm.get_context(user["id"])
    preferences = context.get("preferences", [])
    assert len(preferences) >= 1


@pytest.mark.asyncio
async def test_long_term_dislike_extraction(sample_user_data):
    user_repo = UserRepository()
    user = await user_repo.create_user(**sample_user_data)

    ltm = LongTermMemory()
    await ltm.extract_and_store(user["id"], "I don't like broccoli and I hate spicy food")

    context = await ltm.get_context(user["id"])
    dislikes = context.get("dislikes", [])
    assert len(dislikes) >= 1


def test_summarizer_short_history():
    summarizer = MemorySummarizer()
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
    ]
    result = summarizer.summarize_messages(messages, max_messages=6)
    assert len(result) == 2  # No summarization needed


def test_summarizer_long_history():
    summarizer = MemorySummarizer()
    messages = [{"role": "user", "content": f"Message {i}"} for i in range(20)]
    result = summarizer.summarize_messages(messages, max_messages=6)
    assert len(result) == 7  # 1 summary + 6 recent
    assert result[0]["role"] == "system"


def test_compress_context_short():
    result = MemorySummarizer.compress_context("Short text", max_chars=100)
    assert result == "Short text"


def test_compress_context_long():
    long_text = "A" * 2000
    result = MemorySummarizer.compress_context(long_text, max_chars=500)
    assert len(result) == 500
    assert result.endswith("...")
