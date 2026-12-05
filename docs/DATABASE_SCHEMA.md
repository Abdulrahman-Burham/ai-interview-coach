# Database Schema Documentation

AI Interview Coach uses **SQLAlchemy 2.0** ORM models managed via **Alembic** migrations (`backend/alembic/`), supporting **PostgreSQL** in production and **SQLite** for lightweight local development.

## Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--|| USER_PROFILES : has
    USERS ||--o{ UPLOADED_CVS : owns
    USERS ||--o{ INTERVIEW_SESSIONS : starts
    UPLOADED_CVS ||--o{ EXTRACTED_SKILLS : contains
    JOB_ROLES ||--o{ INTERVIEW_SESSIONS : targets
    UPLOADED_CVS ||--o{ INTERVIEW_SESSIONS : informs
    INTERVIEW_SESSIONS ||--o{ INTERVIEW_QUESTIONS : includes
    INTERVIEW_SESSIONS ||--o{ INTERVIEW_ANSWERS : records
    INTERVIEW_QUESTIONS ||--o| INTERVIEW_ANSWERS : receives
    INTERVIEW_ANSWERS ||--o| ANSWER_EVALUATIONS : scored_by
    INTERVIEW_ANSWERS ||--o| SPEECH_METRICS : measured_by
    INTERVIEW_ANSWERS ||--o| VISUAL_METRICS : measured_by
    INTERVIEW_SESSIONS ||--o| INTERVIEW_REPORTS : summarizes
```

## Tables Summary

| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `users` | Account credentials & language | `id`, `email` (unique), `full_name`, `hashed_password`, `preferred_language` |
| `user_profiles` | Candidate career & privacy consents | `user_id` (FK), `headline`, `target_role`, `camera_consent`, `microphone_consent`, `data_retention_days` |
| `uploaded_cvs` | Parsed resume metadata & JSON sections | `user_id` (FK), `filename`, `content_hash`, `raw_text`, `education_json`, `experience_json`, `skill_match_json` |
| `extracted_skills` | Normalized skills extracted from CV | `cv_id` (FK), `skill_name`, `category`, `confidence` |
| `job_roles` | Bilingual job role catalog & requirements | `slug` (unique), `title_en`, `title_ar`, `required_skills`, `preferred_skills`, `competencies` |
| `interview_sessions` | Interview configuration & lifecycle state | `user_id` (FK), `cv_id` (FK), `job_role_id` (FK), `language`, `difficulty`, `interview_type`, `status`, `ai_mode` |
| `interview_questions` | Generated & follow-up questions | `session_id` (FK), `order_index`, `question_text`, `question_type`, `is_follow_up`, `parent_question_id` |
| `interview_answers` | Candidate text/voice transcript answers | `session_id` (FK), `question_id` (FK), `answer_text`, `input_mode`, `duration_seconds` |
| `answer_evaluations` | Multi-criteria rubric scores & feedback | `answer_id` (FK), `score`, `relevance`, `clarity`, `completeness`, `technical_accuracy`, `rubric_breakdown_json` |
| `speech_metrics` | Acoustic & lexical fluency indicators | `answer_id` (FK), `word_count`, `speaking_rate_wpm`, `pause_count`, `filler_word_count`, `fluency_score` |
| `visual_metrics` | Ephemeral webcam framing indicators | `answer_id` (FK), `frames_analyzed`, `face_detected_ratio`, `avg_head_yaw_deg`, `centered_gaze_ratio`, `limitations_notice` |
| `interview_reports` | Aggregated session report & history | `session_id` (FK), `overall_score`, `technical_score`, `measured_metrics_summary_json`, `is_demo_mode` |
