"""Speech-to-Text Transcription Module using Faster-Whisper (CPU-friendly)."""

import io
import logging
import os
import tempfile
import wave
from typing import Any, Dict, List, Optional

import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)

_whisper_model_instance = None


def _get_whisper_model():
    """Lazy-load Faster-Whisper model on CPU with int8 quantization."""
    global _whisper_model_instance
    if _whisper_model_instance is None:
        from faster_whisper import WhisperModel

        _whisper_model_instance = WhisperModel(
            settings.WHISPER_MODEL_SIZE,
            device=settings.WHISPER_DEVICE,
            compute_type=settings.WHISPER_COMPUTE_TYPE,
        )
    return _whisper_model_instance


def _inspect_wav_duration_and_pauses(audio_bytes: bytes) -> Dict[str, Any]:
    """Compute acoustic duration and silence gaps from WAV PCM bytes if valid WAV."""
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            if rate <= 0 or frames <= 0:
                return {"duration_seconds": 0.0, "pause_count": 0, "total_silence_seconds": 0.0}

            raw = wf.readframes(frames)
            dtype = np.int16 if sampwidth == 2 else np.int8
            samples = np.frombuffer(raw, dtype=dtype).astype(np.float32)
            if channels > 1:
                samples = samples.reshape(-1, channels).mean(axis=1)

            duration = frames / float(rate)
            # Analyze 100ms windows for low-energy pauses
            win_size = max(1, int(rate * 0.1))
            num_wins = len(samples) // win_size
            if num_wins == 0:
                return {"duration_seconds": round(duration, 2), "pause_count": 0, "total_silence_seconds": 0.0}

            rms = np.sqrt(np.mean(samples[: num_wins * win_size].reshape(num_wins, win_size) ** 2, axis=1))
            max_rms = float(np.max(rms)) if np.max(rms) > 0 else 1.0
            threshold = max(15.0, max_rms * 0.05)
            is_silent = rms < threshold

            pause_count = 0
            silent_windows = int(np.sum(is_silent))
            in_pause = False
            consecutive_silent = 0
            for flag in is_silent:
                if flag:
                    consecutive_silent += 1
                    if consecutive_silent >= 5 and not in_pause:  # >= 0.5s silence
                        pause_count += 1
                        in_pause = True
                else:
                    consecutive_silent = 0
                    in_pause = False

            return {
                "duration_seconds": round(duration, 2),
                "pause_count": pause_count,
                "total_silence_seconds": round(silent_windows * 0.1, 2),
            }
    except Exception:
        return {"duration_seconds": 0.0, "pause_count": 0, "total_silence_seconds": 0.0}


def transcribe_audio_bytes(
    audio_bytes: bytes,
    filename: str = "audio.wav",
    language_hint: Optional[str] = None,
    allow_model_download: bool = True,
) -> Dict[str, Any]:
    """
    Transcribe uploaded audio bytes using Faster-Whisper (CPU).
    Audio is processed via an ephemeral temp file and deleted immediately (not persisted).
    """
    acoustic = _inspect_wav_duration_and_pauses(audio_bytes)
    suffix = os.path.splitext(filename)[1] or ".wav"

    if not allow_model_download:
        return {
            "transcript": "",
            "detected_language": language_hint or "en",
            "duration_seconds": acoustic["duration_seconds"],
            "pause_count": acoustic["pause_count"],
            "total_silence_seconds": acoustic["total_silence_seconds"],
            "segments": [],
            "engine": "acoustic-only",
        }

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        model = _get_whisper_model()
        lang_arg = language_hint if language_hint in ("en", "ar") else None
        segments_iter, info = model.transcribe(
            tmp_path,
            language=lang_arg,
            vad_filter=True,
            beam_size=1,
        )
        segments_list: List[Dict[str, Any]] = []
        texts: List[str] = []
        last_end = 0.0
        pause_count = acoustic["pause_count"]
        silence_acc = acoustic["total_silence_seconds"]

        for seg in segments_iter:
            seg_text = seg.text.strip()
            if seg_text:
                texts.append(seg_text)
            if acoustic["duration_seconds"] == 0.0 and seg.start - last_end >= 0.6:
                pause_count += 1
                silence_acc += (seg.start - last_end)
            last_end = max(last_end, seg.end)
            segments_list.append({
                "start": round(seg.start, 2),
                "end": round(seg.end, 2),
                "text": seg_text,
            })

        duration = acoustic["duration_seconds"] or round(getattr(info, "duration", last_end), 2)
        return {
            "transcript": " ".join(texts).strip(),
            "detected_language": getattr(info, "language", language_hint or "en"),
            "duration_seconds": duration,
            "pause_count": pause_count,
            "total_silence_seconds": round(silence_acc, 2),
            "segments": segments_list,
            "engine": f"faster-whisper-{settings.WHISPER_MODEL_SIZE}",
        }
    except Exception as exc:
        logger.warning("Faster-Whisper transcription failed (%s); returning acoustic metadata only.", exc)
        return {
            "transcript": "",
            "detected_language": language_hint or "en",
            "duration_seconds": acoustic["duration_seconds"],
            "pause_count": acoustic["pause_count"],
            "total_silence_seconds": acoustic["total_silence_seconds"],
            "segments": [],
            "engine": "fallback-unavailable",
        }
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
