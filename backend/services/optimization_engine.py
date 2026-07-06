"""Multi-criteria Optimization Engine — scores recommendations deterministically."""

from __future__ import annotations


class OptimizationEngine:
    """Scores and optimizes recommendations across multiple criteria."""

    # Default weights (user-adjustable)
    DEFAULT_WEIGHTS = {
        "goal_alignment": 0.25,
        "efficiency": 0.15,
        "budget": 0.15,
        "sustainability": 0.10,
        "simplicity": 0.15,
        "quality": 0.20,
    }

    def __init__(self, weights: dict | None = None):
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()

    def score_recommendation(
        self,
        recommendation: dict,
        user_goals: list[dict] | None = None,
        user_budget: float | None = None,
        user_preferences: list[dict] | None = None,
    ) -> dict:
        """Score a recommendation on all criteria. Returns enriched recommendation with scores."""
        scores = {}

        # Goal alignment: how well does this match user goals?
        scores["goal_alignment"] = self._score_goal_alignment(
            recommendation, user_goals or []
        )

        # Efficiency: effort-to-value ratio
        scores["efficiency"] = self._score_efficiency(recommendation)

        # Budget: does it fit?
        scores["budget"] = self._score_budget(recommendation, user_budget)

        # Sustainability: is it maintainable long-term?
        scores["sustainability"] = self._score_sustainability(recommendation)

        # Simplicity: is it easy to implement?
        scores["simplicity"] = self._score_simplicity(recommendation)

        # Quality: overall quality indicator
        scores["quality"] = self._score_quality(recommendation, user_preferences or [])

        # Weighted total
        total = sum(
            scores[criterion] * self.weights.get(criterion, 0)
            for criterion in scores
        )

        recommendation["score"] = round(total * 100, 1)
        recommendation["score_breakdown"] = {k: round(v * 100, 1) for k, v in scores.items()}
        return recommendation

    def compare_recommendations(self, recommendations: list[dict]) -> list[dict]:
        """Sort and rank recommendations by score."""
        return sorted(recommendations, key=lambda r: r.get("score", 0), reverse=True)

    def _score_goal_alignment(self, rec: dict, goals: list[dict]) -> float:
        if not goals:
            return 0.5
        rec_cat = rec.get("category", "").lower()
        rec_title = rec.get("title", "").lower()
        match_score = 0.0
        for goal in goals:
            goal_cat = goal.get("category", "").lower()
            goal_title = goal.get("title", "").lower()
            if rec_cat == goal_cat:
                match_score = max(match_score, 0.8)
            if any(word in rec_title for word in goal_title.split() if len(word) > 3):
                match_score = max(match_score, 0.9)
        return max(match_score, 0.3)

    def _score_efficiency(self, rec: dict) -> float:
        # Simple heuristic: shorter descriptions tend to mean simpler actions
        desc_len = len(rec.get("description", ""))
        if desc_len < 50:
            return 0.9
        elif desc_len < 150:
            return 0.7
        return 0.5

    def _score_budget(self, rec: dict, budget: float | None) -> float:
        if budget is None:
            return 0.7
        est_cost = rec.get("estimated_cost", 0)
        if est_cost == 0:
            return 0.9
        if est_cost <= budget * 0.3:
            return 0.9
        elif est_cost <= budget * 0.7:
            return 0.6
        elif est_cost <= budget:
            return 0.4
        return 0.1

    def _score_sustainability(self, rec: dict) -> float:
        # Heuristic: if recurring/habit-based → more sustainable
        title_lower = rec.get("title", "").lower()
        sustainable_keywords = ["daily", "habit", "routine", "regular", "consistent", "weekly"]
        if any(kw in title_lower for kw in sustainable_keywords):
            return 0.85
        return 0.6

    def _score_simplicity(self, rec: dict) -> float:
        # Fewer steps / shorter description = simpler
        steps = rec.get("steps", [])
        if len(steps) <= 2:
            return 0.9
        elif len(steps) <= 5:
            return 0.7
        return 0.4

    def _score_quality(self, rec: dict, preferences: list[dict]) -> float:
        confidence = rec.get("confidence", 0.5)
        pref_match = 0.0
        rec_text = (rec.get("title", "") + " " + rec.get("description", "")).lower()
        for pref in preferences:
            pref_content = pref.get("content", "").lower()
            if pref_content and pref_content in rec_text:
                pref_match = 0.3
                break
        return min(confidence + pref_match, 1.0)
