"""Explainable Answer Evaluation Module using Rubric-Based NLP + Optional LLM Scoring."""

import re
from typing import Any, Dict, List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.ai.llm_provider import get_llm_provider


STRUCTURE_MARKERS_EN = {
    "first", "second", "third", "firstly", "secondly", "because", "therefore",
    "however", "moreover", "result", "impact", "situation", "task", "action",
    "trade-off", "tradeoff", "approach", "finally", "consequently",
}
STRUCTURE_MARKERS_AR = {
    "أولا", "أولاً", "ثانيا", "ثانياً", "لأن", "بسبب", "بالتالي", "لذلك",
    "النتيجة", "الموقف", "الإجراء", "الخلاصة", "بالإضافة", "مقارنة", "من ناحية",
}
EXAMPLE_MARKERS = {
    "for example", "for instance", "such as", "specifically", "in my project",
    "we built", "i implemented", "reduced", "improved", "increased", "%",
    "على سبيل المثال", "مثلا", "مثلاً", "في مشروع", "قمنا", "حسّنت", "بنسبة",
}


def _compute_tfidf_similarity(text_a: str, text_b: str) -> float:
    if not text_a.strip() or not text_b.strip():
        return 0.0
    try:
        vec = TfidfVectorizer(ngram_range=(1, 2))
        mat = vec.fit_transform([text_a, text_b])
        return float(cosine_similarity(mat[0:1], mat[1:2])[0][0])
    except Exception:
        return 0.0


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9\u0600-\u06FF_+-]+", text.lower())


