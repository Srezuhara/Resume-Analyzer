"""
career_recommender.py — Career Path Recommendation Engine
Analyzes matched skills and semantic embeddings to recommend
best-fit career paths and gap-closing skill roadmaps.
"""

import json
import os
import re
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

try:
    from .semantic_matcher import get_model, _get_embedding
except ImportError:
    from semantic_matcher import get_model, _get_embedding


# ─────────────────────────────────────────────
# Career Path Definitions
# Extend by adding entries — no code changes needed
# ─────────────────────────────────────────────

CAREER_PATHS = [
    {
        "title": "Data Scientist",
        "icon": "📊",
        "category": "AI & Data",
        "description": "Extract insights from complex data and build predictive models.",
        "core_skills": ["python", "machine learning", "statistics", "pandas", "numpy", "data analysis"],
        "growth_skills": ["deep learning", "spark", "mlops", "feature engineering", "sql"],
        "avg_salary": "$110k–$160k",
        "demand": "Very High",
        "profile_text": "python statistics machine learning data analysis modeling pandas",
    },
    {
        "title": "Machine Learning Engineer",
        "icon": "🤖",
        "category": "AI & Data",
        "description": "Design and deploy ML systems at production scale.",
        "core_skills": ["python", "machine learning", "deep learning", "mlops", "docker"],
        "growth_skills": ["kubernetes", "pytorch", "ray", "feature engineering", "a/b testing"],
        "avg_salary": "$130k–$185k",
        "demand": "Very High",
        "profile_text": "machine learning deep learning model deployment mlops production pipeline",
    },
    {
        "title": "AI/LLM Engineer",
        "icon": "🧠",
        "category": "AI & Data",
        "description": "Build applications powered by large language models and generative AI.",
        "core_skills": ["python", "llm", "prompt engineering", "langchain", "openai api"],
        "growth_skills": ["rag", "vector databases", "fine-tuning", "embeddings", "agents"],
        "avg_salary": "$140k–$200k",
        "demand": "Explosive",
        "profile_text": "large language models llm prompt rag retrieval generation openai langchain embeddings",
    },
    {
        "title": "Data Engineer",
        "icon": "🔢",
        "category": "AI & Data",
        "description": "Build and maintain data pipelines and warehouse infrastructure.",
        "core_skills": ["python", "sql", "spark", "etl", "data pipelines"],
        "growth_skills": ["airflow", "kafka", "dbt", "bigquery", "snowflake"],
        "avg_salary": "$110k–$160k",
        "demand": "High",
        "profile_text": "data pipelines etl sql spark warehouse ingestion transformation",
    },
    {
        "title": "Backend Developer",
        "icon": "⚙️",
        "category": "Software Engineering",
        "description": "Build robust server-side APIs and services.",
        "core_skills": ["python", "fastapi", "sql", "rest api", "databases"],
        "growth_skills": ["docker", "redis", "postgresql", "microservices", "authentication"],
        "avg_salary": "$100k–$150k",
        "demand": "High",
        "profile_text": "backend api server database rest microservices authentication fastapi",
    },
    {
        "title": "Frontend Developer",
        "icon": "🎨",
        "category": "Software Engineering",
        "description": "Build responsive and interactive user interfaces.",
        "core_skills": ["javascript", "react", "html", "css", "typescript"],
        "growth_skills": ["nextjs", "tailwind", "redux", "jest", "accessibility"],
        "avg_salary": "$90k–$140k",
        "demand": "High",
        "profile_text": "frontend react javascript typescript ui components css responsive design",
    },
    {
        "title": "DevOps Engineer",
        "icon": "🔧",
        "category": "Infrastructure",
        "description": "Automate and optimize software delivery pipelines.",
        "core_skills": ["docker", "kubernetes", "linux", "ci/cd", "bash scripting"],
        "growth_skills": ["terraform", "aws", "ansible", "prometheus", "grafana"],
        "avg_salary": "$110k–$160k",
        "demand": "High",
        "profile_text": "devops ci cd pipeline automation docker kubernetes infrastructure deployment",
    },
    {
        "title": "Cloud Architect",
        "icon": "☁️",
        "category": "Infrastructure",
        "description": "Design scalable, secure cloud infrastructure solutions.",
        "core_skills": ["aws", "cloud architecture", "networking", "security", "terraform"],
        "growth_skills": ["azure", "gcp", "kubernetes", "serverless", "cost optimization"],
        "avg_salary": "$130k–$190k",
        "demand": "Very High",
        "profile_text": "cloud aws azure gcp infrastructure architecture networking security serverless",
    },
    {
        "title": "Cybersecurity Engineer",
        "icon": "🔐",
        "category": "Security",
        "description": "Protect systems and data from threats and vulnerabilities.",
        "core_skills": ["network security", "penetration testing", "linux", "cryptography"],
        "growth_skills": ["siem", "incident response", "cloud security", "zero trust"],
        "avg_salary": "$110k–$170k",
        "demand": "Very High",
        "profile_text": "security penetration testing vulnerability network firewall cryptography threat",
    },
    {
        "title": "Product Manager",
        "icon": "📋",
        "category": "Product",
        "description": "Define product vision and coordinate cross-functional teams.",
        "core_skills": ["product strategy", "roadmapping", "user research", "agile"],
        "growth_skills": ["data analysis", "sql", "a/b testing", "figma", "okrs"],
        "avg_salary": "$110k–$165k",
        "demand": "High",
        "profile_text": "product roadmap strategy user research agile stakeholder prioritization launch",
    },
]


