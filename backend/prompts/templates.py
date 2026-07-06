"""Prompt templates for context injection."""

from __future__ import annotations
import json


def get_context_injection(context: dict, workflow_result: dict) -> str:
    """Build context injection block for the system prompt."""
    parts = []

    # User profile context
    profile = context.get("profile", {})
    if profile:
        summary = profile.get("summary", "")
        if summary and summary != "Unknown user.":
            parts.append(f"[USER PROFILE]\n{summary}")

    # Short-term context
    short = context.get("short_term", {})
    if short:
        goals = short.get("active_goals", [])
        if goals:
            goal_lines = "; ".join(
                f"{g.get('title', '')} ({g.get('status', 'active')}, progress: {_calc_progress(g)}%)"
                for g in goals[:5]
            )
            parts.append(f"[ACTIVE GOALS]\n{goal_lines}")

        plans = short.get("current_plans", [])
        if plans:
            plan_lines = "; ".join(p.get("title", "") for p in plans[:3])
            parts.append(f"[CURRENT PLANS]\n{plan_lines}")

    # Long-term preferences
    long = context.get("long_term", {})
    if long:
        prefs = long.get("preferences", [])
        if prefs:
            pref_text = "; ".join(p.get("content", "")[:60] for p in prefs[:8])
            parts.append(f"[PREFERENCES]\n{pref_text}")
        dislikes = long.get("dislikes", [])
        if dislikes:
            dis_text = "; ".join(d.get("content", "")[:60] for d in dislikes[:5])
            parts.append(f"[DISLIKES]\n{dis_text}")

    # Workflow-specific context
    action = workflow_result.get("action", "")
    instruction = workflow_result.get("instruction", "")
    if instruction:
        parts.append(f"[TASK INSTRUCTION]\n{instruction}")

    if action == "plan_generated":
        plan = workflow_result.get("plan", {})
        items = plan.get("items", [])
        if items:
            plan_text = "\n".join(
                f"- {i.get('time_slot', '')} {i.get('title', '')} ({i.get('duration_minutes', 0)}min)"
                for i in items[:12]
            )
            parts.append(f"[GENERATED PLAN]\n{plan_text}\nScore: {plan.get('score', 0)}/100")

    if action == "progress_report":
        analytics = workflow_result.get("analytics", {})
        if analytics:
            parts.append(
                f"[ANALYTICS DATA]\n"
                f"Conversations: {analytics.get('total_conversations', 0)}\n"
                f"Goals: {analytics.get('total_goals', 0)} (completed: {analytics.get('completed_goals', 0)})\n"
                f"Active plans: {analytics.get('active_plans', 0)}\n"
                f"Engagement: {analytics.get('engagement_score', 0)}%"
            )

    return "\n\n".join(parts) if parts else ""


def _calc_progress(goal: dict) -> int:
    target = goal.get("target_value")
    current = goal.get("current_value", 0)
    if not target or target == 0:
        return 0
    return min(int(current / target * 100), 100)