def evaluate_answer(
    question_text: str,
    answer_text: str,
    question_type: str = "technical",
    job_role: str = "Software Engineer",
    language: str = "en",
    expected_concepts: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Evaluate a candidate's answer using a transparent multi-criteria rubric.
    Returns scores on a 0-100 scale with explainable breakdown, strengths, and improvements.
    """
    tokens = _tokenize(answer_text)
    word_count = len(tokens)
    unique_ratio = (len(set(tokens)) / word_count) if word_count > 0 else 0.0
    sentences = [s.strip() for s in re.split(r"[.!؟\n]+", answer_text) if len(s.strip()) > 3]
    sentence_count = len(sentences)

    # 1. Relevance (TF-IDF similarity against question + expected concepts + keyword overlap)
    reference_text = f"{question_text} {expected_concepts or ''} {job_role}"
    sim = _compute_tfidf_similarity(answer_text, reference_text)
    q_tokens = {t for t in _tokenize(reference_text) if len(t) > 2}
    a_tokens = set(tokens)
    overlap = (len(q_tokens & a_tokens) / max(1, min(len(q_tokens), 12)))
    relevance = min(100.0, round(30.0 + sim * 95.0 + overlap * 45.0, 1))
    if word_count < 8:
        relevance = min(relevance, 45.0)

    # 2. Completeness (adequate length & multi-sentence explanation)
    if word_count < 10:
        completeness = round(word_count * 3.5, 1)
    elif word_count < 35:
        completeness = round(40.0 + (word_count - 10) * 1.4, 1)
    elif word_count <= 180:
        completeness = round(75.0 + min(22.0, (word_count - 35) * 0.25), 1)
    else:
        completeness = 95.0
    if sentence_count >= 3:
        completeness = min(100.0, completeness + 4.0)

    # 3. Technical Accuracy (coverage of expected concepts and domain terms)
    concept_terms = [c.strip().lower() for c in (expected_concepts or "").split(",") if c.strip()]
    matched_concepts = [c for c in concept_terms if any(part in answer_text.lower() for part in c.split())]
    concept_ratio = (len(matched_concepts) / len(concept_terms)) if concept_terms else overlap
    technical_accuracy = min(100.0, round(38.0 + concept_ratio * 42.0 + min(20.0, word_count * 0.22), 1))
    if word_count < 8:
        technical_accuracy = min(technical_accuracy, 40.0)

    # 4. Logical Structure (discourse markers & sentence organization)
    lower_answer = answer_text.lower()
    markers = STRUCTURE_MARKERS_EN | STRUCTURE_MARKERS_AR
    marker_hits = sum(1 for m in markers if m in lower_answer)
    logical_structure = min(100.0, round(42.0 + min(30.0, marker_hits * 9.0) + min(25.0, sentence_count * 6.0), 1))

    # 5. Example Usage (concrete numbers, case studies, project references)
    example_hits = sum(1 for m in EXAMPLE_MARKERS if m in lower_answer)
    has_numbers = bool(re.search(r"\b\d+(?:\.\d+)?%?\b", answer_text))
    example_usage = min(100.0, round(32.0 + example_hits * 18.0 + (18.0 if has_numbers else 0.0), 1))

    # 6. Clarity & Communication Quality (vocabulary diversity & readability)
    avg_sentence_len = (word_count / max(1, sentence_count))
    length_penalty = 0.0 if 8 <= avg_sentence_len <= 32 else 10.0
    clarity = min(100.0, max(20.0, round(45.0 + unique_ratio * 45.0 + (10.0 if sentence_count >= 2 else 0.0) - length_penalty, 1)))
    communication_quality = round((clarity * 0.6 + logical_structure * 0.4), 1)

    # Weighted overall rubric score
    overall_score = round(
        0.25 * relevance
        + 0.20 * completeness
        + 0.25 * technical_accuracy
        + 0.10 * logical_structure
        + 0.10 * example_usage
        + 0.10 * clarity,
        1,
    )

    strengths: List[str] = []
    improvements: List[str] = []

    if language == "ar":
        if relevance >= 70:
            strengths.append("الإجابة مرتبطة بشكل واضح بمحور السؤال ومتطلبات الدور الوظيفي.")
        else:
            improvements.append("اربط إجابتك بشكل مباشر أكثر بالكلمات المفتاحية والمفاهيم المطلوبة في السؤال.")
        if completeness >= 75:
            strengths.append("مستوى التفصيل والتغطية كافٍ لتوضيح الفكرة الرئيسية.")
        else:
            improvements.append("وسّع إجابتك لتشمل السياق، وآلية التنفيذ، والنتائج المتوقعة.")
        if example_usage >= 65:
            strengths.append("تضمين أمثلة عملية أو مؤشرات رقمية يعزز مصداقية الإجابة.")
        else:
            improvements.append("أضف مثالاً واقعياً من مشاريعك أو نتائج قابلة للقياس (مثل نسب التحسن).")
        if logical_structure >= 70:
            strengths.append("تسلسل منطقي واضح للأفكار باستخدام روابط منظمة.")
        else:
            improvements.append("نظّم الإجابة في خطوات واضحة (مثل أسلوب STAR للأسئلة السلوكية).")
        feedback = (
            f"الدرجة التقديرية (الوضع المحلي التجريبي): {overall_score}/100. "
            f"أظهرت الإجابة ملاءمة بنسبة {relevance}% وتفصيلاً بنسبة {completeness}%."
        )
    else:
        if relevance >= 70:
            strengths.append("Directly addresses the core intent of the question and role context.")
        else:
            improvements.append("Tie your response more explicitly to the key concepts asked in the prompt.")
        if completeness >= 75:
            strengths.append("Provides solid depth with multi-part explanation.")
        else:
            improvements.append("Expand on the 'how' and 'why'—aim for 3–5 structured sentences covering trade-offs.")
        if example_usage >= 65:
            strengths.append("Supports claims with concrete examples or quantitative outcomes.")
        else:
            improvements.append("Include a concrete project example and measurable impact (e.g., latency, accuracy, or %) to strengthen credibility.")
        if logical_structure >= 70:
            strengths.append("Clear logical flow and structured reasoning.")
        else:
            improvements.append("Organize thoughts with explicit transitions (e.g., Context -> Approach -> Trade-offs -> Outcome).")
        feedback = (
            f"Rubric score ({overall_score}/100, Local NLP Heuristic Mode): "
            f"Relevance scored {relevance}%, technical coverage {technical_accuracy}%, and clarity {clarity}%."
        )

    rubric_breakdown = {
        "weights": {
            "relevance": 0.25,
            "completeness": 0.20,
            "technical_accuracy": 0.25,
            "logical_structure": 0.10,
            "example_usage": 0.10,
            "clarity": 0.10,
        },
        "measured_features": {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "lexical_diversity": round(unique_ratio, 3),
            "tfidf_similarity": round(sim, 4),
            "matched_expected_concepts": matched_concepts,
        },
    }

    result = {
        "score": overall_score,
        "relevance": relevance,
        "clarity": clarity,
        "completeness": completeness,
        "technical_accuracy": technical_accuracy,
        "logical_structure": logical_structure,
        "example_usage": example_usage,
        "communication_quality": communication_quality,
        "feedback": feedback,
        "strengths": strengths,
        "improvements": improvements,
        "rubric_breakdown": rubric_breakdown,
        "evaluation_mode": "demo",
    }

    # Optional LLM hybrid evaluation when API key is configured
    provider = get_llm_provider()
    llm_eval = provider.complete_json(
        system_prompt=(
            "You are a calibrated technical interview evaluator. Score the candidate answer strictly on 0-100 "
            "using the rubric: relevance, clarity, completeness, technical_accuracy, logical_structure, "
            "example_usage, communication_quality, score (weighted overall), feedback, strengths (list), "
            "improvements (list). Be objective and explainable. "
            f"Respond in {'Arabic' if language == 'ar' else 'English'}."
        ),
        user_prompt=(
            f"Job Role: {job_role}\nQuestion Type: {question_type}\n"
            f"Question: {question_text}\nExpected Concepts: {expected_concepts}\n"
            f"Candidate Answer: {answer_text}\n"
            f"Baseline Lexical Metrics: {rubric_breakdown['measured_features']}"
        ),
    )

    if llm_eval and isinstance(llm_eval.get("score"), (int, float)):
        for key in (
            "score", "relevance", "clarity", "completeness",
            "technical_accuracy", "logical_structure", "example_usage", "communication_quality",
        ):
            if isinstance(llm_eval.get(key), (int, float)):
                # Blend 75% LLM + 25% deterministic NLP rubric for calibration stability
                llm_val = max(0.0, min(100.0, float(llm_eval[key])))
                result[key] = round(0.75 * llm_val + 0.25 * float(result[key]), 1)
        if llm_eval.get("feedback"):
            result["feedback"] = str(llm_eval["feedback"])
        if isinstance(llm_eval.get("strengths"), list) and llm_eval["strengths"]:
            result["strengths"] = [str(x) for x in llm_eval["strengths"][:5]]
        if isinstance(llm_eval.get("improvements"), list) and llm_eval["improvements"]:
            result["improvements"] = [str(x) for x in llm_eval["improvements"][:5]]
        result["evaluation_mode"] = provider.mode_name

    return result