# ─────────────────────────────────────────────
# Skill-overlap scorer
# ─────────────────────────────────────────────

def _skill_overlap(resume_skills: list[str], path_skills: list[str]) -> float:
    if not path_skills:
        return 0.0
    resume_lower = {s.lower() for s in resume_skills}
    matches = sum(1 for s in path_skills if s.lower() in resume_lower)
    return round(matches / len(path_skills) * 100, 1)


# ─────────────────────────────────────────────
# Semantic scorer (profile text embedding)
# ─────────────────────────────────────────────

def _semantic_score(resume_text: str, path: dict) -> float:
    model = get_model()
    r_emb = _get_embedding(resume_text[:2000].lower()).reshape(1, -1)
    p_emb = _get_embedding(path["profile_text"]).reshape(1, -1)
    sim = float(cosine_similarity(r_emb, p_emb)[0][0])
    return round(min(sim * 150, 100), 1)


# ─────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────

def recommend_career_paths(
    resume_text: str,
    matched_skills: list[str],
    top_n: int = 5,
) -> dict:
    """
    Recommend career paths based on resume skills + semantic similarity.

    Returns:
        {
            "recommendations": [
                {
                    "title", "icon", "category", "description",
                    "composite_score": float,         # 0-100
                    "skill_overlap": float,            # % core skills matched
                    "semantic_score": float,
                    "matched_core": list[str],
                    "skill_gaps": list[str],           # missing core skills
                    "growth_path": list[str],          # next skills to learn
                    "avg_salary": str,
                    "demand": str,
                }
            ],
            "top_recommendation": dict,
            "resume_strengths": list[str],       # top matched skills
        }
    """
    results = []

    for path in CAREER_PATHS:
        overlap = _skill_overlap(matched_skills, path["core_skills"])
        semantic = _semantic_score(resume_text, path)

        # Composite: 60% skill overlap, 40% semantic
        composite = round(overlap * 0.6 + semantic * 0.4, 1)

        matched_core = [
            s for s in path["core_skills"]
            if s.lower() in {ms.lower() for ms in matched_skills}
        ]
        skill_gaps = [
            s for s in path["core_skills"]
            if s.lower() not in {ms.lower() for ms in matched_skills}
        ]

        results.append({
            "title": path["title"],
            "icon": path["icon"],
            "category": path["category"],
            "description": path["description"],
            "composite_score": composite,
            "skill_overlap": overlap,
            "semantic_score": semantic,
            "matched_core": matched_core,
            "skill_gaps": skill_gaps,
            "growth_path": path["growth_skills"][:5],
            "avg_salary": path["avg_salary"],
            "demand": path["demand"],
        })

    results.sort(key=lambda x: x["composite_score"], reverse=True)

    # Resume strengths = top matched skills by frequency across top paths
    top_matches = []
    for r in results[:3]:
        top_matches.extend(r["matched_core"])
    strength_counter: dict[str, int] = {}
    for s in top_matches:
        strength_counter[s] = strength_counter.get(s, 0) + 1
    strengths = sorted(strength_counter, key=lambda x: -strength_counter[x])[:6]

    return {
        "recommendations": results[:top_n],
        "top_recommendation": results[0] if results else None,
        "resume_strengths": strengths,
    }
