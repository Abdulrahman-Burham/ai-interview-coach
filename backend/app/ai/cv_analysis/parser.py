"""NLP + LLM-assisted CV parsing pipeline (strictly grounded in source text)."""

import re
from typing import Any, Dict, List, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer

from app.ai.llm_provider import get_llm_provider


# Curated technical and soft skill taxonomy (case-insensitive matching with word boundaries)
SKILL_TAXONOMY: Dict[str, List[str]] = {
    "programming_languages": [
        "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust",
        "SQL", "R", "PHP", "Swift", "Kotlin", "Dart", "Bash", "HTML", "CSS",
    ],
    "ai_ml": [
        "PyTorch", "TensorFlow", "Scikit-learn", "Keras", "Hugging Face", "Transformers",
        "Sentence Transformers", "OpenCV", "MediaPipe", "spaCy", "NLTK", "Whisper",
        "Faster-Whisper", "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
        "LLM", "RAG", "LangChain", "Feature Engineering", "Statistics", "Pandas", "NumPy",
        "SciPy", "YOLO", "ONNX", "MLflow", "XGBoost", "LightGBM",
    ],
    "web_backend": [
        "FastAPI", "Django", "Flask", "React", "Next.js", "Vue.js", "Angular", "Node.js",
        "Express", "Tailwind CSS", "Framer Motion", "Vite", "REST API", "GraphQL",
        "PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis", "SQLAlchemy", "Alembic",
        "Celery", "Microservices", "Authentication", "JWT", "OAuth",
    ],
    "devops_cloud": [
        "Docker", "Kubernetes", "Git", "GitHub Actions", "CI/CD", "Linux", "AWS",
        "GCP", "Azure", "Terraform", "Nginx", "Prometheus", "Grafana",
    ],
    "testing_engineering": [
        "Pytest", "Vitest", "Jest", "Unit Testing", "Integration Testing",
        "Data Visualization", "A/B Testing", "Agile", "Scrum",
    ],
}

SECTION_HEADERS = {
    "summary": ["summary", "objective", "profile", "about me", "نبذة", "الملخص"],
    "education": ["education", "academic", "university", "degree", "التعليم", "المؤهلات"],
    "experience": ["experience", "employment", "work history", "career", "الخبرة", "الخبرات"],
    "projects": ["projects", "personal projects", "academic projects", "المشاريع"],
    "certifications": ["certifications", "certificates", "licenses", "الشهادات"],
    "skills": ["skills", "technical skills", "competencies", "technologies", "المهارات"],
}


def _extract_email(text: str) -> Optional[str]:
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else None


