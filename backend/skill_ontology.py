"""
skill_ontology.py — Skill Ontology + Related Skill Detection
Defines a hierarchical skill knowledge graph.
Detects partial matches even when exact keyword is absent.
Example: "PyTorch" + "CNN" → infers "Deep Learning"
"""

from sklearn.metrics.pairwise import cosine_similarity

try:
    from .semantic_matcher import get_model, _get_embedding
except ImportError:
    from semantic_matcher import get_model, _get_embedding


# ─────────────────────────────────────────────
# Skill Ontology Graph
# Format: parent_skill → list of child/related skills
# Extend freely — no code changes needed
# ─────────────────────────────────────────────

ONTOLOGY: dict[str, dict] = {
    "machine learning": {
        "aliases": ["ml", "statistical learning", "predictive modeling"],
        "children": ["deep learning", "supervised learning", "unsupervised learning",
                     "reinforcement learning", "feature engineering", "model evaluation"],
        "implied_by": ["scikit-learn", "xgboost", "lightgbm", "random forest",
                       "gradient boosting", "regression", "classification", "clustering"],
    },
    "deep learning": {
        "aliases": ["neural networks", "ann", "dnn"],
        "children": ["computer vision", "nlp", "transformers", "generative ai"],
        "implied_by": ["pytorch", "tensorflow", "keras", "cnn", "rnn", "lstm",
                       "convolutional", "backpropagation", "attention mechanism"],
    },
    "computer vision": {
        "aliases": ["cv", "image processing"],
        "children": ["object detection", "image segmentation", "face recognition"],
        "implied_by": ["opencv", "yolo", "resnet", "vgg", "efficientnet",
                       "image classification", "bounding box", "coco dataset"],
    },
    "nlp": {
        "aliases": ["natural language processing", "text processing"],
        "children": ["text classification", "named entity recognition", "sentiment analysis",
                     "machine translation", "question answering"],
        "implied_by": ["bert", "gpt", "spacy", "nltk", "hugging face", "tokenization",
                       "word embeddings", "transformers", "llm"],
    },
    "llm": {
        "aliases": ["large language models", "foundation models", "generative ai"],
        "children": ["prompt engineering", "rag", "fine-tuning", "agents"],
        "implied_by": ["openai", "gpt-4", "claude", "llama", "mistral",
                       "langchain", "llama-index", "vector database", "embeddings"],
    },
    "data engineering": {
        "aliases": ["data pipelines", "etl"],
        "children": ["stream processing", "batch processing", "data warehousing"],
        "implied_by": ["apache spark", "kafka", "airflow", "dbt", "bigquery",
                       "snowflake", "hadoop", "flink", "hive"],
    },
    "cloud": {
        "aliases": ["cloud computing", "cloud infrastructure"],
        "children": ["aws", "azure", "gcp", "serverless", "cloud architecture"],
        "implied_by": ["ec2", "s3", "lambda", "cloudformation", "azure devops",
                       "gke", "cloud run", "iam", "vpc", "load balancer"],
    },
    "devops": {
        "aliases": ["development operations", "platform engineering"],
        "children": ["ci/cd", "infrastructure as code", "monitoring", "container orchestration"],
        "implied_by": ["docker", "kubernetes", "terraform", "ansible", "jenkins",
                       "github actions", "helm", "prometheus", "grafana"],
    },
    "backend development": {
        "aliases": ["server-side", "api development"],
        "children": ["rest api", "graphql", "microservices", "databases"],
        "implied_by": ["fastapi", "django", "flask", "express", "spring",
                       "postgresql", "redis", "mongodb", "celery", "rabbitmq"],
    },
    "frontend development": {
        "aliases": ["ui development", "web development"],
        "children": ["react", "vue", "angular", "responsive design", "accessibility"],
        "implied_by": ["javascript", "typescript", "nextjs", "redux", "tailwind",
                       "webpack", "babel", "html5", "css3", "figma"],
    },
    "data analysis": {
        "aliases": ["analytics", "exploratory data analysis", "eda"],
        "children": ["visualization", "statistical analysis", "a/b testing"],
        "implied_by": ["pandas", "numpy", "matplotlib", "seaborn", "plotly",
                       "tableau", "power bi", "excel", "sql", "jupyter"],
    },
    "security": {
        "aliases": ["cybersecurity", "information security"],
        "children": ["network security", "application security", "cloud security",
                     "identity management", "penetration testing"],
        "implied_by": ["owasp", "siem", "firewall", "zero trust", "oauth",
                       "ssl", "encryption", "vulnerability assessment", "soc"],
    },
}


