"""Deterministic Planning Engine — generates plans using pure logic, no LLM."""

from __future__ import annotations
from utils.helpers import generate_id
from datetime import datetime, timedelta
import json


class PlanningEngine:
    """Generates daily and weekly plans using deterministic logic."""

    # Default time slots for daily planning
    DAILY_SLOTS = [
        ("06:00", "Morning Routine", 60),
        ("07:00", "Breakfast & Prep", 30),
        ("07:30", "Focus Block 1", 90),
        ("09:00", "Short Break", 15),
        ("09:15", "Focus Block 2", 90),
        ("10:45", "Mid-Morning Activity", 30),
        ("11:15", "Focus Block 3", 75),
        ("12:30", "Lunch", 45),
        ("13:15", "Afternoon Focus", 90),
        ("14:45", "Break / Walk", 20),
        ("15:05", "Focus Block 4", 90),
        ("16:35", "Review & Plan", 30),
        ("17:05", "Exercise / Activity", 60),
        ("18:05", "Dinner & Relax", 90),
        ("19:35", "Evening Activity", 60),
        ("20:35", "Wind Down", 45),
    ]

    def generate_daily_plan(
        self,
        goal: dict | None = None,
        preferences: dict | None = None,
        constraints: dict | None = None,
    ) -> dict:
        """Generate a structured daily plan."""
        items = []
        prefs = preferences or {}
        wake_time = prefs.get("wake_time", "06:00")
        exercise_pref = prefs.get("exercise_time", "evening")

        for i, (time_slot, title, duration) in enumerate(self.DAILY_SLOTS):
            item = {
                "id": generate_id(),
                "title": title,
                "description": "",
                "time_slot": time_slot,
                "duration_minutes": duration,
                "category": self._categorize_slot(title),
                "completed": False,
                "order": i,
                "metadata": {},
            }

            # Customize based on goal
            if goal:
                goal_cat = goal.get("category", "general")
                goal_title = goal.get("title", "")
                if "Focus Block" in title:
                    item["description"] = f"Work toward: {goal_title}"
                    item["metadata"]["goal_id"] = goal.get("id", "")

            items.append(item)

        plan = {
            "plan_type": "daily",
            "title": f"Daily Plan - {datetime.now().strftime('%A, %B %d')}",
            "description": f"Optimized daily plan" + (f" for goal: {goal['title']}" if goal else ""),
            "items": items,
            "score": self._score_plan(items, goal),
        }

        if goal:
            plan["goal_id"] = goal.get("id")

        return plan

    def generate_weekly_plan(
        self,
        goals: list[dict] | None = None,
        preferences: dict | None = None,
    ) -> dict:
        """Generate a weekly plan with day-level structure."""
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        items = []

        for day_idx, day in enumerate(days):
            # Assign goals round-robin across days
            day_goal = None
            if goals:
                day_goal = goals[day_idx % len(goals)]

            is_weekend = day_idx >= 5

            day_items = [
                {
                    "id": generate_id(),
                    "title": f"{day} - Morning Focus",
                    "description": f"Priority work" + (f": {day_goal['title']}" if day_goal else ""),
                    "time_slot": day,
                    "duration_minutes": 120 if not is_weekend else 60,
                    "category": "focus",
                    "completed": False,
                    "order": day_idx * 4,
                    "metadata": {"day": day, "goal_id": day_goal.get("id", "") if day_goal else ""},
                },
                {
                    "id": generate_id(),
                    "title": f"{day} - Exercise",
                    "description": "Physical activity session",
                    "time_slot": day,
                    "duration_minutes": 45,
                    "category": "health",
                    "completed": False,
                    "order": day_idx * 4 + 1,
                    "metadata": {"day": day},
                },
                {
                    "id": generate_id(),
                    "title": f"{day} - Afternoon Task",
                    "description": "Secondary priorities and tasks",
                    "time_slot": day,
                    "duration_minutes": 90 if not is_weekend else 60,
                    "category": "productivity",
                    "completed": False,
                    "order": day_idx * 4 + 2,
                    "metadata": {"day": day},
                },
                {
                    "id": generate_id(),
                    "title": f"{day} - Review & Reflect",
                    "description": "Review progress and plan tomorrow",
                    "time_slot": day,
                    "duration_minutes": 20,
                    "category": "planning",
                    "completed": False,
                    "order": day_idx * 4 + 3,
                    "metadata": {"day": day},
                },
            ]
            items.extend(day_items)

        plan = {
            "plan_type": "weekly",
            "title": f"Weekly Plan - Week of {datetime.now().strftime('%B %d')}",
            "description": "Optimized weekly plan" + (f" covering {len(goals)} goals" if goals else ""),
            "items": items,
            "score": self._score_plan(items, goals[0] if goals else None),
        }

        return plan

    def adjust_plan(self, plan: dict, adjustments: dict) -> dict:
        """Adjust an existing plan based on feedback."""
        items = plan.get("items", [])
        if isinstance(items, str):
            items = json.loads(items)

        for adj_key, adj_value in adjustments.items():
            if adj_key == "remove_items":
                items = [i for i in items if i.get("id") not in adj_value]
            elif adj_key == "complete_items":
                for item in items:
                    if item.get("id") in adj_value:
                        item["completed"] = True
            elif adj_key == "add_items":
                for new_item in adj_value:
                    new_item["id"] = generate_id()
                    new_item["order"] = len(items)
                    items.append(new_item)

        plan["items"] = items
        plan["score"] = self._score_plan(items)
        plan["version"] = plan.get("version", 1) + 1
        return plan

    def _categorize_slot(self, title: str) -> str:
        title_lower = title.lower()
        if "exercise" in title_lower or "walk" in title_lower or "activity" in title_lower:
            return "health"
        elif "focus" in title_lower or "block" in title_lower:
            return "focus"
        elif "break" in title_lower or "relax" in title_lower or "wind" in title_lower:
            return "rest"
        elif "meal" in title_lower or "breakfast" in title_lower or "lunch" in title_lower or "dinner" in title_lower:
            return "nutrition"
        elif "review" in title_lower or "plan" in title_lower:
            return "planning"
        return "general"

    def _score_plan(self, items: list[dict], goal: dict | None = None) -> float:
        """Score a plan from 0-100 based on quality criteria."""
        score = 50.0  # base score

        # Variety bonus: more categories = better
        categories = set(i.get("category", "") for i in items)
        score += min(len(categories) * 5, 20)

        # Balance: check focus vs rest ratio
        focus_count = sum(1 for i in items if i.get("category") == "focus")
        rest_count = sum(1 for i in items if i.get("category") == "rest")
        if focus_count > 0 and rest_count > 0:
            ratio = rest_count / focus_count
            if 0.2 <= ratio <= 0.5:
                score += 10  # good balance

        # Goal alignment
        if goal:
            goal_items = sum(1 for i in items if i.get("metadata", {}).get("goal_id"))
            score += min(goal_items * 3, 15)

        # Completion bonus
        completed = sum(1 for i in items if i.get("completed"))
        if items:
            score += (completed / len(items)) * 10

        return min(round(score, 1), 100.0)
