"""FastAPI application entrypoint for AI Interview Coach."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.database.seed import seed_job_roles
from app.database.session import SessionLocal, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_job_roles(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI Interview Coach – Intelligent AI-Powered Job Interview Simulation and Assessment System. "
        "Integrates CV NLP extraction, dynamic question generation, rubric-based answer evaluation, "
        "Whisper speech analysis, and MediaPipe/OpenCV visual attention indicators."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["System"])
def health_check():
    """Health check and active AI provider status."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "ai_provider_mode": "openai" if (settings.AI_PROVIDER_MODE != "local" and settings.is_llm_configured) else "demo",
        "store_raw_media": settings.STORE_RAW_MEDIA,
    }
