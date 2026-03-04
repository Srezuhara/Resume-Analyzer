"""
AI Resume Skill Gap Analyzer — FastAPI Backend v3.0
New endpoints: /jd-match, /ats-check, /improve, /interview, /career, /ontology
"""

from dotenv import load_dotenv
import os
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

import json
import tempfile
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List

from backend.resume_parser import extract_text_from_pdf, extract_resume_sections
from backend.skill_extractor import extract_skills, analyze_all_roles, get_skill_details
from backend.scorer import calculate_match_score, calculate_proficiency_tier, rank_roles

# ── New modules ──
from backend.jd_matcher import match_resume_to_jd
from backend.ats_checker import check_ats_compatibility
from backend.resume_improver import improve_resume
from backend.interview_generator import generate_interview_questions
from backend.career_recommender import recommend_career_paths
from backend.skill_ontology import infer_skills_from_ontology, get_skill_family

app = FastAPI(title="AI Resume Intelligence Platform", version="3.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

TEMP_DIR = tempfile.gettempdir()


def save_temp_file(contents: bytes, filename: str = "resume.pdf") -> str:
    path = os.path.join(TEMP_DIR, filename)
    with open(path, "wb") as f:
        f.write(contents)
    return path


# ════════════════════════════════════════════════════════
# EXISTING ENDPOINTS (unchanged)
# ════════════════════════════════════════════════════════

@app.get("/")
def home():
    return {"message": "AI Resume Intelligence Platform v3.0 🚀"}

@app.get("/health")
def health():
    return {"status": "OK", "version": "3.0.0"}

@app.get("/roles")
def get_roles():
    db_path = os.path.join(os.path.dirname(__file__), "skills_db.json")
    with open(db_path, "r", encoding="utf-8") as f:
        skills_db = json.load(f)
    roles = skills_db.get("roles", [])
    return {
        "roles": [
            {
                "title": r["title"],
                "category": r.get("category", ""),
                "icon": r.get("icon", ""),
                "description": r.get("description", ""),
                "core_count": len(r.get("core", [])),
                "optional_count": len(r.get("optional", [])),
            }
            for r in roles
        ]
    }

@app.post("/analyze")
async def analyze_resume(file: UploadFile = File(...), job_role: str = Form(...)):
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        sections = extract_resume_sections(temp_path)
        matched, missing, weighted_matched, total_weight = extract_skills(resume_text, job_role)
        match_score = calculate_match_score(weighted_matched, total_weight)
        tier = calculate_proficiency_tier(match_score)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    return {
        "job_role": job_role,
        "match_score": match_score,
        "tier": tier,
        "matched_skills": matched,
        "missing_skills": missing,
        "weighted_matched": weighted_matched,
        "total_weight": total_weight,
        "candidate": {"name": sections.get("name", ""), "email": sections.get("email", "")},
    }

@app.post("/analyze-all")
async def analyze_all(file: UploadFile = File(...)):
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        sections = extract_resume_sections(temp_path)
        ranked_results = analyze_all_roles(resume_text)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    for item in ranked_results:
        item["tier"] = calculate_proficiency_tier(item["match_score"])
    return {
        "candidate": {"name": sections.get("name", ""), "email": sections.get("email", "")},
        "best_match": ranked_results[0] if ranked_results else None,
        "all_roles": ranked_results,
        "total_roles_analyzed": len(ranked_results),
    }

@app.post("/roadmap")
async def generate_roadmap(
    file: UploadFile = File(...),
    job_role: str = Form(...),
    user_question: str = Form(default=""),
):
    from groq import Groq
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY not set in backend/.env")
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        matched, missing, weighted_matched, total_weight = extract_skills(resume_text, job_role)
        match_score = calculate_match_score(weighted_matched, total_weight)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    if not missing:
        return {"roadmap": "🎉 You already match all required skills for this role!",
                "missing_skills": [], "matched_skills": matched,
                "match_score": match_score, "job_role": job_role}
    q = user_question.strip() or "priority order, free resource per skill, 90-day plan, project idea"
    prompt = f"Job:{job_role}|Score:{match_score}%|Missing:{','.join(missing)}|Q:{q}"
    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_completion_tokens=1024,
    )
    return {
        "job_role": job_role,
        "match_score": match_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "roadmap": completion.choices[0].message.content,
    }

@app.post("/skill-detail")
async def skill_detail(file: UploadFile = File(...), job_role: str = Form(...)):
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        details = get_skill_details(resume_text, job_role)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    return details

