# API Documentation

Interactive OpenAPI / Swagger UI is automatically served by FastAPI at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

All protected endpoints require a JWT Bearer token via `Authorization: Bearer <token>`.

## Authentication & Profile

| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register a new candidate account | Public |
| `POST` | `/api/auth/login` | Authenticate and obtain JWT access token | Public |
| `POST` | `/api/auth/forgot-password` | Queue password reset request | Public |
| `GET` | `/api/auth/me` | Fetch current user & consent profile | Bearer |
| `PUT` | `/api/users/profile` | Update profile, language, & privacy consents | Bearer |
| `DELETE` | `/api/users/data` | Delete all CVs & interview history owned by user | Bearer |

## CV Management

| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/cv/upload` | Upload PDF CV (`multipart/form-data`), parse, and match role | Bearer |
| `GET` | `/api/cv/` | List user's uploaded CVs | Bearer |
| `GET` | `/api/cv/{cv_id}/analysis` | Get structured CV extraction & skill match | Bearer |
| `POST` | `/api/cv/{cv_id}/compare` | Recompute skill gap against another `job_role_slug` | Bearer |
| `DELETE` | `/api/cv/{cv_id}` | Delete CV record and PDF file | Bearer |

## Job Roles & Interviews

| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/job-roles/` | List supported bilingual job roles | Public |
| `POST` | `/api/interviews/` | Generate personalized interview session & questions | Bearer |
| `GET` | `/api/interviews/` | List user's interview sessions | Bearer |
| `GET` | `/api/interviews/{id}` | Get session details and questions | Bearer |
| `POST` | `/api/interviews/{id}/start` | Record explicit media consents and start session | Bearer |
| `POST` | `/api/interviews/{id}/answer` | Submit answer, compute rubric eval, optional follow-up | Bearer |
| `POST` | `/api/interviews/{id}/complete` | Complete session and compile `InterviewReport` | Bearer |

## Standalone AI Analysis & Reports

| Method | Endpoint | Description | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/analysis/answer` | Evaluate standalone Q&A pair | Bearer |
| `POST` | `/api/analysis/speech` | Ephemeral Faster-Whisper transcription & fluency metrics (`microphone_consent=true`) | Bearer |
| `POST` | `/api/analysis/speech-text` | Compute WPM, pause, and filler metrics from transcript | Bearer |
| `POST` | `/api/analysis/video` | In-memory OpenCV + MediaPipe frame analysis (`camera_consent=true`) | Bearer |
| `GET` | `/api/reports/{interview_id}` | Retrieve comprehensive report + historical comparison | Bearer |
| `GET` | `/api/reports/{interview_id}/export?format=json\|markdown` | Download report as JSON or Markdown | Bearer |
