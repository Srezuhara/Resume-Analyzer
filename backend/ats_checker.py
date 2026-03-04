"""
ats_checker.py — ATS Compatibility Checker
Simulates ATS parsing: keyword density, section structure,
formatting heuristics, length, and actionability checks.
"""

import re
from collections import Counter


# ─────────────────────────────────────────────
# Section Detector
# ─────────────────────────────────────────────

SECTION_KEYWORDS = {
    "contact":     ["email", "phone", "linkedin", "github", "address"],
    "summary":     ["summary", "objective", "profile", "about"],
    "skills":      ["skills", "technical skills", "core competencies", "technologies"],
    "experience":  ["experience", "work experience", "employment", "career"],
    "education":   ["education", "academic", "degree", "university", "college"],
    "projects":    ["projects", "personal projects", "key projects", "portfolio"],
    "certifications": ["certification", "certified", "certificate", "license"],
}

def _detect_sections(text: str) -> dict[str, bool]:
    lower = text.lower()
    return {
        section: any(kw in lower for kw in kws)
        for section, kws in SECTION_KEYWORDS.items()
    }


# ─────────────────────────────────────────────
# Keyword Density
# ─────────────────────────────────────────────

def _extract_jd_keywords(jd_text: str, top_n: int = 30) -> list[str]:
    """Extract meaningful keywords from JD by frequency, ignoring stopwords."""
    STOPWORDS = {
        "the","and","for","with","that","this","are","you","will","from",
        "have","your","our","job","work","role","team","able","must","also",
        "their","experience","strong","good","knowledge","understanding","using",
        "ability","excellent","etc","can","may","well","use","new","all","any",
        "not","but","its","has","had","was","were","been","being","into","over",
        "more","some","such","than","them","then","they","through","when","which",
        "who","how","what","where","why","both","each","few","most","other",
        "same","after","before","between","during","without","within","about",
        "against","along","among","around","because","before","behind","below",
        "beside","between","beyond","during","except","inside","outside","since",
        "toward","under","unless","until","upon","while","per","via",
    }
    words = re.findall(r"[a-z][a-z+#.\-]{1,}", jd_text.lower())
    filtered = [w for w in words if w not in STOPWORDS and len(w) > 2]
    counts = Counter(filtered)
    return [w for w, _ in counts.most_common(top_n)]


def _keyword_density(resume_text: str, keywords: list[str]) -> dict:
    lower = resume_text.lower()
    present = [kw for kw in keywords if re.search(r"\b" + re.escape(kw) + r"\b", lower)]
    missing = [kw for kw in keywords if kw not in present]
    density_score = round(len(present) / max(len(keywords), 1) * 100, 1)
    return {"present": present, "missing": missing, "density_score": density_score}


# ─────────────────────────────────────────────
# Formatting Checks
# ─────────────────────────────────────────────

def _formatting_checks(text: str) -> list[str]:
    issues = []
    # Tables / columns: detected by excessive whitespace patterns
    if re.search(r"[ ]{5,}", text):
        issues.append("Possible multi-column layout — ATS may misread column-based resumes.")
    # Headers / footers with page numbers
    if re.search(r"page \d of \d", text.lower()):
        issues.append("Page numbers detected — remove headers/footers for ATS compliance.")
    # Special characters
    if re.search(r"[★◆▶●■□▪]", text):
        issues.append("Non-standard bullet characters detected — use plain hyphens or dashes.")
    # ALL CAPS headers (common but can confuse parsers)
    caps_lines = [l for l in text.split("\n") if l.isupper() and len(l.split()) > 2]
    if len(caps_lines) > 3:
        issues.append("Multiple ALL-CAPS lines detected — ATS parsers may skip them.")
    # Missing email
    if not re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text):
        issues.append("No email address detected — contact info is mandatory for ATS.")
    return issues


# ─────────────────────────────────────────────
# Length Check
# ─────────────────────────────────────────────

def _length_check(text: str) -> dict:
    word_count = len(text.split())
    pages_est = round(word_count / 400, 1)
    issues = []
    suggestion = ""
    if word_count < 200:
        issues.append("Resume is very short (< 200 words) — add more detail.")
        suggestion = "Expand experience and skills sections."
    elif word_count > 1200:
        issues.append(f"Resume may be too long (~{pages_est} pages) — ATS prefers 1–2 pages.")
        suggestion = "Trim older or irrelevant experience to stay under 700 words."
    return {
        "word_count": word_count,
        "estimated_pages": pages_est,
        "issues": issues,
        "suggestion": suggestion,
    }


# ─────────────────────────────────────────────
# Action Verb Check
# ─────────────────────────────────────────────

WEAK_PHRASES = [
    "responsible for", "worked on", "helped with", "assisted in",
    "was involved in", "participated in", "supported the", "contributed to",
    "part of the team", "worked as", "duties included",
]

