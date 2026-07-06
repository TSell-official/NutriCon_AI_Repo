"""Intent Classifier — rule-based with LLM fallback."""

from __future__ import annotations
import re

# Intent definitions
INTENTS = {
    "greeting": {
        "patterns": [r"\b(hi|hello|hey|howdy|greetings|good morning|good evening)\b"],
        "description": "User is greeting",
    },
    "goal_create": {
        "patterns": [r"\b(i want to|my goal|i'd like to|help me|i need to)\b.*\b(lose|gain|improve|achieve|build|learn|start|quit|reduce)\b"],
        "description": "User wants to create/set a goal",
    },
    "plan_request": {
        "patterns": [r"\b(plan|schedule|routine|create a plan|make a plan|daily plan|weekly plan|organize)\b"],
        "description": "User wants a plan",
    },
    "recommendation_request": {
        "patterns": [r"\b(recommend|suggest|what should|advise|tips|advice|ideas)\b"],
        "description": "User wants recommendations",
    },
    "progress_check": {
        "patterns": [r"\b(progress|how am i|status|update|track|check)\b"],
        "description": "User wants to check progress",
    },
    "preference_update": {
        "patterns": [r"\b(i like|i prefer|i don't like|i hate|i love|i enjoy|i avoid|allergic|intolerant)\b"],
        "description": "User is expressing a preference",
    },
    "profile_update": {
        "patterns": [r"\b(my age|i am \d+|i weigh|my budget|i'm|update my profile)\b"],
        "description": "User is sharing profile info",
    },
    "question": {
        "patterns": [r"\b(what is|how do|why|when|where|can you explain|tell me about)\b"],
        "description": "User is asking a question",
    },
    "feedback": {
        "patterns": [r"\b(that's good|thanks|great|perfect|not helpful|wrong|correct|change|modify)\b"],
        "description": "User is giving feedback",
    },
    "pantry_update": {
        "patterns": [r"\b(pantry|i bought|i have|in my fridge|ingredients|expiring)\b"],
        "description": "User is updating pantry inventory",
    },
    "meal_feedback": {
        "patterns": [r"\b(i skipped|i hated|i loved|that meal|too expensive|spent too much)\b"],
        "description": "User is providing feedback on meals/budget",
    },
    "weekly_checkin": {
        "patterns": [r"\b(check in|check-in|review my week|how did i do)\b"],
        "description": "User wants a weekly check-in",
    },
    "nutrition_question": {
        "patterns": [r"\b(calories|protein|carbs|fat|nutrition|healthy|diet|macro)\b"],
        "description": "User is asking a nutrition question",
    },
    "shopping_list": {
        "patterns": [r"\b(shopping list|grocery list|what to buy)\b"],
        "description": "User wants a shopping list",
    },
    "general": {
        "patterns": [],
        "description": "General conversation",
    },
}


class IntentClassifier:
    """Rule-based intent classification."""

    def classify(self, message: str) -> str:
        """Classify user message intent using regex patterns."""
        msg_lower = message.lower().strip()

        # Score each intent
        best_intent = "general"
        best_score = 0

        for intent, config in INTENTS.items():
            if intent == "general":
                continue
            score = 0
            for pattern in config["patterns"]:
                matches = re.findall(pattern, msg_lower)
                score += len(matches)
            if score > best_score:
                best_score = score
                best_intent = intent

        return best_intent

    def get_intent_description(self, intent: str) -> str:
        return INTENTS.get(intent, INTENTS["general"])["description"]
