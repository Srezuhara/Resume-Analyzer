from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import hashlib
import functools

# Load model once at module level — avoids repeated loading overhead
_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


# Simple in-memory embedding cache keyed by text hash
_embedding_cache: dict = {}


def _get_embedding(text: str) -> np.ndarray:
    """Cached embedding lookup."""
    key = hashlib.md5(text.encode()).hexdigest()
    if key not in _embedding_cache:
        model = get_model()
        _embedding_cache[key] = model.encode([text])[0]
    return _embedding_cache[key]


def semantic_skill_match(resume_text: str, skills: list, threshold: float = 0.40) -> list:
    """
    Batch semantic similarity matching between resume text and a list of skills.
    Uses cosine similarity on sentence embeddings.

    Args:
        resume_text: Full lowercased resume text.
        skills: List of skill strings to evaluate.
        threshold: Minimum cosine similarity score to count as a match.

    Returns:
        List of skills that semantically match the resume.
    """
    if not skills:
        return []

    model = get_model()
    resume_embedding = _get_embedding(resume_text).reshape(1, -1)

    # Batch encode all skills at once for efficiency
    skill_embeddings = model.encode(skills)
    similarities = cosine_similarity(resume_embedding, skill_embeddings)[0]

    matched = [
        skill for skill, score in zip(skills, similarities)
        if score >= threshold
    ]
    return matched


def get_skill_similarity_scores(resume_text: str, skills: list) -> dict:
    """
    Returns a dict of {skill: similarity_score} for analysis/debugging.
    """
    if not skills:
        return {}

    model = get_model()
    resume_embedding = _get_embedding(resume_text).reshape(1, -1)
    skill_embeddings = model.encode(skills)
    similarities = cosine_similarity(resume_embedding, skill_embeddings)[0]

    return {skill: round(float(score), 4) for skill, score in zip(skills, similarities)}