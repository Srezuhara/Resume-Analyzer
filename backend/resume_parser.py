import pdfplumber
import re


def extract_text_from_pdf(file_path: str) -> str:
    """Extract all text from a PDF file."""
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text.lower()


def extract_resume_sections(file_path: str) -> dict:
    """
    Attempts to parse resume into structured sections:
    - name, email, skills_section, experience, education, projects
    """
    raw_text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            raw_text += page.extract_text() or ""

    sections = {
        "raw": raw_text.lower(),
        "name": _extract_name(raw_text),
        "email": _extract_email(raw_text),
        "phone": _extract_phone(raw_text),
        "skills_section": _extract_section(raw_text, ["skills", "technical skills", "core competencies"]),
        "experience": _extract_section(raw_text, ["experience", "work experience", "employment"]),
        "education": _extract_section(raw_text, ["education", "academic background"]),
        "projects": _extract_section(raw_text, ["projects", "personal projects", "key projects"]),
    }
    return sections


def _extract_name(text: str) -> str:
    """Extract name from first few lines."""
    lines = text.strip().split("\n")
    for line in lines[:3]:
        line = line.strip()
        if line and len(line.split()) >= 2 and len(line) < 50:
            if not re.search(r"[@|http|www|\d{5}]", line):
                return line
    return "Unknown"


def _extract_email(text: str) -> str:
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else ""


def _extract_phone(text: str) -> str:
    match = re.search(r"[\+]?[\d\s\-\(\)]{10,15}", text)
    return match.group(0).strip() if match else ""


def _extract_section(text: str, section_names: list) -> str:
    """Extract text under a specific resume section heading."""
    section_pattern = "|".join(re.escape(s) for s in section_names)
    pattern = rf"(?i)({section_pattern})[:\s]*\n(.*?)(?=\n[A-Z][A-Z\s]{{2,}}:|\Z)"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(2).strip() if match else ""