STRONG_VERBS = [
    "developed", "built", "designed", "led", "managed", "implemented",
    "optimized", "reduced", "increased", "deployed", "architected",
    "automated", "delivered", "launched", "streamlined", "mentored",
    "established", "spearheaded", "transformed", "engineered",
]

def _action_verb_check(text: str) -> dict:
    lower = text.lower()
    weak_found = [p for p in WEAK_PHRASES if p in lower]
    strong_found = [v for v in STRONG_VERBS if re.search(r"\b" + v + r"\b", lower)]
    issues = []
    if weak_found:
        issues.append(f"Weak phrasing detected: {', '.join(weak_found[:3])}. Replace with strong action verbs.")
    return {
        "weak_phrases": weak_found,
        "strong_verbs_present": strong_found,
        "issues": issues,
    }


# ─────────────────────────────────────────────
# Quantification Check
# ─────────────────────────────────────────────

def _quantification_check(text: str) -> dict:
    # Look for numbers, percentages, dollar amounts, ratios
    numbers = re.findall(r"\b\d+[%x]?\b|\$\d+|\d+\+", text)
    has_metrics = len(numbers) >= 3
    return {
        "metric_count": len(numbers),
        "has_sufficient_metrics": has_metrics,
        "issue": None if has_metrics else "Few or no quantified achievements — add numbers/percentages to bullet points.",
    }


# ─────────────────────────────────────────────
# Main public function
# ─────────────────────────────────────────────

def check_ats_compatibility(resume_text: str, jd_text: str = "") -> dict:
    """
    Full ATS compatibility analysis.

    Args:
        resume_text: Raw resume text (not lowercased — preserve for formatting checks)
        jd_text: Optional job description for keyword extraction

    Returns:
        {
            "ats_score": int (0-100),
            "sections_found": dict,
            "sections_missing": list,
            "keyword_density": dict,
            "formatting_issues": list,
            "length_info": dict,
            "action_verb_analysis": dict,
            "quantification": dict,
            "all_issues": list[str],
            "suggestions": list[str],
        }
    """
    sections = _detect_sections(resume_text)
    critical_sections = ["skills", "experience", "education"]
    sections_missing = [s for s in critical_sections if not sections[s]]

    jd_keywords = _extract_jd_keywords(jd_text, top_n=25) if jd_text else []
    keyword_info = _keyword_density(resume_text, jd_keywords) if jd_keywords else {
        "present": [], "missing": [], "density_score": 0
    }

    fmt_issues = _formatting_checks(resume_text)
    length_info = _length_check(resume_text)
    action_info = _action_verb_check(resume_text)
    quant_info  = _quantification_check(resume_text)

    # ── Score computation ──
    score = 100

    # Section penalties
    score -= len(sections_missing) * 12

    # Keyword density (only if JD provided)
    if jd_keywords:
        kd = keyword_info["density_score"]
        if kd < 40:
            score -= 20
        elif kd < 60:
            score -= 10
        elif kd < 75:
            score -= 5

    # Formatting issues
    score -= len(fmt_issues) * 6

    # Length issues
    score -= len(length_info["issues"]) * 5

    # Weak phrasing
    score -= min(len(action_info["weak_phrases"]) * 4, 15)

    # No quantification
    if not quant_info["has_sufficient_metrics"]:
        score -= 8

    score = max(0, min(100, round(score)))

    # ── Aggregate issues and suggestions ──
    all_issues = (
        [f"Missing section: {s}" for s in sections_missing]
        + fmt_issues
        + length_info["issues"]
        + action_info["issues"]
        + ([quant_info["issue"]] if quant_info["issue"] else [])
    )

    suggestions = _build_suggestions(sections_missing, keyword_info, fmt_issues, action_info, quant_info)

    return {
        "ats_score": score,
        "sections_found": sections,
        "sections_missing": sections_missing,
        "keyword_density": keyword_info,
        "formatting_issues": fmt_issues,
        "length_info": length_info,
        "action_verb_analysis": action_info,
        "quantification": quant_info,
        "all_issues": all_issues,
        "suggestions": suggestions,
    }


def _build_suggestions(missing_sections, kw_info, fmt_issues, action_info, quant_info) -> list[str]:
    s = []
    if missing_sections:
        s.append(f"Add clearly labeled {', '.join(missing_sections)} section(s) with standard headings.")
    if kw_info.get("missing"):
        top_missing = kw_info["missing"][:5]
        s.append(f"Incorporate these JD keywords: {', '.join(top_missing)}.")
    if fmt_issues:
        s.append("Use a single-column, plain-text-compatible layout for maximum ATS readability.")
    if action_info.get("weak_phrases"):
        s.append("Replace passive/weak phrases with strong action verbs (e.g. 'Developed', 'Automated', 'Led').")
    if not quant_info.get("has_sufficient_metrics"):
        s.append("Add quantified impact to bullet points: numbers, percentages, timeframes.")
    if not s:
        s.append("Resume is well-optimized for ATS. Keep keywords aligned with each specific role.")
    return s
