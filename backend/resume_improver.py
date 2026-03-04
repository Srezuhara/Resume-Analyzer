"""
resume_improver.py — Resume Bullet Point Improvement Engine
Identifies weak sentences and rewrites them with strong action verbs,
specificity, and quantified impact suggestions.
Uses Groq LLM when available; falls back to rule-based rewriting.
"""

import re
import os


# ─────────────────────────────────────────────
# Patterns for weakness detection
# ─────────────────────────────────────────────

WEAK_OPENERS = [
    r"^(was |were |is |are |be )",
    r"^(helped|assisted|supported|participated|involved)",
    r"^(responsible for|worked on|worked with|worked as)",
    r"^(did |do |does |doing )",
    r"^(part of|member of|contributed to)",
]

GENERIC_FILLER = [
    "good communication", "team player", "fast learner", "hard working",
    "detail oriented", "self motivated", "proactive", "result driven",
    "passion for", "eager to learn", "strong work ethic",
]

STRONG_VERBS = [
    "Architected", "Automated", "Built", "Championed", "Delivered",
    "Deployed", "Designed", "Developed", "Drove", "Engineered",
    "Established", "Executed", "Implemented", "Launched", "Led",
    "Mentored", "Migrated", "Optimized", "Orchestrated", "Reduced",
    "Refactored", "Scaled", "Shipped", "Spearheaded", "Streamlined",
    "Transformed", "Unified", "Upgraded",
]

# Action verb → improvement template
IMPROVEMENT_TEMPLATES = {
    "worked on":         "Developed {noun} that {impact}",
    "helped with":       "Contributed to {noun}, resulting in {impact}",
    "responsible for":   "Owned and delivered {noun}, achieving {impact}",
    "assisted in":       "Supported delivery of {noun} by {action}",
    "participated in":   "Actively drove {noun} initiative, leading to {impact}",
    "was involved in":   "Engineered key components of {noun}, enabling {impact}",
}

IMPACT_PHRASES = [
    "improving system performance by X%",
    "reducing processing time by X hours/week",
    "increasing accuracy from X% to Y%",
    "saving $X in operational costs",
    "supporting N+ users / requests per day",
    "cutting deployment time by X%",
]


# ─────────────────────────────────────────────
# Sentence Extraction
# ─────────────────────────────────────────────

def _extract_bullet_lines(text: str) -> list[str]:
    """Extract resume bullet/sentence lines likely to be experience descriptions."""
    lines = []
    for line in text.split("\n"):
        line = line.strip()
        line = re.sub(r"^[•\-\*▪▶●■◆>\s]+", "", line).strip()
        # Only process lines that look like sentences (5+ words)
        if 5 <= len(line.split()) <= 50:
            lines.append(line)
    return lines


def _is_weak(line: str) -> bool:
    lower = line.lower()
    for pattern in WEAK_OPENERS:
        if re.match(pattern, lower):
            return True
    for filler in GENERIC_FILLER:
        if filler in lower:
            return True
    return False


# ─────────────────────────────────────────────
# Rule-based rewriter (no LLM needed)
# ─────────────────────────────────────────────

def _rule_based_rewrite(line: str) -> str:
    lower = line.lower()

    for weak, template in IMPROVEMENT_TEMPLATES.items():
        if weak in lower:
            noun_guess = re.sub(
                r"(worked on|helped with|responsible for|assisted in|participated in|was involved in)",
                "", lower, flags=re.IGNORECASE
            ).strip().title()
            noun_guess = noun_guess[:60] if noun_guess else "the project"
            improved = template.format(
                noun=noun_guess,
                action="implementing key features",
                impact="measurable performance gains"
            )
            return improved + " [Add specific metric]"

    # Fallback: prepend a strong verb
    import random
    verb = random.choice(STRONG_VERBS)
    return f"{verb} {line[0].lower()}{line[1:]} — quantify impact (e.g. improved X by Y%)"


# ─────────────────────────────────────────────
# LLM-powered rewriter (Groq)
# ─────────────────────────────────────────────

def _llm_rewrite_bullets(weak_lines: list[str], api_key: str) -> dict[str, str]:
    """
    Batch-rewrites weak bullet points via Groq.
    Returns {original: improved} mapping.
    """
    if not weak_lines:
        return {}

    try:
        from groq import Groq
        client = Groq(api_key=api_key)

        bullets_str = "\n".join(f"{i+1}. {l}" for i, l in enumerate(weak_lines[:10]))
        prompt = (
            "You are a professional resume coach. Rewrite each weak resume bullet point "
            "below to use a strong action verb, be specific, and suggest a quantified impact placeholder.\n"
            "Return ONLY the rewritten bullets numbered the same way. No preamble.\n\n"
            f"{bullets_str}"
        )

        resp = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,
            max_completion_tokens=800,
        )
        output = resp.choices[0].message.content.strip()
        lines_out = [re.sub(r"^\d+\.\s*", "", l).strip() for l in output.split("\n") if l.strip()]

        return {
            orig: rewritten
            for orig, rewritten in zip(weak_lines, lines_out)
            if rewritten
        }
    except Exception:
        return {}


# ─────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────

def improve_resume(resume_text: str, use_llm: bool = True) -> dict:
    """
    Analyze and improve weak resume bullet points.

    Args:
        resume_text: Full resume text
        use_llm: Whether to use Groq LLM (falls back to rule-based if unavailable)

    Returns:
        {
            "total_bullets_analyzed": int,
            "weak_count": int,
            "improvements": [
                {"original": str, "improved": str, "method": "llm" | "rule"}
            ],
            "strong_bullets": list[str],
            "generic_phrases_found": list[str],
            "overall_quality": "Strong" | "Good" | "Needs Work" | "Weak"
        }
    """
    lines = _extract_bullet_lines(resume_text)
    weak = [l for l in lines if _is_weak(l)]
    strong = [l for l in lines if not _is_weak(l)]

    generic_found = [
        p for p in GENERIC_FILLER if p in resume_text.lower()
    ]

    improvements = []

    # Try LLM first
    llm_rewrites = {}
    api_key = os.getenv("GROQ_API_KEY", "")
    if use_llm and api_key:
        llm_rewrites = _llm_rewrite_bullets(weak, api_key)

    for line in weak:
        if line in llm_rewrites:
            improvements.append({
                "original": line,
                "improved": llm_rewrites[line],
                "method": "llm"
            })
        else:
            improvements.append({
                "original": line,
                "improved": _rule_based_rewrite(line),
                "method": "rule"
            })

    total = len(lines)
    weak_pct = len(weak) / max(total, 1) * 100

    if weak_pct < 20:
        quality = "Strong"
    elif weak_pct < 40:
        quality = "Good"
    elif weak_pct < 65:
        quality = "Needs Work"
    else:
        quality = "Weak"

    return {
        "total_bullets_analyzed": total,
        "weak_count": len(weak),
        "improvements": improvements,
        "strong_bullets": strong[:6],
        "generic_phrases_found": generic_found,
        "overall_quality": quality,
    }
