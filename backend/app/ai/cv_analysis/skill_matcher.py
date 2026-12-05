"""Compare extracted CV skills against target JobRole requirements."""

from typing import Any, Dict, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compare_skills_to_role(
    candidate_skills: List[str],
    required_skills: List[str],
    preferred_skills: List[str],
    cv_raw_text: str = "",
    role_description: str = "",
) -> Dict[str, Any]:
    """Compute exact skill overlap + TF-IDF semantic alignment against a job role."""
    cand_lower = {s.lower().strip(): s for s in candidate_skills}

    matched_required = [req for req in required_skills if req.lower().strip() in cand_lower]
    missing_required = [req for req in required_skills if req.lower().strip() not in cand_lower]

    matched_preferred = [pref for pref in preferred_skills if pref.lower().strip() in cand_lower]
    missing_preferred = [pref for pref in preferred_skills if pref.lower().strip() not in cand_lower]

    req_ratio = (len(matched_required) / len(required_skills)) if required_skills else 0.0
    pref_ratio = (len(matched_preferred) / len(preferred_skills)) if preferred_skills else 0.0

    semantic_similarity = 0.0
    if cv_raw_text.strip() and (role_description.strip() or required_skills):
        role_doc = f"{role_description} {' '.join(required_skills)} {' '.join(preferred_skills)}"
        try:
            vec = TfidfVectorizer(stop_words="english")
            tfidf = vec.fit_transform([cv_raw_text, role_doc])
            semantic_similarity = float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
        except Exception:
            semantic_similarity = 0.0

    # Weighted match score: 65% required skills, 20% preferred skills, 15% TF-IDF textual similarity
    match_score = round((0.65 * req_ratio + 0.20 * pref_ratio + 0.15 * min(1.0, semantic_similarity * 2.0)) * 100, 1)

    return {
        "match_score": min(100.0, max(0.0, match_score)),
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,
        "semantic_similarity": round(semantic_similarity, 4),
    }
