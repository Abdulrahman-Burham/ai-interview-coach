"""Unit tests for AI modules: CV parser, Question generator, and Answer evaluator."""

from app.ai.answer_evaluation import evaluate_answer
from app.ai.cv_analysis import compare_skills_to_role, parse_cv_text
from app.ai.question_generation import generate_interview_questions


def test_cv_parser_never_invents_missing_skills():
    sample_text = """
    Omar Khaled
    omar@example.com
    Education
    B.Sc. in Computer Science, 2025
    Skills
    Python, SQL, Docker
    """
    parsed = parse_cv_text(sample_text)
    extracted = {s["skill_name"] for s in parsed["skills"]}
    assert "Python" in extracted
    assert "SQL" in extracted
    assert "Docker" in extracted
    # Unmentioned skills must NOT appear
    assert "Kubernetes" not in extracted
    assert "TensorFlow" not in extracted


def test_skill_matcher_calculates_overlap():
    match = compare_skills_to_role(
        candidate_skills=["Python", "FastAPI", "Docker"],
        required_skills=["Python", "FastAPI", "PostgreSQL", "Docker"],
        preferred_skills=["Kubernetes", "Redis"],
    )
    assert "Python" in match["matched_required_skills"]
    assert "PostgreSQL" in match["missing_required_skills"]
    assert match["match_score"] > 40.0


def test_answer_evaluator_distinguishes_strong_vs_weak_answers():
    question = "Explain how you evaluate a classification model and handle class imbalance."
    concepts = "precision, recall, f1, roc-auc, class imbalance, cross-validation"

    strong_answer = (
        "First, accuracy alone is misleading under class imbalance, so I evaluate models using "
        "precision, recall, F1-score, and PR-AUC via stratified cross-validation. "
        "For example, in my fraud detection project with 2% positive samples, I applied class weighting "
        "and threshold tuning, which improved recall by 18% without degrading precision."
    )
    weak_answer = "I just run model.fit and check accuracy."

    strong_eval = evaluate_answer(
        question_text=question,
        answer_text=strong_answer,
        expected_concepts=concepts,
        language="en",
    )
    weak_eval = evaluate_answer(
        question_text=question,
        answer_text=weak_answer,
        expected_concepts=concepts,
        language="en",
    )
    assert strong_eval["score"] > weak_eval["score"] + 20.0
    assert strong_eval["technical_accuracy"] > weak_eval["technical_accuracy"]
    assert len(strong_eval["strengths"]) >= 1
    assert len(weak_eval["improvements"]) >= 1


def test_question_generator_personalizes_to_cv():
    questions, mode = generate_interview_questions(
        job_role_title="AI Engineer",
        required_skills=["Python", "PyTorch", "NLP"],
        competencies=["Model Evaluation"],
        cv_data={
            "skills": [{"skill_name": "PyTorch"}],
            "projects": [{"name": "Arabic NER Tagger"}],
            "experience": [],
        },
        language="en",
        difficulty="medium",
        interview_type="mixed",
        num_questions=4,
    )
    assert len(questions) == 4
    assert mode in ("demo", "openai")
    assert any("Arabic NER Tagger" in q["question_text"] or "PyTorch" in q["question_text"] for q in questions)
