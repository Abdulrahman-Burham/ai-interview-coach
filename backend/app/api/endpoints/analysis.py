"""Standalone AI Analysis endpoints for Speech, Computer Vision, and Answer Evaluation."""

from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.ai.answer_evaluation import evaluate_answer
from app.ai.computer_vision import analyze_video_frames, decode_base64_image
from app.ai.speech_analysis import analyze_speech_metrics, transcribe_audio_bytes
from app.core.config import settings
from app.core.dependencies import get_current_user
from app.core.exceptions import BadRequestException
from app.models.user import User
from app.schemas.analysis import (
    AnswerAnalyzeRequest,
    AnswerAnalyzeResponse,
    SpeechAnalyzeResponse,
    SpeechAnalyzeTextRequest,
    VideoAnalyzeResponse,
    VideoFrameAnalyzeRequest,
)

router = APIRouter(prefix="/analysis", tags=["AI Analysis Modules"])


@router.post("/answer", response_model=AnswerAnalyzeResponse)
def analyze_answer_endpoint(
    payload: AnswerAnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    """Evaluate an interview answer against the explainable scoring rubric."""
    return evaluate_answer(
        question_text=payload.question_text,
        answer_text=payload.answer_text,
        question_type=payload.question_type,
        job_role=payload.job_role,
        language=payload.language,
        expected_concepts=payload.expected_concepts,
    )


@router.post("/speech", response_model=SpeechAnalyzeResponse)
async def analyze_speech_audio(
    file: UploadFile = File(...),
    language: str = Form(default="en"),
    duration_seconds: Optional[float] = Form(default=None),
    fallback_transcript: Optional[str] = Form(default=None),
    microphone_consent: bool = Form(default=False),
    current_user: User = Depends(get_current_user),
):
    """
    Transcribe uploaded microphone audio via Faster-Whisper and compute speech metrics.
    Raw audio is processed ephemerally in memory/temp and deleted immediately (not stored).
    """
    if not microphone_consent:
        raise BadRequestException("Explicit microphone consent is required before analyzing speech audio.")

    audio_bytes = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if not audio_bytes or len(audio_bytes) > max_bytes:
        raise BadRequestException("Audio payload is empty or exceeds maximum allowed size.")

    transcription = transcribe_audio_bytes(
        audio_bytes=audio_bytes,
        filename=file.filename or "recording.wav",
        language_hint=language,
    )
    transcript = transcription["transcript"] or (fallback_transcript or "")
    effective_duration = float(
        duration_seconds or transcription["duration_seconds"] or max(1.0, len(transcript.split()) / 2.2)
    )
    return analyze_speech_metrics(
        transcript=transcript,
        duration_seconds=effective_duration,
        language=transcription.get("detected_language", language),
        pause_count=transcription.get("pause_count", 0),
        total_silence_seconds=transcription.get("total_silence_seconds", 0.0),
        transcription_engine=transcription.get("engine", "faster-whisper"),
    )


@router.post("/speech-text", response_model=SpeechAnalyzeResponse)
def analyze_speech_from_transcript(
    payload: SpeechAnalyzeTextRequest,
    current_user: User = Depends(get_current_user),
):
    """Compute speaking rate, pause, and filler word metrics from a speech transcript."""
    return analyze_speech_metrics(
        transcript=payload.transcript,
        duration_seconds=payload.duration_seconds,
        language=payload.language,
        pause_count=payload.pause_count,
        total_silence_seconds=payload.total_silence_seconds,
        transcription_engine="web-speech-or-text",
    )


@router.post("/video", response_model=VideoAnalyzeResponse)
def analyze_video_endpoint(
    payload: VideoFrameAnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Analyze webcam frames in memory using OpenCV + MediaPipe FaceMesh.
    Requires explicit camera_consent=True. Raw video/images are never stored.
    """
    if not payload.camera_consent:
        raise BadRequestException("Explicit camera consent is required for visual analysis.")

    decoded_frames = []
    for b64 in payload.frames_base64:
        img = decode_base64_image(b64)
        if img is not None:
            decoded_frames.append(img)

    if not decoded_frames:
        raise BadRequestException("No valid image frames could be decoded.")

    return analyze_video_frames(decoded_frames)
