# AI Methodology & Ethical Design

## 1. CV Analysis Pipeline (`app/ai/cv_analysis/`)
- **PDF Extraction**: `pypdf` extracts text from multi-page text-based PDFs after validating `%PDF-` magic bytes and size bounds (`MAX_UPLOAD_SIZE_MB`).
- **Grounded Skill & Section Extraction**: A boundary-aware NLP matcher searches a curated taxonomy across 5 engineering domains (`programming_languages`, `ai_ml`, `web_backend`, `devops_cloud`, `testing_engineering`), avoiding substring false positives (e.g., `"c"` inside `"react"`). `TfidfVectorizer` ranks domain keywords.
- **Anti-Hallucination Guard**: When an external LLM provider is active, extracted skills and certifications are cross-checked against substrings in `raw_text` so unmentioned credentials are never fabricated.
- **Role Skill Matching**: Computes weighted overlap (`65%` required skills, `20%` preferred skills, `15%` TF-IDF cosine similarity).

## 2. Dynamic Question Generation (`app/ai/question_generation/`)
- Generates personalized questions in **English** (`en`) and **Arabic** (`ar`) anchored to the candidate's extracted skills, projects, experience, missing required skills, difficulty (`easy`, `medium`, `hard`), and interview type (`technical`, `behavioral`, `situational`, `hr`, `mixed`).
- Supports adaptive **follow-up questions** referencing concepts from the candidate's prior answer.

## 3. Explainable Answer Evaluation (`app/ai/answer_evaluation/`)
- Evaluates answers on a transparent **0–100 weighted rubric**:
  - **Relevance (25%)**: TF-IDF n-gram cosine similarity + reference keyword overlap.
  - **Technical Accuracy (25%)**: Coverage of expected domain concepts.
  - **Completeness (20%)**: Depth, word-count adequacy, and multi-sentence explanation.
  - **Logical Structure (10%)**: Presence of English/Arabic discourse markers and STAR structure cues.
  - **Example Usage (10%)**: Concrete project references and quantitative metrics.
  - **Clarity (10%)**: Lexical diversity and sentence readability.
- When an OpenAI-compatible LLM is configured, scores blend `75%` LLM rubric judgment + `25%` deterministic NLP features for calibration stability.

## 4. Speech Processing (`app/ai/speech_analysis/`)
- **Transcription**: `faster-whisper` (`tiny`, CPU `int8`) transcribes uploaded audio (`en`/`ar`) via an immediately deleted ephemeral temp file.
- **Acoustic & Lexical Metrics**: Computes speaking rate (WPM), pause counts from 100ms RMS energy windows, silence duration, and English/Arabic filler words (`um`, `uh`, `like`, `يعني`, `امم`).
- **Scope Disclaimer**: Speech metrics measure pacing and disfluency counts only; they do not evaluate intelligence or personality.

## 5. Computer Vision (`app/ai/computer_vision/`)
- **Pipeline**: In-memory OpenCV decoding + MediaPipe `FaceMesh` (468 landmarks) + `cv2.solvePnP` 3D head pose estimation (`yaw`, `pitch`) and approximate gaze centering (with OpenCV Haar Cascade fallback).
- **Ethical Boundaries**: Visual metrics strictly measure camera framing, face presence, and head orientation. They **cannot** detect honesty, confidence, emotion, or personality, and raw frames are never saved to disk by default.
