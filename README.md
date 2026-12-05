# AI Interview Coach — Intelligent AI-Powered Job Interview Simulation and Assessment System

[![CI - Backend & Frontend Tests](https://github.com/Abdulrahman-Burham/ai-interview-coach/actions/workflows/ci.yml/badge.svg)](https://github.com/Abdulrahman-Burham/ai-interview-coach/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

An intelligent, bilingual (**English & Arabic**) full-stack graduation project that helps university students and job seekers prepare for real-world interviews through CV-grounded question generation, explainable NLP answer evaluation, Whisper speech analytics, and MediaPipe/OpenCV visual attention indicators.

---

## Table of Contents

- [Problem Statement & Objectives](#problem-statement--objectives)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Folder Structure](#folder-structure)
- [Installation & Running Locally](#installation--running-locally)
- [Environment Variables](#environment-variables)
- [Docker Deployment](#docker-deployment)
- [API Documentation](#api-documentation)
- [AI Modules & Ethical Guardrails](#ai-modules--ethical-guardrails)
- [Automated Testing & Academic Evaluation](#automated-testing--academic-evaluation)
- [Limitations & Future Work](#limitations--future-work)
- [Contributors](#contributors)

---

## Problem Statement & Objectives

University graduates and early-career candidates often lack accessible, personalized feedback on both **technical content** and **delivery mechanics** before high-stakes interviews.

**Objectives**:
1. Extract structured candidate profiles strictly from uploaded PDF resumes without hallucinating skills.
2. Dynamically generate personalized technical, behavioral (STAR), situational, HR, and follow-up questions in English and Arabic.
3. Evaluate answers using a transparent multi-criteria rubric and compare candidates' skills against target job roles.
4. Provide privacy-first voice (Whisper) and webcam (OpenCV + MediaPipe) practice indicators without storing raw audio/video by default.
5. Track longitudinal score progression across interview sessions.

---

## Key Features

- **Bilingual SaaS UI (EN / AR + RTL)** with Dark/Light themes, responsive sidebar navigation, loading skeletons, and toast notifications.
- **JWT Authentication & Strict User Isolation**: Secure bcrypt password hashing, bearer auth, and per-user data ownership.
- **CV Management & Skill Gap Analysis**: PDF upload validation, NLP + TF-IDF skill/section extraction, and job role matching.
- **Live Interview Studio**: Real-time timer, webcam preview (with explicit consent), microphone recording, text fallback, instant rubric feedback, and adaptive follow-up questions.
- **Comprehensive Reports & Exports**: Recharts radar/trend visualizations, clear separation of measured metrics vs. subjective AI estimates, learning resources, and JSON/Markdown export.
- **Zero-Key Local Demo Mode**: Runs seamlessly out of the box without external API keys (explicitly labeled as Local NLP Demo Mode), or upgrades automatically when an OpenAI-compatible `LLM_API_KEY` is configured.

---

## System Architecture

```mermaid
flowchart LR
    User["Candidate (Browser: React + TS)"] -->|REST API| FastAPI["FastAPI Backend"]
    User -->|Consent-Gated Mic & Webcam| Analysis["Speech & CV Endpoints (Ephemeral)"]
    FastAPI --> DB[("PostgreSQL / SQLite")]
    FastAPI --> CV["CV Analysis (pypdf + NLP + TF-IDF)"]
    FastAPI --> QG["Question Generator (EN / AR)"]
    FastAPI --> AE["Rubric Answer Evaluator"]
    Analysis --> Whisper["Faster-Whisper (CPU int8)"]
    Analysis --> Vision["OpenCV + MediaPipe FaceMesh"]
    CV & QG & AE --> LLM["LLM Provider Abstraction (OpenAI-Compatible | Demo Fallback)"]
```

See detailed diagrams in [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) and [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md).

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui components, Framer Motion, Recharts, React Router, Axios |
| **Backend** | Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic |
| **Database** | PostgreSQL 16 (production), SQLite (local development) |
| **AI / ML** | PyTorch (CPU), Hugging Face Transformers, Sentence Transformers, OpenAI-compatible API, Faster-Whisper, OpenCV, MediaPipe, spaCy, Scikit-learn, pypdf |
| **DevOps & QA** | Docker, Docker Compose, GitHub Actions CI, Pytest, Vitest |

---

## Folder Structure

```text
ai-interview-coach/
├── .github/workflows/ci.yml       # Automated Pytest + Vite build + Vitest CI
├── backend/
│   ├── alembic/                   # Database migrations
│   ├── app/
│   │   ├── ai/                    # Independent CV, Question, Answer, Speech, CVision modules
│   │   ├── api/endpoints/         # FastAPI REST endpoints
│   │   ├── core/                  # Config, security (JWT/bcrypt), exceptions
│   │   ├── database/              # Engine, session, seed job roles
│   │   ├── models/                # 12 SQLAlchemy ORM models
│   │   ├── repositories/          # Data access layer
│   │   ├── schemas/               # Pydantic request/response schemas
│   │   └── services/              # Business logic orchestration
│   ├── tests/                     # Pytest integration & unit test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/            # UI primitives, Layout, Recharts visualizations
│   │   ├── contexts/              # Auth, Theme, Toast contexts
│   │   ├── i18n/                  # English & Arabic translations + RTL provider
│   │   ├── pages/                 # All 10 application pages
│   │   ├── services/              # Axios API client
│   │   └── test/                  # Vitest component tests
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── research/                  # Evaluation datasets & measured results JSON
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_DOCUMENTATION.md
│   ├── AI_METHODOLOGY.md
│   ├── MODEL_EVALUATION.md
│   ├── INSTALLATION_GUIDE.md
│   └── CONTRIBUTION_GUIDE.md
├── models/                        # Local model cache README
├── scripts/                       # run_experiments.py, seed_db.py, generate_sample_cv.py
├── docker-compose.yml
├── .env.example
└── LICENSE
```

---

## Installation & Running Locally

### 1. Backend Setup
```bash
cp .env.example .env
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows PowerShell (or source .venv/bin/activate on Linux/macOS)
pip install --upgrade pip
pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python ../scripts/seed_db.py
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Access the app at `http://localhost:5173` and Swagger API docs at `http://localhost:8000/docs`.

---

## Environment Variables

See `.env.example` for all supported variables:
- `DATABASE_URL`: SQLite (`sqlite:///./ai_interview_coach.db`) or PostgreSQL (`postgresql+psycopg2://...`).
- `SECRET_KEY`: JWT signing secret.
- `AI_PROVIDER_MODE`: `auto` | `openai` | `local`.
- `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`: Optional OpenAI-compatible credentials.
- `STORE_RAW_MEDIA`: Defaults to `false` (raw audio/video is never saved).
- `WHISPER_MODEL_SIZE`: Defaults to `tiny` (`int8` on CPU).

---

## Docker Deployment

```bash
cp .env.example .env
docker compose up --build -d
```
- Frontend (Nginx): `http://localhost:3000`
- Backend API Docs: `http://localhost:8000/docs`

---

## API Documentation

Full endpoint reference in [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) and interactive Swagger UI at `/docs`.

---

## AI Modules & Ethical Guardrails

- **CV Analysis**: Strictly grounded in PDF text; never fabricates unmentioned credentials.
- **Speech Analysis**: Measures speaking rate (WPM), pauses, and filler words only—never conflated with intelligence or personality.
- **Computer Vision**: Measures camera framing, face presence, head pose (yaw/pitch), and rough gaze centering in memory—explicitly documented as incapable of detecting honesty, confidence, or emotions.

---

## Automated Testing & Academic Evaluation

```bash
# Backend Pytest (14 tests)
cd backend && pytest -v

# Frontend Build & Vitest (3 tests)
cd frontend && npm run build && npm test

# Reproducible AI Evaluation Benchmarks
python scripts/run_experiments.py
```

Measured benchmark results are documented in [docs/MODEL_EVALUATION.md](docs/MODEL_EVALUATION.md) and `docs/research/results/evaluation_report.json`:
- CV Skill Extraction: **Micro-F1 = 0.9935** (vs. 0.2832 naive baseline)
- Answer Evaluation Rubric: **Pearson r = 0.7904**, **MAE = 17.73** (vs. r = 0.6238 word-count baseline)

---

## Limitations & Future Improvements

- Local NLP fallback cannot verify deep semantic correctness as accurately as large reasoning models without `LLM_API_KEY` configured.
- Scanned image-only PDFs require OCR preprocessing (currently text-based PDFs are supported).
- Future work: Live WebSocket streaming for sub-second audio transcription and multi-turn voice avatar synthesis.

---

## Contributors

Developed as a University Artificial Intelligence Graduation Project by a team of 4 AI students:
- **AI & NLP Engineering** (CV Parsing, Answer Rubric, Evaluation Benchmarks)
- **Speech & Computer Vision** (Faster-Whisper, OpenCV, MediaPipe)
- **Backend & Database Architecture** (FastAPI, SQLAlchemy, Alembic, Security)
- **Frontend UI/UX & DevOps** (React, TypeScript, Tailwind CSS, Docker, GitHub Actions)
