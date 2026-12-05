# Installation & Deployment Guide

## Prerequisites

- **Python** 3.11+
- **Node.js** 20+ (tested with v22.14.0) and **npm**
- **Git**
- Optional: **Docker & Docker Compose** (for containerized PostgreSQL + Nginx production deployment)

## Option A: Local Development (SQLite, Zero External API Keys Required)

### 1. Configure Environment
```bash
cp .env.example .env
```
By default, `.env.example` uses SQLite (`sqlite:///./ai_interview_coach.db`) and `AI_PROVIDER_MODE="auto"` (runs in explicit Local NLP Demo Mode unless `LLM_API_KEY` is provided).

### 2. Backend Setup
```bash
cd backend
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install --upgrade pip
pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

# Initialize & seed database
python ../scripts/seed_db.py

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```
API docs will be available at `http://localhost:8000/docs`.

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Option B: Production Deployment with Docker Compose (PostgreSQL + Nginx)

```bash
cp .env.example .env
# Edit .env to set a strong SECRET_KEY and optional LLM_API_KEY
docker compose up --build -d
```
- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/docs`
- PostgreSQL: `db:5432` (persisted in `postgres_data` Docker volume)

## Database Migrations (Alembic)

```bash
cd backend
alembic upgrade head
```
