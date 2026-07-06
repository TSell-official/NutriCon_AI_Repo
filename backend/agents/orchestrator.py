"""Central AI Orchestrator — coordinates all subsystems for every user interaction."""

from __future__ import annotations
from agents.intent_classifier import IntentClassifier
from agents.workflow_router import WorkflowRouter
from agents.response_generator import ResponseGenerator
from memory.memory_engine import MemoryEngine
from services.llm_provider import LLMProvider
from services.llm_cache import LLMCache
from repositories.analytics_repository import SessionRepository, MessageRepository
import json
from utils.logger import logger


class Orchestrator:
    """Central orchestrator: intent → memory → routing → generation → storage."""

    def __init__(self, llm: LLMProvider, vision_llm: LLMProvider | None = None):
        self.classifier = IntentClassifier()
        self.router = WorkflowRouter()
        self.memory = MemoryEngine()
        self.generator = ResponseGenerator(llm, LLMCache(), vision_llm=vision_llm)
        self.session_repo = SessionRepository()
        self.message_repo = MessageRepository()

    async def process_message(
        self, user_id: str, message: str, session_id: str | None = None, image_url: str | None = None
    ) -> dict:
        """Process a user message through the full pipeline."""
        logger.info(f"[Orchestrator] Processing message for user={user_id}")

        # 1. Ensure session
        if not session_id:
            session = await self.session_repo.create_session(user_id)
            session_id = session["id"]

        # 2. Classify intent
        intent = self.classifier.classify(message)
        logger.info(f"[Orchestrator] Intent classified: {intent}")

        # 3. Retrieve memory context (BEFORE every response)
        context = await self.memory.get_full_context(user_id, session_id)

        # 4. Route to appropriate workflow
        workflow_result = await self.router.route(intent, user_id, message, context)

        # 5. Get conversation history
        recent = await self.message_repo.get_recent_messages(user_id, limit=10)
        history = [{"role": m.get("role", "user"), "content": m.get("content", "")} for m in reversed(recent)]

        # 6. Generate response using LLM
        response = await self.generator.generate(
            user_id=user_id,
            user_message=message,
            context=context,
            workflow_result=workflow_result,
            history=history,
            image_url=image_url
        )

        # 7. Store messages
        await self.message_repo.add_message(session_id, user_id, "user", message, intent)
        await self.message_repo.add_message(session_id, user_id, "assistant", response, intent)
        await self.session_repo.increment_message_count(session_id)
        await self.session_repo.increment_message_count(session_id)

        # 8. Store memories from conversation
        await self.memory.store_from_conversation(user_id, message, "user", intent)

        return {
            "message": response,
            "session_id": session_id,
            "intent": intent,
            "context_used": bool(context.get("profile") or context.get("long_term")),
        }

    async def process_message_stream(
        self, user_id: str, message: str, session_id: str | None = None, image_url: str | None = None
    ):
        """Process a user message through the full pipeline and stream reasoning updates."""
        logger.info(f"[Orchestrator Stream] Processing message for user={user_id}")

        def emit(event_type: str, content: str = "", **kwargs):
            return f"data: {json.dumps({'type': event_type, 'content': content, **kwargs})}\n\n"

        yield emit("reasoning", "Initializing session and gathering user profile...")
        
        # 1. Ensure session
        if not session_id:
            session = await self.session_repo.create_session(user_id)
            session_id = session["id"]

        # 2. Classify intent
        yield emit("reasoning", "Analyzing user intent and input...")
        intent = self.classifier.classify(message)
        logger.info(f"[Orchestrator Stream] Intent classified: {intent}")

        # 3. Retrieve memory context
        yield emit("reasoning", f"Classified intent as '{intent}'. Retrieving relevant long-term memory...")
        context = await self.memory.get_full_context(user_id, session_id)

        # 4. Route to appropriate workflow
        workflow_result = await self.router.route(intent, user_id, message, context)

        # 5. Get conversation history
        recent = await self.message_repo.get_recent_messages(user_id, limit=10)
        history = [{"role": m.get("role", "user"), "content": m.get("content", "")} for m in reversed(recent)]

        # 6. Generate response using LLM and stream chunks
        response = ""
        async for chunk in self.generator.generate_stream(
            user_id=user_id,
            user_message=message,
            context=context,
            workflow_result=workflow_result,
            history=history,
            image_url=image_url
        ):
            response += chunk
            yield emit("chunk", chunk)

        # 7. Store messages
        await self.message_repo.add_message(session_id, user_id, "user", message, intent)
        await self.message_repo.add_message(session_id, user_id, "assistant", response, intent)
        await self.session_repo.increment_message_count(session_id)
        await self.session_repo.increment_message_count(session_id)

        # 8. Store memories from conversation
        await self.memory.store_from_conversation(user_id, message, "user", intent)


        
        # Final result
        yield emit("result", "", message=response, session_id=session_id, intent=intent)
