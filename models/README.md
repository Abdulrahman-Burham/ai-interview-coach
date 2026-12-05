# Local AI Models Directory

This directory stores optional cached local model weights for CPU inference:

- **Faster-Whisper (`tiny` / `base` `int8`)**: Automatically downloaded on first speech transcription call if `WHISPER_MODEL_SIZE` is configured and audio is submitted.
- **Sentence Transformers (`all-MiniLM-L6-v2`)**: Optional semantic embedding model for CV-to-role and answer similarity scoring.
- **MediaPipe FaceMesh**: Bundled inside the `mediapipe` Python wheel.

Binary model files (`*.bin`, `*.pt`, `*.safetensors`, `*.onnx`) are excluded via `.gitignore` to keep the Git repository lightweight.
