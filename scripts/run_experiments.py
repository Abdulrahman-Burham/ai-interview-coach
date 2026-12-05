"""Reproducible AI Model Evaluation Runner for Graduation Research Documentation."""

import json
from pathlib import Path
import sys

import cv2
import numpy as np
from scipy.stats import pearsonr, spearmanr

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.ai.answer_evaluation import evaluate_answer
from app.ai.computer_vision import analyze_video_frames
from app.ai.cv_analysis import parse_cv_text
from app.ai.question_generation import generate_interview_questions
from app.ai.speech_analysis import analyze_speech_metrics


def evaluate_cv_extraction(dataset_path: Path) -> dict:
    samples = json.loads(dataset_path.read_text(encoding="utf-8"))
    total_tp = total_fp = total_fn = 0
    baseline_tp = baseline_fp = baseline_fn = 0
    per_sample = []

    naive_vocab = ["python", "java", "sql", "react", "docker", "c", "r", "go"]

    for item in samples:
        gt = {s.lower() for s in item["ground_truth_skills"]}
        parsed = parse_cv_text(item["text"])
        pred = {s["skill_name"].lower() for s in parsed["skills"]}

        tp = len(pred & gt)
        fp = len(pred - gt)
        fn = len(gt - pred)
        total_tp += tp
        total_fp += fp
        total_fn += fn

        # Naive substring baseline (no boundary guards, small vocab)
        lower_txt = item["text"].lower()
        base_pred = {v for v in naive_vocab if v in lower_txt}
        baseline_tp += len(base_pred & gt)
        baseline_fp += len(base_pred - gt)
        baseline_fn += len(gt - base_pred)

        p = tp / (tp + fp) if (tp + fp) else 0.0
        r = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
        per_sample.append({
            "id": item["id"],
            "precision": round(p, 4),
            "recall": round(r, 4),
            "f1": round(f1, 4),
        })

    prec = total_tp / (total_tp + total_fp) if (total_tp + total_fp) else 0.0
    rec = total_tp / (total_tp + total_fn) if (total_tp + total_fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0

    b_prec = baseline_tp / (baseline_tp + baseline_fp) if (baseline_tp + baseline_fp) else 0.0
    b_rec = baseline_tp / (baseline_tp + baseline_fn) if (baseline_tp + baseline_fn) else 0.0
    b_f1 = (2 * b_prec * b_rec / (b_prec + b_rec)) if (b_prec + b_rec) else 0.0

    return {
        "num_samples": len(samples),
        "nlp_taxonomy_extractor": {
            "micro_precision": round(prec, 4),
            "micro_recall": round(rec, 4),
            "micro_f1": round(f1, 4),
            "tp": total_tp,
            "fp": total_fp,
            "fn": total_fn,
        },
        "naive_substring_baseline": {
            "micro_precision": round(b_prec, 4),
            "micro_recall": round(b_rec, 4),
            "micro_f1": round(b_f1, 4),
        },
        "per_sample": per_sample,
    }


def evaluate_answer_scoring(dataset_path: Path) -> dict:
    samples = json.loads(dataset_path.read_text(encoding="utf-8"))
    human_scores = []
    rubric_scores = []
    length_baseline_scores = []

    for item in samples:
        res = evaluate_answer(
            question_text=item["question"],
            answer_text=item["answer"],
            question_type=item["question_type"],
            job_role=item["job_role"],
            language="en",
            expected_concepts=item["expected_concepts"],
        )
        human_scores.append(float(item["human_score"]))
        rubric_scores.append(float(res["score"]))
        # Baseline: pure word-count linear heuristic capped at 100
        wc = len(item["answer"].split())
        length_baseline_scores.append(min(100.0, wc * 1.6))

    h_arr = np.array(human_scores)
    r_arr = np.array(rubric_scores)
    b_arr = np.array(length_baseline_scores)

    mae_rubric = float(np.mean(np.abs(h_arr - r_arr)))
    rmse_rubric = float(np.sqrt(np.mean((h_arr - r_arr) ** 2)))
    pearson_r, _ = pearsonr(h_arr, r_arr)
    spearman_rho, _ = spearmanr(h_arr, r_arr)

    mae_base = float(np.mean(np.abs(h_arr - b_arr)))
    pearson_base, _ = pearsonr(h_arr, b_arr)

    return {
        "num_samples": len(samples),
        "rubric_evaluator": {
            "mae": round(mae_rubric, 2),
            "rmse": round(rmse_rubric, 2),
            "pearson_r": round(float(pearson_r), 4),
            "spearman_rho": round(float(spearman_rho), 4),
        },
        "word_count_baseline": {
            "mae": round(mae_base, 2),
            "pearson_r": round(float(pearson_base), 4),
        },
    }


def evaluate_question_generation() -> dict:
    cv_data = {
        "skills": [{"skill_name": "PyTorch"}, {"skill_name": "FastAPI"}, {"skill_name": "Docker"}],
        "projects": [{"name": "Arabic Speech Emotion Benchmark"}],
        "experience": [{"role_and_org": "ML Intern at DataCorp (2025)"}],
    }
    en_qs, _ = generate_interview_questions(
        job_role_title="AI / Machine Learning Engineer",
        required_skills=["Python", "PyTorch", "Scikit-learn", "Docker"],
        competencies=["Model Evaluation", "MLOps"],
        cv_data=cv_data,
        language="en",
        difficulty="medium",
        interview_type="mixed",
        num_questions=6,
    )
    ar_qs, _ = generate_interview_questions(
        job_role_title="مهندس ذكاء اصطناعي",
        required_skills=["Python", "PyTorch", "Docker"],
        competencies=["تقييم النماذج"],
        cv_data=cv_data,
        language="ar",
        difficulty="medium",
        interview_type="mixed",
        num_questions=6,
    )

    def _diversity_stats(qs):
        tokens = " ".join(q["question_text"].lower() for q in qs).split()
        ttr = len(set(tokens)) / len(tokens) if tokens else 0.0
        cv_grounded = sum(
            1 for q in qs
            if any(k in q["question_text"] for k in ("PyTorch", "FastAPI", "Docker", "Arabic Speech"))
        )
        return {
            "count": len(qs),
            "unique_questions": len({q["question_text"] for q in qs}),
            "type_token_ratio": round(ttr, 4),
            "cv_grounded_rate": round(cv_grounded / len(qs), 4) if qs else 0.0,
        }

    return {"english": _diversity_stats(en_qs), "arabic": _diversity_stats(ar_qs)}


def evaluate_speech_and_cv_modules() -> dict:
    # Synthetic speech fluency test
    fluent = analyze_speech_metrics(
        transcript="First we designed a FastAPI backend with PostgreSQL and automated Pytest suites.",
        duration_seconds=5.5,
        language="en",
    )
    disfluent = analyze_speech_metrics(
        transcript="Um I like basically uh tried to you know run the code like yesterday.",
        duration_seconds=8.0,
        language="en",
        pause_count=3,
        total_silence_seconds=2.5,
    )

    # Synthetic blank frames CV sanity test (verifies 0 false face positives on empty frames)
    blank_frames = [np.zeros((240, 320, 3), dtype=np.uint8) for _ in range(5)]
    cv_blank = analyze_video_frames(blank_frames)

    return {
        "speech_fluency_separation": {
            "fluent_wpm": fluent["speaking_rate_wpm"],
            "fluent_score": fluent["fluency_score"],
            "disfluent_fillers": disfluent["filler_word_count"],
            "disfluent_score": disfluent["fluency_score"],
        },
        "cv_negative_control_blank_frames": {
            "frames_analyzed": cv_blank["frames_analyzed"],
            "false_positive_face_ratio": cv_blank["face_detected_ratio"],
            "cv_engine": cv_blank["cv_engine"],
        },
    }


def main():
    datasets_dir = ROOT_DIR / "docs" / "research" / "datasets"
    results_dir = ROOT_DIR / "docs" / "research" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "cv_extraction_evaluation": evaluate_cv_extraction(datasets_dir / "cv_benchmark.json"),
        "answer_evaluation_alignment": evaluate_answer_scoring(datasets_dir / "answer_evaluation_benchmark.json"),
        "question_generation_diversity": evaluate_question_generation(),
        "speech_and_cv_sanity_checks": evaluate_speech_and_cv_modules(),
    }

    out_path = results_dir / "evaluation_report.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved evaluation report to {out_path}")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
