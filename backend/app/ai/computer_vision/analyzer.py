"""Computer Vision Module using OpenCV and MediaPipe for visual attention indicators."""

import base64
import logging
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)

CV_LIMITATIONS_NOTICE = (
    "Visual indicators measure camera framing, face presence, approximate head pose (yaw/pitch), "
    "and rough gaze centering from 2D webcam frames. They CANNOT detect honesty, confidence, "
    "personality, or emotional states and must NOT be used for definitive candidate judgment."
)

# 3D generic facial model points for solvePnP head pose estimation
_MODEL_POINTS_3D = np.array(
    [
        (0.0, 0.0, 0.0),          # Nose tip (landmark 1)
        (0.0, -330.0, -65.0),     # Chin (landmark 152)
        (-225.0, 170.0, -135.0),  # Left eye left corner (landmark 33)
        (225.0, 170.0, -135.0),   # Right eye right corner (landmark 263)
        (-150.0, -150.0, -125.0), # Left mouth corner (landmark 61)
        (150.0, -150.0, -125.0),  # Right mouth corner (landmark 291)
    ],
    dtype=np.float64,
)

_LANDMARK_INDICES = [1, 152, 33, 263, 61, 291]


def decode_base64_image(data_url_or_b64: str) -> Optional[np.ndarray]:
    """Decode a base64-encoded image (or data URL) into an OpenCV BGR ndarray in memory."""
    try:
        payload = data_url_or_b64.split(",", 1)[1] if "," in data_url_or_b64 else data_url_or_b64
        raw = base64.b64decode(payload)
        arr = np.frombuffer(raw, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None


def _estimate_head_pose_from_landmarks(
    landmarks, img_w: int, img_h: int
) -> Tuple[float, float, str]:
    """Estimate head yaw/pitch degrees and approximate gaze direction from MediaPipe landmarks."""
    image_points = np.array(
        [(landmarks[idx].x * img_w, landmarks[idx].y * img_h) for idx in _LANDMARK_INDICES],
        dtype=np.float64,
    )
    focal_length = float(img_w)
    center = (img_w / 2.0, img_h / 2.0)
    camera_matrix = np.array(
        [[focal_length, 0, center[0]], [0, focal_length, center[1]], [0, 0, 1]],
        dtype=np.float64,
    )
    dist_coeffs = np.zeros((4, 1))
    success, rotation_vec, _ = cv2.solvePnP(
        _MODEL_POINTS_3D, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
    )
    if not success:
        return 0.0, 0.0, "center"

    rmat, _ = cv2.Rodrigues(rotation_vec)
    angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)
    pitch = float(angles[0])
    yaw = float(angles[1])

    # Normalize angles to [-90, 90]
    pitch = max(-60.0, min(60.0, pitch))
    yaw = max(-60.0, min(60.0, yaw))

    if abs(yaw) <= 15.0 and abs(pitch) <= 15.0:
        gaze = "center"
    elif yaw > 15.0:
        gaze = "right"
    elif yaw < -15.0:
        gaze = "left"
    elif pitch > 15.0:
        gaze = "up"
    else:
        gaze = "down"

    return yaw, pitch, gaze


def analyze_video_frames(frames_bgr: List[np.ndarray]) -> Dict[str, Any]:
    """
    Analyze a batch of in-memory BGR frames using MediaPipe FaceMesh (with OpenCV Haar fallback).
    Raw frames are never saved to disk.
    """
    total_frames = len(frames_bgr)
    if total_frames == 0:
        return {
            "frames_analyzed": 0,
            "face_detected_ratio": 0.0,
            "avg_head_yaw_deg": 0.0,
            "avg_head_pitch_deg": 0.0,
            "head_movement_variance": 0.0,
            "centered_gaze_ratio": 0.0,
            "visual_attention_score": 0.0,
            "dominant_gaze_direction": "no_frames",
            "limitations_notice": CV_LIMITATIONS_NOTICE,
            "cv_engine": "none",
        }

    yaws: List[float] = []
    pitches: List[float] = []
    gaze_labels: List[str] = []
    faces_detected = 0
    cv_engine = "mediapipe-facemesh"

    use_mediapipe = False
    face_mesh = None
    try:
        import mediapipe as mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
            face_mesh = mp.solutions.face_mesh.FaceMesh(
                static_image_mode=True,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
            )
            use_mediapipe = True
    except Exception as exc:
        logger.warning("MediaPipe FaceMesh unavailable (%s); falling back to OpenCV Haar.", exc)

    if use_mediapipe and face_mesh is not None:
        try:
            for frame in frames_bgr:
                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = face_mesh.process(rgb)
                if res.multi_face_landmarks:
                    faces_detected += 1
                    lm = res.multi_face_landmarks[0].landmark
                    yaw, pitch, gaze = _estimate_head_pose_from_landmarks(lm, w, h)
                    yaws.append(yaw)
                    pitches.append(pitch)
                    gaze_labels.append(gaze)
        finally:
            face_mesh.close()
    else:
        cv_engine = "opencv-haar-cascade"
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        cascade = cv2.CascadeClassifier(cascade_path)
        for frame in frames_bgr:
            h, w = frame.shape[:2]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            detected = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(40, 40))
            if len(detected) > 0:
                faces_detected += 1
                x, y, fw, fh = detected[0]
                cx = (x + fw / 2.0) / float(w)
                cy = (y + fh / 2.0) / float(h)
                yaw = (cx - 0.5) * 45.0
                pitch = (0.5 - cy) * 35.0
                yaws.append(yaw)
                pitches.append(pitch)
                gaze_labels.append("center" if abs(yaw) <= 15 and abs(pitch) <= 15 else "off_center")

    face_ratio = faces_detected / float(total_frames)
    avg_yaw = float(np.mean(yaws)) if yaws else 0.0
    avg_pitch = float(np.mean(pitches)) if pitches else 0.0
    head_var = float(np.var(yaws) + np.var(pitches)) if len(yaws) > 1 else 0.0
    centered_count = sum(1 for g in gaze_labels if g == "center")
    centered_ratio = (centered_count / float(len(gaze_labels))) if gaze_labels else 0.0

    dominant_gaze = "no_face_detected"
    if gaze_labels:
        dominant_gaze = max(set(gaze_labels), key=gaze_labels.count)

    # Visual attention indicator (framing & orientation stability, NOT emotion/honesty)
    stability_factor = max(0.0, 1.0 - min(1.0, head_var / 400.0))
    attention_score = round(
        (0.50 * face_ratio + 0.35 * centered_ratio + 0.15 * (stability_factor if faces_detected else 0.0)) * 100.0,
        1,
    )

    return {
        "frames_analyzed": total_frames,
        "face_detected_ratio": round(face_ratio, 3),
        "avg_head_yaw_deg": round(avg_yaw, 2),
        "avg_head_pitch_deg": round(avg_pitch, 2),
        "head_movement_variance": round(head_var, 2),
        "centered_gaze_ratio": round(centered_ratio, 3),
        "visual_attention_score": attention_score,
        "dominant_gaze_direction": dominant_gaze,
        "limitations_notice": CV_LIMITATIONS_NOTICE,
        "cv_engine": cv_engine,
    }
