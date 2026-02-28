"""
AI Resume Skill Gap Analyzer — FastAPI Backend v2.0
"""

from dotenv import load_dotenv
import os

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

import json
import tempfile
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.resume_parser import extract_text_from_pdf, extract_resume_sections
from backend.skill_extractor import extract_skills, analyze_all_roles, get_skill_details
from backend.scorer import calculate_match_score, calculate_proficiency_tier, rank_roles

app = FastAPI(title="AI Resume Skill Gap Analyzer", version="2.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

TEMP_DIR = tempfile.gettempdir()


def save_temp_file(contents: bytes, filename: str = "resume.pdf") -> str:
    path = os.path.join(TEMP_DIR, filename)
    with open(path, "wb") as f:
        f.write(contents)
    return path


@app.get("/")
def home():
    return {"message": "AI Resume Analyzer Backend v2.0 🚀"}


@app.get("/health")
def health():
    return {"status": "OK", "version": "2.0.0"}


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
async def generate_roadmap(file: UploadFile = File(...), job_role: str = Form(...), user_question: str = Form(default="")):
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
        return {
            "roadmap": "🎉 You already match all required skills for this role!",
            "missing_skills": [],
            "matched_skills": matched,
            "match_score": match_score,
            "job_role": job_role,
        }

    # ── Ultra-minimal prompt ──
    q = user_question.strip() if user_question.strip() else "priority order, free resource per skill, 90-day plan, project idea"
    prompt = f"Job:{job_role}|Score:{match_score}%|Missing:{','.join(missing)}|Q:{q}"

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_completion_tokens=1024,
    )
    roadmap_text = completion.choices[0].message.content

    return {
        "job_role": job_role,
        "match_score": match_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "roadmap": roadmap_text,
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