# ─────────────────────────────────────────────
# Inference Engine
# ─────────────────────────────────────────────

def _normalize(text: str) -> str:
    return text.lower().strip()


def infer_skills_from_ontology(
    resume_text: str,
    target_skills: list[str],
    semantic_threshold: float = 0.38,
) -> dict:
    """
    For each target skill, check if resume implies it via:
    1. Exact / alias match
    2. Child skill presence
    3. 'Implied_by' indicator presence
    4. Semantic embedding similarity (fallback)

    Returns:
        {
            "inferred_matches": [
                {
                    "skill": str,
                    "match_type": "exact" | "alias" | "child" | "implied" | "semantic",
                    "evidence": str,        # what triggered the match
                    "confidence": float     # 0.0–1.0
                }
            ],
            "ontology_gaps": list[str],   # skills not inferred at all
        }
    """
    resume_lower = _normalize(resume_text)
    inferred = []
    gaps = []

    for skill in target_skills:
        skill_lower = _normalize(skill)
        result = _check_skill(skill_lower, resume_lower, semantic_threshold)
        if result:
            inferred.append({"skill": skill, **result})
        else:
            gaps.append(skill)

    return {
        "inferred_matches": inferred,
        "ontology_gaps": gaps,
    }


def _check_skill(skill: str, resume_lower: str, threshold: float) -> dict | None:
    import re

    # ── 1. Exact word boundary ──
    if re.search(r"\b" + re.escape(skill) + r"\b", resume_lower):
        return {"match_type": "exact", "evidence": skill, "confidence": 1.0}

    # ── 2. Ontology-based checks ──
    ontology_entry = ONTOLOGY.get(skill)
    if ontology_entry:
        # 2a. Alias
        for alias in ontology_entry.get("aliases", []):
            if re.search(r"\b" + re.escape(alias) + r"\b", resume_lower):
                return {"match_type": "alias", "evidence": alias, "confidence": 0.95}

        # 2b. Child skills
        for child in ontology_entry.get("children", []):
            if re.search(r"\b" + re.escape(child.lower()) + r"\b", resume_lower):
                return {"match_type": "child", "evidence": child, "confidence": 0.80}

        # 2c. Implied-by indicators
        for indicator in ontology_entry.get("implied_by", []):
            if re.search(r"\b" + re.escape(indicator.lower()) + r"\b", resume_lower):
                return {"match_type": "implied", "evidence": indicator, "confidence": 0.70}

    # ── 3. Reverse lookup — check if skill implied by any ontology node ──
    for parent, entry in ONTOLOGY.items():
        if skill in [c.lower() for c in entry.get("children", [])]:
            if re.search(r"\b" + re.escape(parent) + r"\b", resume_lower):
                return {"match_type": "implied", "evidence": f"via {parent}", "confidence": 0.65}
        if skill in [a.lower() for a in entry.get("aliases", [])]:
            if re.search(r"\b" + re.escape(parent) + r"\b", resume_lower):
                return {"match_type": "alias", "evidence": f"via {parent}", "confidence": 0.75}

    # ── 4. Semantic fallback ──
    try:
        resume_emb = _get_embedding(resume_lower[:2000]).reshape(1, -1)
        skill_emb = _get_embedding(skill).reshape(1, -1)
        from sklearn.metrics.pairwise import cosine_similarity
        sim = float(cosine_similarity(resume_emb, skill_emb)[0][0])
        if sim >= threshold:
            return {"match_type": "semantic", "evidence": f"similarity={sim:.2f}", "confidence": round(sim, 2)}
    except Exception:
        pass

    return None


# ─────────────────────────────────────────────
# Skill Relationship Explorer
# ─────────────────────────────────────────────

def get_skill_family(skill: str) -> dict:
    """
    Return the full ontology family for a given skill:
    parent, siblings, children, implied_by indicators.
    """
    skill_lower = skill.lower()
    # Direct match
    if skill_lower in ONTOLOGY:
        entry = ONTOLOGY[skill_lower]
        return {
            "skill": skill,
            "parent": None,
            "aliases": entry.get("aliases", []),
            "children": entry.get("children", []),
            "implied_by": entry.get("implied_by", []),
        }

    # Check if it's a child of something
    for parent, entry in ONTOLOGY.items():
        if skill_lower in [c.lower() for c in entry.get("children", [])]:
            return {
                "skill": skill,
                "parent": parent,
                "aliases": [],
                "children": [],
                "implied_by": entry.get("implied_by", []),
            }

    return {"skill": skill, "parent": None, "aliases": [], "children": [], "implied_by": []}
