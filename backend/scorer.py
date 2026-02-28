def calculate_match_score(weighted_matched: float, total_weight: float) -> float:
    """Calculate percentage match score from weighted skill counts."""
    if total_weight == 0:
        return 0.0
    return round((weighted_matched / total_weight) * 100, 2)


def calculate_proficiency_tier(score: float) -> dict:
    """
    Return a human-readable tier label and color based on match score.
    """
    if score >= 85:
        return {"tier": "Expert Match", "color": "#00E676", "emoji": "🏆"}
    elif score >= 70:
        return {"tier": "Strong Match", "color": "#69F0AE", "emoji": "✅"}
    elif score >= 55:
        return {"tier": "Good Fit", "color": "#FFD740", "emoji": "📈"}
    elif score >= 40:
        return {"tier": "Partial Match", "color": "#FF9800", "emoji": "⚡"}
    else:
        return {"tier": "Needs Development", "color": "#FF5252", "emoji": "🔧"}


def rank_roles(role_scores: list) -> list:
    """
    Sort roles by their match score descending.
    role_scores: list of {"role": str, "score": float, ...}
    Returns sorted list.
    """
    return sorted(role_scores, key=lambda x: x["match_score"], reverse=True)
