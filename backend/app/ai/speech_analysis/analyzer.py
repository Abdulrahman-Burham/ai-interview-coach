"""Speech fluency, speaking rate, pause, and filler-word analysis."""

import re
from typing import Any, Dict


FILLER_WORDS_EN = [
    "um", "uh", "erm", "ah", "like", "you know", "basically",
    "actually", "literally", "sort of", "kind of", "i mean",
]

FILLER_WORDS_AR = [
    "يعني", "امم", "اه", "أه", "بصراحة", "تقريبا", "تقريباً", "نوعا ما", "نوعاً ما",
]

SPEECH_DISCLAIMER = (
    "Speech metrics measure observable pacing, pauses, and lexical filler frequency only. "
    "They do not measure intelligence, personality, honesty, or native fluency."
)


def analyze_speech_metrics(
    transcript: str,
    duration_seconds: float,
    language: str = "en",
    pause_count: int = 0,
    total_silence_seconds: float = 0.0,
    transcription_engine: str = "text",
) -> Dict[str, Any]:
    """Analyze speaking rate (WPM), pauses, filler words, and pacing fluency."""
    words = re.findall(r"[A-Za-z0-9\u0600-\u06FF'-]+", transcript)
    word_count = len(words)
    effective_duration = max(1.0, float(duration_seconds))
    speaking_rate_wpm = round((word_count / effective_duration) * 60.0, 1)

    lower_text = transcript.lower()
    filler_counts: Dict[str, int] = {}
    fillers = FILLER_WORDS_AR if language == "ar" else FILLER_WORDS_EN
    for filler in fillers:
        pattern = rf"(?<![A-Za-z0-9\u0600-\u06FF]){re.escape(filler)}(?![A-Za-z0-9\u0600-\u06FF])"
        matches = re.findall(pattern, lower_text)
        if matches:
            filler_counts[filler] = len(matches)

    total_fillers = sum(filler_counts.values())
    filler_ratio = (total_fillers / max(1, word_count))

    # Ideal conversational interview pace is roughly 110-160 WPM
    if word_count == 0:
        pace_score = 0.0
    elif 110 <= speaking_rate_wpm <= 165:
        pace_score = 95.0
    elif 85 <= speaking_rate_wpm < 110 or 165 < speaking_rate_wpm <= 190:
        pace_score = 80.0
    else:
        pace_score = 62.0

    silence_ratio = min(1.0, total_silence_seconds / effective_duration)
    filler_penalty = min(35.0, filler_ratio * 180.0)
    silence_penalty = min(25.0, silence_ratio * 40.0)
    fluency_score = round(max(0.0, min(100.0, pace_score - filler_penalty - silence_penalty)), 1)

    return {
        "transcript": transcript,
        "word_count": word_count,
        "duration_seconds": round(float(duration_seconds), 2),
        "speaking_rate_wpm": speaking_rate_wpm,
        "pause_count": int(pause_count),
        "total_silence_seconds": round(float(total_silence_seconds), 2),
        "filler_word_count": total_fillers,
        "filler_words": filler_counts,
        "fluency_score": fluency_score,
        "detected_language": language,
        "transcription_engine": transcription_engine,
        "interpretation_note": SPEECH_DISCLAIMER,
    }
