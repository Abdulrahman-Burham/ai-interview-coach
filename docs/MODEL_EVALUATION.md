# AI Model Evaluation Report

All metrics below were measured reproducibly by executing `python scripts/run_experiments.py` against curated evaluation datasets in `docs/research/datasets/` and saved to `docs/research/results/evaluation_report.json`. No external paid LLM calls were used for these baseline benchmarks (local NLP/ML engines only).

---

## 1. CV Skill Extraction Evaluation (`cv_benchmark.json`, N = 8 resumes)

| Model / Method | Micro-Precision | Micro-Recall | Micro-F1 | TP / FP / FN |
| :--- | :---: | :---: | :---: | :---: |
| **NLP Boundary-Aware Taxonomy Extractor** | **0.9872** | **1.0000** | **0.9935** | 77 / 1 / 0 |
| Naive Substring Baseline (small vocab) | 0.4444 | 0.2078 | 0.2832 | — |

**Analysis**:
- Boundary-aware regex matching eliminates false substring matches (such as matching `"c"` or `"r"` inside unrelated words) while preserving 100% recall across the 8 annotated technical CVs (`cv_01`–`cv_08`, with 1 FP on `cv_07` where `Transformers` was inferred inside `Sentence Transformers`).

---

## 2. Answer Evaluation Rubric Alignment (`answer_evaluation_benchmark.json`, N = 12 Q&A pairs)

Benchmark includes strong, weak, and 2 adversarial verbose-off-topic responses (`qa_11`, `qa_12`) scored against human reference rubric scores (0–100).

| Evaluator | MAE | RMSE | Pearson $r$ | Spearman $\rho$ |
| :--- | :---: | :---: | :---: | :---: |
| **Multi-Criteria NLP Rubric Evaluator** | **17.73** | **21.16** | **0.7904** | **0.7972** |
| Word-Count Linear Baseline | 18.62 | — | 0.6238 | — |

**Error Analysis & Limitations**:
- The rubric evaluator outperforms the word-count baseline in correlation ($r = 0.7904$ vs $0.6238$) and MAE ($17.73$ vs $18.62$) because TF-IDF similarity and concept coverage penalize verbose off-topic answers.
- However, in pure local NLP mode (without an LLM), baseline clarity/completeness offsets still grant partial floor credit (~35–40/100) to off-topic answers, contributing to an MAE of 17.73. Enabling hybrid LLM + rubric evaluation (`LLM_API_KEY`) is recommended for deeper semantic judgment.

---

## 3. Personalized Question Generation Diversity

Evaluated across 6 mixed questions generated from an AI Engineer CV profile:

| Language | Generated / Unique | Type-Token Ratio (TTR) | CV-Grounded Rate |
| :--- | :---: | :---: | :---: |
| **English (`en`)** | 6 / 6 | 0.6125 | 0.8333 |
| **Arabic (`ar`)** | 6 / 6 | 0.7519 | 0.8333 |

---

## 4. Speech Fluency & Computer Vision Sanity Checks

- **Speech Fluency Separation**:
  - Fluent reference transcript (`130.9 WPM`, `0` fillers): **`95.0 / 100`**
  - Disfluent transcript (`6` filler words, `3` pauses, `2.5s` silence): **`32.5 / 100`**
- **Computer Vision Negative Control**:
  - Engine: `mediapipe-facemesh`
  - 5 blank synthetic frames (`320x240`): **`0.0`** false-positive face detection ratio.
- **Note on WER & Head-Pose Error**:
  - Faster-Whisper Word Error Rate (WER) and 3D head-pose angular MAE require external ground-truth audio/video corpora (e.g., LibriSpeech/Common Voice AR and BIWI/AFLW2000-3D), which are outside this lightweight local repository bundle. See `docs/AI_METHODOLOGY.md` for ethical scope boundaries.
