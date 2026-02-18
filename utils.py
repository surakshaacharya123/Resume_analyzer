import re
from io import BytesIO
from typing import Tuple, List, Set

from PyPDF2 import PdfReader

import skills_data as sd


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from uploaded PDF file-like object (works with Streamlit's UploadedFile)."""
    try:
        # PdfReader can accept file-like objects
        reader = PdfReader(uploaded_file)
        pages = reader.pages
        text = []
        for p in pages:
            extracted = p.extract_text()
            if extracted:
                text.append(extracted)
        return "\n".join(text)
    except Exception:
        # Fallback: try reading as bytes and opening
        uploaded_file.seek(0)
        data = uploaded_file.read()
        reader = PdfReader(BytesIO(data))
        text = []
        for p in reader.pages:
            extracted = p.extract_text()
            if extracted:
                text.append(extracted)
        return "\n".join(text)


def _normalize_text(text: str) -> str:
    return text.lower()


def _find_terms(text_lower: str, terms: List[str]) -> List[str]:
    found = set()
    # create a cleaned version to simplify detection for tokens containing punctuation
    for term in terms:
        term_l = term.lower()
        # escape regex chars
        pat = r"\b" + re.escape(term_l) + r"\b"
        if re.search(pat, text_lower):
            found.add(term)
    return sorted(found)


def extract_skills_tools_roles(text: str) -> Tuple[List[str], List[str], List[str]]:
    """Return (skills, tools, explicit roles found) from text."""
    text_lower = _normalize_text(text)
    skills = _find_terms(text_lower, sd.COMMON_SKILLS)
    tools = _find_terms(text_lower, sd.TOOLS)

    # detect explicit role mentions (like "data scientist", "machine learning intern")
    explicit_roles = []
    for role in sd.ROLE_SKILLS.keys():
        if re.search(r"\b" + re.escape(role.lower()) + r"\b", text_lower):
            explicit_roles.append(role)

    return skills, tools, explicit_roles


def recommend_role(skills_found: List[str]) -> Tuple[List[Tuple[str, float]], dict]:
    """Return ranked roles with score (0-1) and a mapping of role->score."""
    skills_set = set([s.lower() for s in skills_found])
    scores = {}
    for role, reqs in sd.ROLE_SKILLS.items():
        req_set = set([r.lower() for r in reqs])
        if not req_set:
            scores[role] = 0.0
        else:
            overlap = len(req_set & skills_set)
            scores[role] = overlap / len(req_set)

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return ranked, scores


def suggest_missing_skills_ai_ml(skills_found: List[str]) -> List[str]:
    sf = set([s.lower() for s in skills_found])
    missing = [s for s in sd.AI_ML_CORE if s.lower() not in sf]
    return missing


def _detect_internship(text: str) -> bool:
    return bool(re.search(r"\bintern(ship)?\b", text.lower()))


def score_resume(skills_found: List[str], explicit_roles: List[str], text: str) -> float:
    """Compute a simple resume score (0-100).

    Strategy:
    - Determine best matching role from skills; compute coverage.
    - Base score = coverage * 80
    - Breadth bonus: up to +15 for having many recognized skills
    - Internship mention gives +5, presence of 'project' gives +5
    """
    ranked, scores = recommend_role(skills_found)
    best_role, best_score = ranked[0]
    coverage = best_score  # 0-1

    base = coverage * 80.0
    breadth = min(15.0, len(skills_found) * 1.5)
    intern_bonus = 5.0 if _detect_internship(text) else 0.0
    project_bonus = 5.0 if re.search(r"\bproject(s)?\b", text.lower()) else 0.0

    total = base + breadth + intern_bonus + project_bonus
    if total > 100:
        total = 100.0
    return round(total, 1)
