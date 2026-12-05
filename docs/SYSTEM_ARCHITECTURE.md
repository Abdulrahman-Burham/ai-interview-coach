# System Architecture

## Overview

**AI Interview Coach** uses a modular layered architecture separating the React/TypeScript SPA frontend, FastAPI REST backend, relational persistence layer, and independent multimodal AI pipelines.

## High-Level Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Frontend SPA (React + TypeScript + Vite)"]
        UI["Pages & UI Components (Tailwind + shadcn/ui)"]
        Media["Browser WebRTC (Webcam & Mic with Explicit Consent)"]
        Charts["Analytics & Progress Charts (Recharts)"]
    end

    subgraph API["Backend API Layer (FastAPI + Pydantic)"]
        AuthAPI["Auth & User Isolation (JWT + bcrypt)"]
        CVAPI["CV Upload & Analysis API"]
        IntAPI["Interview Simulation & Answer API"]
        AnalysisAPI["Standalone Speech / Video / Answer APIs"]
        ReportAPI["Report & Export API"]
    end

    subgraph AI["Modular AI & ML Engines (backend/app/ai/)"]
        LLM["LLM Provider Abstraction (OpenAI-Compatible | Local Demo Fallback)"]
        CVMod["CV Analysis (pypdf + NLP Taxonomy + TF-IDF Matcher)"]
        QGen["Dynamic Question Generator (EN & AR)"]
        AEval["Rubric Answer Evaluator (TF-IDF + Discourse + Concept Coverage)"]
        Speech["Speech Analysis (Faster-Whisper CPU + WPM/Pause/Filler)"]
        Vision["Computer Vision (OpenCV + MediaPipe FaceMesh + solvePnP)"]
    end

    subgraph Storage["Persistence Layer"]
        DB[("PostgreSQL (Prod) / SQLite (Dev)")]
        Files["Isolated User CV Storage (No Raw Audio/Video Saved)"]
    end

    UI -->|REST JSON / FormData| API
    Media -->|Ephemeral Frames / Audio Blobs| AnalysisAPI
    API --> AuthAPI
    API --> CVAPI
    API --> IntAPI
    API --> AnalysisAPI
    API --> ReportAPI

    CVAPI --> CVMod
    IntAPI --> QGen
    IntAPI --> AEval
    AnalysisAPI --> Speech
    AnalysisAPI --> Vision
    QGen --> LLM
    AEval --> LLM
    CVMod --> LLM

    API --> DB
    CVAPI --> Files
```

## End-to-End Interview Simulation Flow

```mermaid
sequenceDiagram
    actor Candidate
    participant FE as React Frontend
    participant BE as FastAPI Backend
    participant AI as AI Modules (NLP / Whisper / MediaPipe)
    participant DB as SQLAlchemy DB

    Candidate->>FE: Upload PDF CV & Select Job Role
    FE->>BE: POST /api/cv/upload
    BE->>AI: pypdf + NLP Skill Extraction + TF-IDF Role Match
    AI-->>BE: Grounded Candidate Profile
    BE->>DB: Store UploadedCV & ExtractedSkills
    BE-->>FE: CV Analysis + Skill Gap

    Candidate->>FE: Configure Interview & Grant Camera/Mic Consent
    FE->>BE: POST /api/interviews/ & POST /start
    BE->>AI: Generate Personalized Questions (EN/AR)
    BE->>DB: Persist InterviewSession & Questions
    BE-->>FE: Session Ready

    loop Each Question
        Candidate->>FE: Answer via Voice/Webcam or Text
        FE->>BE: POST /api/analysis/video & /speech (optional, ephemeral)
        FE->>BE: POST /api/interviews/{id}/answer
        BE->>AI: Evaluate Answer Rubric (+ Follow-up if requested)
        BE->>DB: Save Answer, Evaluation, SpeechMetric, VisualMetric
        BE-->>FE: Real-Time Score & Feedback
    end

    Candidate->>FE: Finish Interview
    FE->>BE: POST /api/interviews/{id}/complete
    BE->>DB: Aggregate InterviewReport & History Comparison
    BE-->>FE: Comprehensive Performance Report
```

## Design Principles

1. **Strict User Isolation**: All CVs, interview sessions, and reports filter queries by `current_user.id`.
2. **Privacy by Default**: `STORE_RAW_MEDIA=false` ensures webcam frames and microphone recordings are processed ephemerally in memory/temporary buffers and discarded immediately.
3. **Graceful AI Provider Abstraction**: Works out of the box in `demo` (local NLP/ML) mode without external API keys, or upgrades seamlessly when `LLM_API_KEY` is configured.
