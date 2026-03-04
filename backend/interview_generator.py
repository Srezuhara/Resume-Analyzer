"""
interview_generator.py — Interview Question Generator
Generates technical, project-based, and behavioral questions
from skills and experience detected in a resume.
Uses Groq LLM when available; rule-based bank as fallback.
"""

import re
import os
import json


# ─────────────────────────────────────────────
# Static Question Bank (fallback)
# ─────────────────────────────────────────────

TECHNICAL_BANK: dict[str, list[str]] = {
    "python": [
        "Explain the difference between a list and a tuple in Python.",
        "How does Python's GIL affect multi-threaded performance?",
        "What are decorators and how would you implement one?",
    ],
    "machine learning": [
        "Explain the bias-variance tradeoff.",
        "How would you handle a highly imbalanced dataset?",
        "What is cross-validation and why is it important?",
    ],
    "deep learning": [
        "How does backpropagation work mathematically?",
        "What is the vanishing gradient problem and how do you address it?",
        "Compare batch normalization vs layer normalization.",
    ],
    "sql": [
        "What is the difference between INNER JOIN and LEFT JOIN?",
        "Explain window functions with an example.",
        "How would you optimize a slow-running query?",
    ],
    "docker": [
        "What is the difference between a Docker image and a container?",
        "How do you reduce Docker image size in production?",
        "Explain Docker networking modes.",
    ],
    "react": [
        "Explain the virtual DOM and how it improves performance.",
        "What are React hooks and when would you use useEffect?",
        "Describe the difference between controlled and uncontrolled components.",
    ],
    "fastapi": [
        "How does FastAPI handle async requests compared to Flask?",
        "Explain dependency injection in FastAPI.",
        "How would you implement background tasks in FastAPI?",
    ],
    "kubernetes": [
        "What is the difference between a Pod, Deployment, and Service?",
        "How does Kubernetes handle rolling updates?",
        "Explain horizontal pod autoscaling.",
    ],
    "default": [
        "Walk me through a challenging technical problem you solved.",
        "How do you stay current with new technologies in your field?",
        "Describe your approach to debugging a production issue.",
    ],
}

BEHAVIORAL_BANK = [
    "Tell me about a time you had to learn a new technology quickly under pressure.",
    "Describe a situation where you disagreed with a technical decision. What did you do?",
    "Give an example of a project that failed. What did you learn?",
    "Tell me about the most complex system you've designed or contributed to.",
    "Describe how you handle competing priorities when multiple deadlines overlap.",
    "Tell me about a time you mentored or helped a colleague.",
    "Give an example of improving a process or workflow in your team.",
    "Tell me about a time you received critical feedback. How did you respond?",
]

PROJECT_PROMPTS = [
    "Walk me through the architecture of {project} from end to end.",
    "What was the hardest technical challenge in {project} and how did you resolve it?",
    "How did you test and validate the correctness of {project}?",
    "If you had to rebuild {project} from scratch, what would you do differently?",
    "How did you measure success or performance for {project}?",
]


# ─────────────────────────────────────────────
# Resume Mining
# ─────────────────────────────────────────────

def _extract_detected_skills(resume_text: str, top_skills_from_db: list[str]) -> list[str]:
    lower = resume_text.lower()
    return [s for s in top_skills_from_db if re.search(r"\b" + re.escape(s.lower()) + r"\b", lower)]


def _extract_projects(resume_text: str) -> list[str]:
    """Heuristic: extract likely project names from resume."""
    project_section_match = re.search(
        r"(projects?|portfolio)[:\s]*\n(.*?)(?=\n[A-Z][A-Z\s]{2,}:|\Z)",
        resume_text, re.IGNORECASE | re.DOTALL
    )
    projects = []
    if project_section_match:
        section = project_section_match.group(2)
        # Lines that look like project titles (2-6 words, title case or short)
        for line in section.split("\n"):
            line = line.strip()
            if 2 <= len(line.split()) <= 7 and not line.startswith(("•", "-", "*")):
                if any(c.isupper() for c in line):
                    projects.append(line[:60])
    return projects[:4]


# ─────────────────────────────────────────────
# LLM Generator
# ─────────────────────────────────────────────

def _llm_generate_questions(skills: list[str], projects: list[str], api_key: str) -> dict:
    """Use Groq to generate targeted questions from detected skills/projects."""
    try:
        from groq import Groq
        client = Groq(api_key=api_key)

        skills_str = ", ".join(skills[:8]) if skills else "general software engineering"
        projects_str = "; ".join(projects[:3]) if projects else "none listed"

        prompt = (
            f"Generate interview questions for a candidate with these skills: {skills_str}.\n"
            f"Projects found: {projects_str}.\n\n"
            "Return a JSON object (no markdown) with exactly these keys:\n"
            '{"technical": [5 questions], "project": [3 questions], "behavioral": [3 questions]}\n'
            "Questions must be specific to the skills listed. Be concise."
        )

        resp = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_completion_tokens=900,
        )
        raw = resp.choices[0].message.content.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        return json.loads(raw)
    except Exception:
        return {}


# ─────────────────────────────────────────────
# Rule-based Generator
# ─────────────────────────────────────────────

def _rule_based_questions(skills: list[str], projects: list[str]) -> dict:
    technical = []
    seen = set()
    for skill in skills:
        bank = TECHNICAL_BANK.get(skill.lower(), [])
        for q in bank:
            if q not in seen:
                technical.append(q)
                seen.add(q)
        if len(technical) >= 8:
            break

    # Add defaults if not enough
    for q in TECHNICAL_BANK["default"]:
        if q not in seen and len(technical) < 6:
            technical.append(q)

    project_qs = []
    for p in projects[:2]:
        for tmpl in PROJECT_PROMPTS[:3]:
            project_qs.append(tmpl.format(project=f"your {p} project"))
    if not project_qs:
        project_qs = [t.format(project="your most recent project") for t in PROJECT_PROMPTS[:3]]

    return {
        "technical": technical[:6],
        "project": project_qs[:4],
        "behavioral": BEHAVIORAL_BANK[:4],
    }


# ─────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────

def generate_interview_questions(
    resume_text: str,
    detected_skills: list[str],
    use_llm: bool = True,
) -> dict:
    """
    Generate categorized interview questions from a resume.

    Args:
        resume_text: Full resume text
        detected_skills: Skills already detected by skill_extractor
        use_llm: Whether to use Groq LLM

    Returns:
        {
            "technical": list[str],
            "project": list[str],
            "behavioral": list[str],
            "skills_used": list[str],
            "projects_detected": list[str],
            "source": "llm" | "rule-based"
        }
    """
    projects = _extract_projects(resume_text)
    skills_for_q = detected_skills[:10] if detected_skills else []

    api_key = os.getenv("GROQ_API_KEY", "")
    questions = {}
    source = "rule-based"

    if use_llm and api_key:
        questions = _llm_generate_questions(skills_for_q, projects, api_key)
        if questions:
            source = "llm"

    if not questions:
        questions = _rule_based_questions(skills_for_q, projects)

    return {
        "technical": questions.get("technical", []),
        "project": questions.get("project", []),
        "behavioral": questions.get("behavioral", []),
        "skills_used": skills_for_q,
        "projects_detected": projects,
        "source": source,
    }
