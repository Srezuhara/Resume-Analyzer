import json
import os
import re
from .semantic_matcher import semantic_skill_match, get_skill_similarity_scores


def _load_skills_db() -> dict:
    db_path = os.path.join(os.path.dirname(__file__), "skills_db.json")
    with open(db_path, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_skills(resume_text: str, job_role: str) -> tuple:
    """
    Hybrid skill extraction:
    1. Exact regex match (fast, precise)
    2. Semantic fallback via sentence-transformers (meaning-aware)
    3. Weighted scoring: core skills = 2pts, optional = 1pt

    Returns: (matched_skills, missing_skills, weighted_matched, total_weight)
    """
    skills_db = _load_skills_db()
    roles = skills_db.get("roles", [])
    role_data = next((r for r in roles if r["title"] == job_role), None)

    if not role_data:
        return [], [], 0, 0

    matched = []
    missing = []
    weighted_matched = 0
    total_weight = 0
    resume_text_lower = resume_text.lower()

    def match_skill(skill: str, weight: int) -> bool:
        nonlocal weighted_matched

        # --- Pass 1: Exact regex word-boundary match ---
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, resume_text_lower):
            matched.append(skill)
            weighted_matched += weight
            return True

        # --- Pass 2: Semantic similarity fallback ---
        semantic_results = semantic_skill_match(resume_text_lower, [skill], threshold=0.42)
        if skill in semantic_results:
            matched.append(skill)
            weighted_matched += weight
            return True

        missing.append(skill)
        return False

    for skill in role_data.get("core", []):
        total_weight += 2
        match_skill(skill, 2)

    for skill in role_data.get("optional", []):
        total_weight += 1
        match_skill(skill, 1)

    return matched, missing, weighted_matched, total_weight


def analyze_all_roles(resume_text: str) -> list:
    """
    Run skill extraction for ALL roles in the DB.
    Returns a ranked list of role match results.

    Each item: {
        "role": str, "category": str, "icon": str,
        "matched_skills": list, "missing_skills": list,
        "match_score": float, "core_matched": int, "core_total": int
    }
    """
    from .scorer import calculate_match_score, rank_roles

    skills_db = _load_skills_db()
    roles = skills_db.get("roles", [])

    results = []
    for role_data in roles:
        job_role = role_data["title"]
        matched, missing, weighted_matched, total_weight = extract_skills(resume_text, job_role)

        # Calculate core match separately (for display)
        core_skills = role_data.get("core", [])
        core_matched = sum(1 for s in core_skills if s in matched)

        score = calculate_match_score(weighted_matched, total_weight)

        results.append({
            "role": job_role,
            "category": role_data.get("category", ""),
            "icon": role_data.get("icon", ""),
            "description": role_data.get("description", ""),
            "matched_skills": matched,
            "missing_skills": missing,
            "match_score": score,
            "core_matched": core_matched,
            "core_total": len(core_skills),
            "weighted_matched": weighted_matched,
            "total_weight": total_weight,
        })

    return rank_roles(results)


def get_skill_details(resume_text: str, job_role: str) -> dict:
    """
    Returns detailed match info including similarity scores for each skill.
    Useful for debugging or advanced UI breakdowns.
    """
    skills_db = _load_skills_db()
    roles = skills_db.get("roles", [])
    role_data = next((r for r in roles if r["title"] == job_role), None)

    if not role_data:
        return {}

    all_skills = role_data.get("core", []) + role_data.get("optional", [])
    scores = get_skill_similarity_scores(resume_text.lower(), all_skills)

    return {
        "role": job_role,
        "skill_scores": scores,
        "core_skills": role_data.get("core", []),
        "optional_skills": role_data.get("optional", []),
    }