def _extract_candidate_name(text: str) -> Optional[str]:
    """Extract likely candidate name from top lines without inventing data."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:5]:
        if "@" in line or "http" in line.lower() or re.search(r"\d{5,}", line):
            continue
        cleaned = re.sub(r"[^A-Za-z\u0600-\u06FF\s\-']", "", line).strip()
        words = cleaned.split()
        if 2 <= len(words) <= 4 and len(cleaned) <= 50:
            lower_line = cleaned.lower()
            if not any(h in lower_line for h in ["curriculum vitae", "resume", "cv", "profile", "summary"]):
                return cleaned
    return None


def _split_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {k: [] for k in SECTION_HEADERS}
    sections["header"] = []
    current_section = "header"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        normalized = re.sub(r"[:\-_|]+", "", line).strip().lower()
        matched_section = None
        if len(normalized.split()) <= 4:
            for sec_name, keywords in SECTION_HEADERS.items():
                if any(normalized == kw or normalized.startswith(kw + " ") for kw in keywords):
                    matched_section = sec_name
                    break
        if matched_section:
            current_section = matched_section
            continue
        sections[current_section].append(line)
    return sections


def _extract_skills_from_text(text: str) -> List[Dict[str, Any]]:
    """Extract skills strictly grounded in CV text using boundary-aware matching."""
    found: List[Dict[str, Any]] = []
    seen = set()
    lower_text = text.lower()

    for category, skills in SKILL_TAXONOMY.items():
        for skill in skills:
            escaped = re.escape(skill.lower())
            # Use non-alphanumeric boundaries so 'C' or 'R' or 'Go' don't false-match inside words
            pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"
            matches = re.findall(pattern, lower_text)
            if matches and skill.lower() not in seen:
                seen.add(skill.lower())
                count = len(matches)
                confidence = min(0.98, 0.78 + 0.05 * min(count, 4))
                found.append({
                    "skill_name": skill,
                    "category": category,
                    "proficiency_hint": "mentioned_multiple" if count > 1 else "mentioned",
                    "confidence": round(confidence, 2),
                })
    return found


def _extract_tfidf_keywords(text: str, top_k: int = 12) -> List[str]:
    """Extract domain-relevant keywords from CV text using TF-IDF."""
    lines = [ln.strip() for ln in text.splitlines() if len(ln.strip()) > 15]
    if not lines:
        return []
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=80,
        )
        matrix = vectorizer.fit_transform(lines)
        scores = matrix.sum(axis=0).A1
        vocab = vectorizer.get_feature_names_out()
        ranked = sorted(zip(vocab, scores), key=lambda x: x[1], reverse=True)
        return [term for term, _ in ranked[:top_k]]
    except Exception:
        return []


def _parse_education(lines: List[str]) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    degree_pattern = re.compile(
        r"(bachelor|b\.sc|bsc|master|m\.sc|msc|ph\.d|phd|diploma|b\.eng|engineering|computer science|artificial intelligence|بكالوريوس|ماجستير|دبلوم)",
        re.IGNORECASE,
    )
    year_pattern = re.compile(r"(19|20)\d{2}")
    for line in lines:
        if degree_pattern.search(line) or year_pattern.search(line):
            years = year_pattern.findall(line)
            entries.append({
                "institution_or_degree": line,
                "years": ", ".join(m.group(0) for m in year_pattern.finditer(line)) if years else None,
            })
    if not entries and lines:
        entries.append({"institution_or_degree": " ".join(lines[:2]), "years": None})
    return entries[:6]


def _parse_experience(lines: List[str]) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    year_pattern = re.compile(r"(19|20)\d{2}|present|current|حتى الآن", re.IGNORECASE)

    for line in lines:
        if line.startswith(("-", "•", "*")) and current is not None:
            current["highlights"].append(line.lstrip("-•* ").strip())
        elif year_pattern.search(line) or len(line.split()) <= 10:
            if current is not None:
                entries.append(current)
            current = {"role_and_org": line, "highlights": []}
        elif current is not None:
            current["highlights"].append(line)
        else:
            current = {"role_and_org": line, "highlights": []}

    if current is not None:
        entries.append(current)
    return entries[:8]


def _parse_projects(lines: List[str]) -> List[Dict[str, Any]]:
    projects: List[Dict[str, Any]] = []
    for line in lines:
        cleaned = line.lstrip("-•* ").strip()
        if len(cleaned) > 8:
            if ":" in cleaned:
                name, desc = cleaned.split(":", 1)
                projects.append({"name": name.strip(), "description": desc.strip()})
            else:
                projects.append({"name": cleaned[:80], "description": cleaned})
    return projects[:8]


def parse_cv_text(raw_text: str) -> Dict[str, Any]:
    """
    Parse CV text into a structured candidate profile.
    Uses local NLP/TF-IDF extraction and optionally enriches with LLM JSON extraction
    while ensuring all extracted facts remain grounded in raw_text.
    """
    sections = _split_sections(raw_text)
    candidate_name = _extract_candidate_name(raw_text)
    email = _extract_email(raw_text)
    summary = " ".join(sections["summary"][:4]) if sections["summary"] else None
    education = _parse_education(sections["education"])
    experience = _parse_experience(sections["experience"])
    projects = _parse_projects(sections["projects"])
    certifications = [c.lstrip("-•* ").strip() for c in sections["certifications"] if len(c.strip()) > 3][:10]
    skills = _extract_skills_from_text(raw_text)
    keywords = _extract_tfidf_keywords(raw_text)

    result: Dict[str, Any] = {
        "candidate_name": candidate_name,
        "email": email,
        "summary": summary,
        "education": education,
        "experience": experience,
        "projects": projects,
        "certifications": certifications,
        "skills": skills,
        "keywords": keywords,
        "analysis_mode": "local",
    }

    provider = get_llm_provider()
    llm_payload = provider.complete_json(
        system_prompt=(
            "You are a precise CV parser. Extract ONLY facts explicitly present in the CV text. "
            "Never invent or extrapolate skills, degrees, employers, or projects. "
            "Return JSON with keys: candidate_name, summary, education (list of {institution_or_degree, years}), "
            "experience (list of {role_and_org, highlights}), projects (list of {name, description}), "
            "certifications (list of strings), skills (list of {skill_name, category})."
        ),
        user_prompt=f"CV TEXT:\n{raw_text[:8000]}",
    )

    if llm_payload and isinstance(llm_payload, dict):
        lower_raw = raw_text.lower()
        if llm_payload.get("candidate_name") and str(llm_payload["candidate_name"]).lower() in lower_raw:
            result["candidate_name"] = llm_payload["candidate_name"]
        if llm_payload.get("summary"):
            result["summary"] = str(llm_payload["summary"])[:600]
        if isinstance(llm_payload.get("education"), list) and llm_payload["education"]:
            result["education"] = llm_payload["education"][:6]
        if isinstance(llm_payload.get("experience"), list) and llm_payload["experience"]:
            result["experience"] = llm_payload["experience"][:8]
        if isinstance(llm_payload.get("projects"), list) and llm_payload["projects"]:
            result["projects"] = llm_payload["projects"][:8]
        if isinstance(llm_payload.get("certifications"), list) and llm_payload["certifications"]:
            result["certifications"] = [
                str(c) for c in llm_payload["certifications"] if str(c).lower() in lower_raw
            ][:10]
        if isinstance(llm_payload.get("skills"), list):
            existing_names = {s["skill_name"].lower() for s in skills}
            for item in llm_payload["skills"]:
                name = str(item.get("skill_name", "")).strip() if isinstance(item, dict) else str(item).strip()
                if name and name.lower() not in existing_names and name.lower() in lower_raw:
                    existing_names.add(name.lower())
                    skills.append({
                        "skill_name": name,
                        "category": item.get("category", "technical") if isinstance(item, dict) else "technical",
                        "proficiency_hint": "llm_verified",
                        "confidence": 0.9,
                    })
        result["skills"] = skills
        result["analysis_mode"] = provider.mode_name

    return result
