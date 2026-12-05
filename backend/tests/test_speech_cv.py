"""Tests for Speech Analysis and Computer Vision AI modules & endpoints."""

import base64
import io
import wave

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.ai.computer_vision import CV_LIMITATIONS_NOTICE, analyze_video_frames
from app.ai.speech_analysis import SPEECH_DISCLAIMER, analyze_speech_metrics


def _make_blank_image_b64() -> str:
    img = np.zeros((240, 320, 3), dtype=np.uint8)
    cv2.circle(img, (160, 120), 40, (200, 180, 160), -1)
    _, buf = cv2.imencode(".jpg", img)
    return "data:image/jpeg;base64," + base64.b64encode(buf.tobytes()).decode("ascii")


def _make_silent_wav_bytes(duration_sec: float = 1.5, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    n_samples = int(duration_sec * sample_rate)
    samples = (np.sin(2 * np.pi * 440 * np.arange(n_samples) / sample_rate) * 1000).astype(np.int16)
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(samples.tobytes())
    return buf.getvalue()


def test_speech_metrics_wpm_and_fillers():
    transcript = "Um I basically designed a FastAPI backend, you know, with PostgreSQL and Docker."
    res = analyze_speech_metrics(transcript=transcript, duration_seconds=10.0, language="en")
    assert res["word_count"] == 13
    assert res["filler_word_count"] >= 3
    assert "um" in res["filler_words"]
    assert res["speaking_rate_wpm"] == 78.0
    assert res["interpretation_note"] == SPEECH_DISCLAIMER


def test_computer_vision_requires_consent_and_includes_disclaimer(
    client: TestClient, auth_headers: dict[str, str]
):
    frame_b64 = _make_blank_image_b64()

    # Without consent -> 400
    denied = client.post(
        "/api/analysis/video",
        headers=auth_headers,
        json={"frames_base64": [frame_b64], "camera_consent": False},
    )
    assert denied.status_code == 400

    # With consent -> 200
    ok = client.post(
        "/api/analysis/video",
        headers=auth_headers,
        json={"frames_base64": [frame_b64, frame_b64], "camera_consent": True},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["frames_analyzed"] == 2
    assert body["limitations_notice"] == CV_LIMITATIONS_NOTICE


def test_speech_endpoint_consent_and_text_analysis(client: TestClient, auth_headers: dict[str, str]):
    wav_bytes = _make_silent_wav_bytes()

    # Missing microphone consent -> 400
    denied = client.post(
        "/api/analysis/speech",
        headers=auth_headers,
        files={"file": ("test.wav", wav_bytes, "audio/wav")},
        data={"language": "en", "microphone_consent": "false"},
    )
    assert denied.status_code == 400

    # Speech text endpoint
    text_resp = client.post(
        "/api/analysis/speech-text",
        headers=auth_headers,
        json={
            "transcript": "First we benchmarked latency and improved throughput by forty percent.",
            "duration_seconds": 5.0,
            "language": "en",
        },
    )
    assert text_resp.status_code == 200
    assert text_resp.json()["word_count"] == 10
    assert text_resp.json()["speaking_rate_wpm"] == 120.0
