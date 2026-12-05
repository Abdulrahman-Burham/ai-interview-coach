"""Generate a sample PDF CV in scripts/ for live academic demos."""

from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def main():
    out_path = Path(__file__).resolve().parent / "sample_candidate_cv.pdf"
    c = canvas.Canvas(str(out_path), pagesize=letter)
    lines = [
        "Abdulrahman Burham",
        "Email: abdulrahman@university.edu",
        "Summary",
        "Senior Artificial Intelligence student passionate about NLP, Computer Vision, and full-stack ML systems.",
        "Education",
        "Bachelor of Science in Artificial Intelligence (2022 - 2026)",
        "Technical Skills",
        "Python, PyTorch, Scikit-learn, Hugging Face, Transformers, OpenCV, MediaPipe, FastAPI, React, TypeScript, Docker, Git, PostgreSQL",
        "Experience",
        "AI Engineering Intern at Innovation Lab (2025 - Present)",
        "- Engineered FastAPI microservices and NLP text extraction pipelines with 92% F1 score.",
        "- Built real-time webcam landmark analysis using OpenCV and MediaPipe.",
        "Projects",
        "AI Interview Coach: Multimodal interview simulation platform integrating Whisper, OpenCV, and LLMs.",
        "Certifications",
        "Deep Learning Specialization | Docker Essentials",
    ]
    y = 750
    for line in lines:
        c.drawString(50, y, line)
        y -= 18
    c.save()
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
