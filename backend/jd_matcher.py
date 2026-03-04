"""
jd_matcher.py — Resume vs Job Description RAG Matching
Generates embeddings for resume + JD, stores in FAISS,
retrieves top-k relevant sections, returns structured match analysis.
"""

import re
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Reuse shared model singleton from semantic_matcher
try:
    from .semantic_matcher import get_model, _get_embedding
except ImportError:
    from semantic_matcher import get_model, _get_embedding


# ─────────────────────────────────────────────
# Text Chunking
# ─────────────────────────────────────────────

def _chunk_text(text: str, max_words: int = 80, overlap: int = 20) -> list[str]:
    """
    Split text into overlapping word-level chunks for embedding.
    Overlap ensures boundary context is not lost.
    """
    words = text.split()
    chunks = []
    step = max_words - overlap
    for i in range(0, len(words), step):
        chunk = " ".join(words[i : i + max_words])
        if chunk.strip():
            chunks.append(chunk.strip())
    return chunks


# ─────────────────────────────────────────────
# FAISS-free vector store (pure numpy)
# lightweight — no extra install required
# ─────────────────────────────────────────────

class _NumpyVectorStore:
    """
    Minimal in-memory vector store backed by numpy cosine similarity.
    Drop-in replacement for FAISS for portfolios without GPU/FAISS setup.
    Swap to faiss.IndexFlatIP for production scale.
    """

    def __init__(self):
        self.embeddings: np.ndarray | None = None
        self.chunks: list[str] = []

    def add(self, chunks: list[str], embeddings: np.ndarray):
        self.chunks = chunks
        self.embeddings = embeddings

    def query(self, query_embedding: np.ndarray, top_k: int = 5) -> list[dict]:
        if self.embeddings is None or len(self.chunks) == 0:
            return []
        sims = cosine_similarity(query_embedding.reshape(1, -1), self.embeddings)[0]
        top_idx = np.argsort(sims)[::-1][:top_k]
        return [
            {"chunk": self.chunks[i], "score": float(sims[i])}
            for i in top_idx
            if sims[i] > 0.15
        ]


# ─────────────────────────────────────────────
# Core public function
# ─────────────────────────────────────────────

def match_resume_to_jd(resume_text: str, jd_text: str) -> dict:
    """
    RAG-based resume vs job description matching.

    Pipeline:
        1. Chunk both documents
        2. Embed all chunks + full texts
        3. Build vector store from resume chunks
        4. Retrieve top-k resume sections most relevant to JD
        5. Compute overall semantic match score
        6. Identify matched / missing JD requirement phrases

    Returns:
        {
            "match_score": float (0-100),
            "explanation": str,
            "matched_sections": list[str],
            "matched_requirements": list[str],
            "unmatched_requirements": list[str],
            "retrieval_hits": list[{"chunk": str, "score": float}]
        }
    """
    model = get_model()

    resume_lower = resume_text.lower()
    jd_lower = jd_text.lower()

    # ── 1. Chunk ──
    resume_chunks = _chunk_text(resume_lower)
    jd_sentences = [s.strip() for s in re.split(r"[.\n•\-]", jd_lower) if len(s.strip()) > 20]

    if not resume_chunks:
        return _empty_result("Resume text is empty or too short.")
    if not jd_sentences:
        return _empty_result("Job description text is empty or too short.")

    # ── 2. Embed ──
    resume_embeddings = model.encode(resume_chunks, show_progress_bar=False)
    jd_embedding = _get_embedding(jd_lower).reshape(1, -1)

    # ── 3. Build vector store ──
    store = _NumpyVectorStore()
    store.add(resume_chunks, resume_embeddings)

    # ── 4. Retrieve top resume sections ──
    retrieval_hits = store.query(jd_embedding[0], top_k=5)
    matched_sections = [h["chunk"] for h in retrieval_hits]

    # ── 5. Overall semantic score ──
    resume_full_emb = _get_embedding(resume_lower).reshape(1, -1)
    overall_sim = float(cosine_similarity(resume_full_emb, jd_embedding)[0][0])
    match_score = round(min(overall_sim * 160, 100), 2)  # scale 0-0.62 → 0-100

    # ── 6. Requirement-level matching ──
    matched_reqs = []
    unmatched_reqs = []
    if jd_sentences:
        jd_sent_embs = model.encode(jd_sentences, show_progress_bar=False)
        for sent, sent_emb in zip(jd_sentences, jd_sent_embs):
            sims = cosine_similarity(sent_emb.reshape(1, -1), resume_embeddings)[0]
            if sims.max() >= 0.38:
                matched_reqs.append(sent)
            else:
                unmatched_reqs.append(sent)

    explanation = _build_explanation(match_score, matched_reqs, unmatched_reqs)

    return {
        "match_score": match_score,
        "explanation": explanation,
        "matched_sections": matched_sections[:3],
        "matched_requirements": matched_reqs[:8],
        "unmatched_requirements": unmatched_reqs[:8],
        "retrieval_hits": retrieval_hits,
    }


def _empty_result(reason: str) -> dict:
    return {
        "match_score": 0.0,
        "explanation": reason,
        "matched_sections": [],
        "matched_requirements": [],
        "unmatched_requirements": [],
        "retrieval_hits": [],
    }


def _build_explanation(score: float, matched: list, unmatched: list) -> str:
    pct_matched = round(len(matched) / max(len(matched) + len(unmatched), 1) * 100)
    if score >= 75:
        verdict = "Strong alignment"
    elif score >= 55:
        verdict = "Moderate alignment"
    elif score >= 35:
        verdict = "Partial alignment"
    else:
        verdict = "Weak alignment"
    return (
        f"{verdict} detected. {pct_matched}% of job description requirements "
        f"have semantically matching resume content. "
        f"{len(unmatched)} requirement(s) appear to have no clear coverage."
    )
