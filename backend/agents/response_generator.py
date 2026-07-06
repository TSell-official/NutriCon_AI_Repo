"""Response Generator — assembles final response from subsystem outputs."""

from __future__ import annotations
from services.llm_provider import LLMProvider
from services.llm_cache import LLMCache
from memory.summarizer import MemorySummarizer
from prompts.system_prompt import SYSTEM_PROMPT
from prompts.templates import get_context_injection
from utils.logger import logger
import json


class ResponseGenerator:
    """Assembles the final AI response using context + workflow data + LLM."""

    def __init__(self, llm: LLMProvider, cache: LLMCache | None = None, vision_llm: LLMProvider | None = None):
        self.llm = llm
        self.vision_llm = vision_llm or llm
        self.cache = cache or LLMCache()
        self.summarizer = MemorySummarizer()
        from agents.tools import ToolExecutor
        self.tool_executor = ToolExecutor()

    async def generate(
        self,
        user_id: str,
        user_message: str,
        context: dict,
        workflow_result: dict,
        history: list[dict] | None = None,
        image_url: str | None = None,
    ) -> str:
        """Generate the final AI response."""
        system_prompt = SYSTEM_PROMPT
        context_text = get_context_injection(context, workflow_result)
        full_system = f"{system_prompt}\n\n{context_text}"
        compressed_history = self.summarizer.summarize_messages(history or [])

        provider = self.vision_llm if image_url else self.llm
        messages = provider.format_messages(
            system_prompt=full_system,
            user_message=user_message,
            history=compressed_history,
            image_url=image_url
        )

        cached = self.cache.get(messages)
        if cached:
            logger.info("[Response] Cache hit")
            return cached

        try:
            response = await provider.generate(
                messages, 
                temperature=0.7, 
                max_tokens=1024, 
                tools=self.tool_executor.tool_schemas
            )
            
            if isinstance(response, dict) and "tool_calls" in response:
                tool_calls = response["tool_calls"]
                
                # Append the exact assistant's tool call request to the message history
                messages.append(response["message"])
                
                # Execute each tool
                for tc in tool_calls:
                    func = tc["function"]
                    result = await self.tool_executor.execute_tool(user_id, func["name"], func["arguments"])
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": func["name"],
                        "content": result
                    })
                
                # Make a second call to get the final conversational response
                final_response = await provider.generate(
                    messages, 
                    temperature=0.7, 
                    max_tokens=1024
                )
                if isinstance(final_response, dict):
                    final_response = "I have successfully completed that action for you!"
                response = final_response

        except Exception as e:
            logger.error(f"[Response] LLM error: {e}")
            response = self._fallback_response(workflow_result)

        self.cache.set(messages, 0.7, response)
        return response

    async def generate_stream(
        self,
        user_id: str,
        user_message: str,
        context: dict,
        workflow_result: dict,
        history: list[dict] | None = None,
        image_url: str | None = None,
    ):
        """Generate the final AI response and stream it token-by-token."""
        system_prompt = SYSTEM_PROMPT
        context_text = get_context_injection(context, workflow_result)
        full_system = f"{system_prompt}\n\n{context_text}"
        compressed_history = self.summarizer.summarize_messages(history or [])

        provider = self.vision_llm if image_url else self.llm
        messages = provider.format_messages(
            system_prompt=full_system,
            user_message=user_message,
            history=compressed_history,
            image_url=image_url
        )

        cached = self.cache.get(messages)
        if cached:
            logger.info("[Response] Cache hit (streaming)")
            yield cached
            return

        full_response = ""
        try:
            async for chunk in provider.stream(
                messages, 
                temperature=0.7, 
                max_tokens=1024
            ):
                full_response += chunk
                yield chunk
        except Exception as e:
            logger.error(f"[Response Stream] LLM error: {e}")
            fallback = self._fallback_response(workflow_result)
            yield fallback
            full_response = fallback

        if full_response:
            self.cache.set(messages, 0.7, full_response)

    def _fallback_response(self, workflow_result: dict) -> str:
        """Generate a fallback response when LLM is unavailable."""
        action = workflow_result.get("action", "general_conversation")

        if action == "plan_generated":
            plan = workflow_result.get("plan", {})
            items = plan.get("items", [])
            lines = [f"Here's your {plan.get('plan_type', 'daily')} plan:\n"]
            for item in items[:10]:
                time = item.get("time_slot", "")
                title = item.get("title", "")
                lines.append(f"• {time} — {title}")
            return "\n".join(lines)

        if action == "progress_report":
            analytics = workflow_result.get("analytics", {})
            return (
                f"Here's your progress update:\n"
                f"• Goals: {analytics.get('total_goals', 0)} total, {analytics.get('completed_goals', 0)} completed\n"
                f"• Active plans: {analytics.get('active_plans', 0)}\n"
                f"• Engagement score: {analytics.get('engagement_score', 0)}"
            )

        return "I'm here to help you achieve your goals. What would you like to work on?"
