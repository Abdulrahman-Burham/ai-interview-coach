export type Language = "en" | "ar";

export interface UserProfile {
  id: number;
  user_id: number;
  headline?: string | null;
  target_role?: string | null;
  experience_level: "student" | "entry" | "mid" | "senior";
  university?: string | null;
  bio?: string | null;
  camera_consent: boolean;
  microphone_consent: boolean;
  data_retention_days: number;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  preferred_language: Language;
  created_at: string;
  profile?: UserProfile | null;
}

export interface ExtractedSkill {
  id: number;
  skill_name: string;
  category: string;
  proficiency_hint?: string | null;
  confidence: number;
}

export interface CVListItem {
  id: number;
  filename: string;
  file_size_bytes: number;
  candidate_name?: string | null;
  analysis_mode: string;
  is_active: boolean;
  created_at: string;
  skill_count: number;
}

export interface SkillMatchResult {
  match_score?: number;
  matched_required_skills?: string[];
  missing_required_skills?: string[];
  matched_preferred_skills?: string[];
  missing_preferred_skills?: string[];
  semantic_similarity?: number;
  job_role_slug?: string;
  job_role_title?: string;
}

export interface CVAnalysis {
  id: number;
  filename: string;
  file_size_bytes: number;
  candidate_name?: string | null;
  email?: string | null;
  summary?: string | null;
  education: Array<{ institution_or_degree: string; years?: string | null }>;
  experience: Array<{ role_and_org: string; highlights: string[] }>;
  projects: Array<{ name: string; description: string }>;
  certifications: string[];
  keywords: string[];
  skills: ExtractedSkill[];
  skill_match: SkillMatchResult;
  analysis_mode: string;
  raw_text_preview: string;
  created_at: string;
}

export interface JobRole {
  id: number;
  slug: string;
  title_en: string;
  title_ar: string;
  category: string;
  description_en: string;
  description_ar: string;
  required_skills: string[];
  preferred_skills: string[];
  competencies: string[];
}

export interface InterviewQuestion {
  id: number;
  order_index: number;
  question_text: string;
  question_type: string;
  difficulty: string;
  topic?: string | null;
  expected_concepts?: string | null;
  is_follow_up: boolean;
  parent_question_id?: number | null;
  answered: boolean;
}

export interface AnswerEvaluation {
  score: number;
  relevance: number;
  clarity: number;
  completeness: number;
  technical_accuracy: number;
  logical_structure: number;
  example_usage: number;
  communication_quality: number;
  feedback: string;
  strengths: string[];
  improvements: string[];
  rubric_breakdown: Record<string, unknown>;
  evaluation_mode: string;
}

export interface SpeechMetric {
  transcript?: string;
  word_count: number;
  duration_seconds: number;
  speaking_rate_wpm: number;
  pause_count: number;
  total_silence_seconds: number;
  filler_word_count: number;
  filler_words: Record<string, number>;
  fluency_score: number;
  detected_language: string;
  transcription_engine: string;
  interpretation_note?: string;
}

export interface VisualMetric {
  frames_analyzed: number;
  face_detected_ratio: number;
  avg_head_yaw_deg: number;
  avg_head_pitch_deg: number;
  head_movement_variance: number;
  centered_gaze_ratio: number;
  visual_attention_score: number;
  dominant_gaze_direction: string;
  limitations_notice: string;
  cv_engine: string;
}

export interface InterviewSessionSummary {
  id: number;
  title: string;
  job_role_name: string;
  language: Language;
  difficulty: string;
  interview_type: string;
  num_questions: number;
  status: "created" | "in_progress" | "completed";
  ai_mode: string;
  overall_score?: number | null;
  created_at: string;
  completed_at?: string | null;
}

export interface InterviewSessionDetail {
  id: number;
  title: string;
  job_role_name: string;
  cv_id?: number | null;
  job_role_id?: number | null;
  language: Language;
  difficulty: string;
  interview_type: string;
  num_questions: number;
  status: "created" | "in_progress" | "completed";
  camera_enabled: boolean;
  microphone_enabled: boolean;
  ai_mode: string;
  started_at?: string | null;
  completed_at?: string | null;
  created_at: string;
  questions: InterviewQuestion[];
}

export interface QuestionReportItem {
  question_id: number;
  order_index: number;
  question_text: string;
  question_type: string;
  topic?: string | null;
  answer_text?: string | null;
  input_mode?: string | null;
  duration_seconds: number;
  evaluation?: AnswerEvaluation | null;
  speech_metric?: SpeechMetric | null;
  visual_metric?: VisualMetric | null;
}

export interface InterviewReport {
  session_id: number;
  title: string;
  job_role_name: string;
  language: Language;
  difficulty: string;
  interview_type: string;
  overall_score: number;
  technical_score: number;
  relevance_score: number;
  communication_score: number;
  speech_score: number;
  visual_score: number;
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  learning_resources: Array<{ title: string; category: string; url: string }>;
  measured_metrics_summary: Record<string, unknown>;
  subjective_assessment_summary: string;
  is_demo_mode: boolean;
  question_breakdown: QuestionReportItem[];
  previous_sessions_comparison: Array<{
    session_id: number;
    title: string;
    job_role_name: string;
    overall_score: number;
    technical_score: number;
    communication_score: number;
    created_at: string;
  }>;
  created_at: string;
}