@app.post("/benchmark")
async def benchmark_resumes(files: List[UploadFile] = File(...), job_role: str = Form(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")
    if len(files) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 resumes per benchmark.")
    db_path = os.path.join(os.path.dirname(__file__), "skills_db.json")
    with open(db_path, "r", encoding="utf-8") as f:
        skills_db = json.load(f)
    roles = skills_db.get("roles", [])
    role_data = next((r for r in roles if r["title"] == job_role), None)
    if not role_data:
        raise HTTPException(status_code=404, detail=f"Role '{job_role}' not found.")
    core_skills = role_data.get("core", [])
    candidates = []
    for uploaded_file in files:
        contents = await uploaded_file.read()
        safe_name = (uploaded_file.filename or "resume.pdf").replace(" ", "_")
        temp_path = save_temp_file(contents, filename=f"bench_{safe_name}")
        try:
            resume_text = extract_text_from_pdf(temp_path)
            sections = extract_resume_sections(temp_path)
            matched, missing, weighted_matched, total_weight = extract_skills(resume_text, job_role)
            match_score = calculate_match_score(weighted_matched, total_weight)
            tier = calculate_proficiency_tier(match_score)
            core_matched = sum(1 for s in core_skills if s in matched)
            core_matched_list = [s for s in matched if s in core_skills]
            optional_matched_list = [s for s in matched if s not in core_skills]
            strengths = (core_matched_list + optional_matched_list)[:3]
            core_missing = [s for s in missing if s in core_skills]
            optional_missing = [s for s in missing if s not in core_skills]
            gaps = (core_missing + optional_missing)[:3]
            candidates.append({
                "filename": uploaded_file.filename or safe_name,
                "candidate_name": sections.get("name", "Unknown"),
                "candidate_email": sections.get("email", ""),
                "match_score": match_score,
                "tier": tier,
                "matched_skills": matched,
                "missing_skills": missing,
                "weighted_matched": weighted_matched,
                "total_weight": total_weight,
                "core_matched": core_matched,
                "core_total": len(core_skills),
                "strengths": strengths,
                "gaps": gaps,
            })
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    ranked = sorted(candidates, key=lambda x: (x["match_score"], x["core_matched"]), reverse=True)
    for i, c in enumerate(ranked):
        c["rank"] = i + 1
    return {
        "job_role": job_role,
        "total_candidates": len(ranked),
        "ranked_candidates": ranked,
        "winner": ranked[0] if ranked else None,
    }


# ════════════════════════════════════════════════════════
# NEW ENDPOINTS — v3.0
# ════════════════════════════════════════════════════════

# ── 1. Resume vs Job Description RAG Matching ──
@app.post("/jd-match")
async def jd_match(
    file: UploadFile = File(...),
    jd_text: str = Form(...),
):
    """
    RAG-based resume vs job description matching.
    Chunks both documents, builds a numpy vector store from resume,
    retrieves top-k relevant sections, computes semantic match score.
    """
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    result = match_resume_to_jd(resume_text, jd_text)
    return result


# ── 2. ATS Compatibility Check ──
@app.post("/ats-check")
async def ats_check(
    file: UploadFile = File(...),
    jd_text: str = Form(default=""),
):
    """
    Full ATS compatibility analysis: keyword density, section structure,
    formatting heuristics, length, action verbs, quantification.
    Returns ats_score (0-100) + issues + suggestions.
    """
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        # Use raw (non-lowered) text for formatting checks
        import pdfplumber
        raw_text = ""
        with pdfplumber.open(temp_path) as pdf:
            for page in pdf.pages:
                raw_text += page.extract_text() or ""
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    result = check_ats_compatibility(raw_text, jd_text)
    return result


# ── 3. Resume Improvement Suggestions ──
@app.post("/improve")
async def improve(file: UploadFile = File(...)):
    """
    Identifies weak resume bullet points and rewrites them with strong
    action verbs and quantified impact. Uses Groq LLM when available,
    falls back to rule-based engine.
    """
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    result = improve_resume(resume_text, use_llm=True)
    return result


# ── 4. Interview Question Generator ──
@app.post("/interview")
async def interview_questions(
    file: UploadFile = File(...),
    job_role: str = Form(...),
):
    """
    Generates 3 categories of interview questions (technical, project,
    behavioral) based on skills and projects detected in the resume.
    Uses Groq LLM with rule-based fallback.
    """
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        matched, _, _, _ = extract_skills(resume_text, job_role)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    result = generate_interview_questions(resume_text, matched, use_llm=True)
    return result


# ── 5. Career Path Recommendations ──
@app.post("/career")
async def career_recommendations(file: UploadFile = File(...)):
    """
    Analyzes skills across all career paths using semantic embeddings
    + skill overlap scoring. Returns top-5 recommended paths with
    gaps, growth skills, salary range, and demand signal.
    """
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        # Collect all matched skills across all roles
        all_matched: set[str] = set()
        from backend.skill_extractor import _load_skills_db
        skills_db = _load_skills_db()
        for role_data in skills_db.get("roles", []):
            m, _, _, _ = extract_skills(resume_text, role_data["title"])
            all_matched.update(m)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    result = recommend_career_paths(resume_text, list(all_matched), top_n=5)
    return result


# ── 6. Skill Ontology Inference ──
@app.post("/ontology")
async def ontology_inference(
    file: UploadFile = File(...),
    job_role: str = Form(...),
):
    """
    Uses the skill ontology graph to detect implied skills even when
    exact keywords are absent. Example: PyTorch + CNN → implies Deep Learning.
    Returns inferred matches with evidence + confidence.
    """
    contents = await file.read()
    temp_path = save_temp_file(contents)
    try:
        resume_text = extract_text_from_pdf(temp_path)
        _, missing, _, _ = extract_skills(resume_text, job_role)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    # Run ontology inference only on missing skills (already-matched skills
    # don't need ontology rescue)
    result = infer_skills_from_ontology(resume_text, missing)

    # Attach skill family info for each inferred match
    for item in result["inferred_matches"]:
        item["family"] = get_skill_family(item["skill"])

    return {
        "job_role": job_role,
        **result,
        "summary": (
            f"{len(result['inferred_matches'])} of {len(missing)} missing skills "
            f"can be inferred from your existing experience via ontology matching."
        ),
    }