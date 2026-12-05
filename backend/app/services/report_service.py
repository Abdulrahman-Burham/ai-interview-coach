"""Comprehensive Interview Report generation, aggregation, and export service."""

from datetime import datetime, timezone
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.evaluation import InterviewReport
from app.models.interview import InterviewSession
from app.models.user import User
from app.repositories.interview_repo import InterviewRepository


class ReportService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = InterviewRepository(db)

    def complete_and_generate_report(
        self, session_id: int, user: User
    ) -> InterviewReport:
        session = self.repo.get_session_for_user(session_id, user.id)
        if not session:
            raise NotFoundException("InterviewSession")

        evaluations = [q.answer.evaluation for q in session.questions if q.answer and q.answer.evaluation]
        speech_metrics = [q.answer.speech_metric for q in session.questions if q.answer and q.answer.speech_metric]
        visual_metrics = [q.answer.visual_metric for q in session.questions if q.answer and q.answer.visual_metric]

        if evaluations:
            overall = round(sum(e.score for e in evaluations) / len(evaluations), 1)
            technical = round(sum(e.technical_accuracy for e in evaluations) / len(evaluations), 1)
            relevance = round(sum(e.relevance for e in evaluations) / len(evaluations), 1)
            communication = round(sum(e.communication_quality for e in evaluations) / len(evaluations), 1)
        else:
            overall = technical = relevance = communication = 0.0

        speech_score = (
            round(sum(s.fluency_score for s in speech_metrics) / len(speech_metrics), 1)
            if speech_metrics else 0.0
        )
        visual_score = (
            round(sum(v.visual_attention_score for v in visual_metrics) / len(visual_metrics), 1)
            if visual_metrics else 0.0
        )

        # Deduplicate strengths and weaknesses across evaluations
        strengths: List[str] = []
        weaknesses: List[str] = []
        for ev in evaluations:
            for s in ev.strengths_json:
                if s not in strengths:
                    strengths.append(s)
            for w in ev.improvements_json:
                if w not in weaknesses:
                    weaknesses.append(w)

        is_ar = session.language == "ar"
        recommendations = self._build_recommendations(
            technical, relevance, communication, speech_score, bool(speech_metrics), is_ar
        )
        resources = self._build_learning_resources(session.job_role_name, technical, communication, is_ar)

        # Explicitly separate directly measured acoustic/CV/lexical metrics from AI rubric estimates
        avg_wpm = (
            round(sum(s.speaking_rate_wpm for s in speech_metrics) / len(speech_metrics), 1)
            if speech_metrics else 0.0
        )
        total_fillers = sum(s.filler_word_count for s in speech_metrics)
        avg_face_ratio = (
            round(sum(v.face_detected_ratio for v in visual_metrics) / len(visual_metrics), 3)
            if visual_metrics else 0.0
        )
        avg_gaze_center = (
            round(sum(v.centered_gaze_ratio for v in visual_metrics) / len(visual_metrics), 3)
            if visual_metrics else 0.0
        )
        total_words = sum(
            len(q.answer.answer_text.split()) for q in session.questions if q.answer
        )

        measured_summary: Dict[str, Any] = {
            "questions_answered": sum(1 for q in session.questions if q.answer),
            "total_questions": len(session.questions),
            "total_words_written_or_spoken": total_words,
            "avg_speaking_rate_wpm": avg_wpm,
            "total_filler_words": total_fillers,
            "avg_face_presence_ratio": avg_face_ratio,
            "avg_centered_gaze_ratio": avg_gaze_center,
            "measurement_note": (
                "Values above are directly measured counts/ratios from text, audio, and webcam frames."
            ),
        }

        is_demo = any(e.evaluation_mode == "demo" for e in evaluations) or session.ai_mode == "demo"
        if is_ar:
            subjective_summary = (
                f"ملخص التقييم الذكي ({'وضع العرض المحلي' if is_demo else 'تقييم LLM'}): "
                f"حقق المتقدم نتيجة إجمالية {overall}/100 لدور {session.job_role_name}. "
                "تُعد درجات التقييم الذكي مؤشرات استرشادية لدعم التدريب الذاتي."
            )
        else:
            subjective_summary = (
                f"AI Assessment Summary ({'Local NLP Demo Mode' if is_demo else 'LLM + Rubric Hybrid'}): "
                f"Overall score {overall}/100 for {session.job_role_name} across "
                f"{measured_summary['questions_answered']} answered questions. "
                "Rubric scores are coaching estimates designed for practice, not automated hiring decisions."
            )

        if session.report:
            report = session.report
        else:
            report = InterviewReport(session_id=session.id)
            self.db.add(report)

        report.overall_score = overall
        report.technical_score = technical
        report.relevance_score = relevance
        report.communication_score = communication
        report.speech_score = speech_score
        report.visual_score = visual_score
        report.strengths_json = strengths[:6]
        report.weaknesses_json = weaknesses[:6]
        report.recommendations_json = recommendations
        report.learning_resources_json = resources
        report.measured_metrics_summary_json = measured_summary
        report.subjective_assessment_summary = subjective_summary
        report.is_demo_mode = is_demo

        session.status = "completed"
        session.completed_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(report)
        return report

    def get_report_payload(self, session_id: int, user: User) -> Dict[str, Any]:
        session = self.repo.get_session_for_user(session_id, user.id)
        if not session:
            raise NotFoundException("InterviewSession")

        report = session.report
        if not report:
            report = self.complete_and_generate_report(session_id, user)
            session = self.repo.get_session_for_user(session_id, user.id)

        question_breakdown = []
        for q in session.questions:
            ans = q.answer
            question_breakdown.append({
                "question_id": q.id,
                "order_index": q.order_index,
                "question_text": q.question_text,
                "question_type": q.question_type,
                "topic": q.topic,
                "answer_text": ans.answer_text if ans else None,
                "input_mode": ans.input_mode if ans else None,
                "duration_seconds": ans.duration_seconds if ans else 0,
                "evaluation": {
                    "score": ans.evaluation.score,
                    "relevance": ans.evaluation.relevance,
                    "clarity": ans.evaluation.clarity,
                    "completeness": ans.evaluation.completeness,
                    "technical_accuracy": ans.evaluation.technical_accuracy,
                    "logical_structure": ans.evaluation.logical_structure,
                    "example_usage": ans.evaluation.example_usage,
                    "communication_quality": ans.evaluation.communication_quality,
                    "feedback": ans.evaluation.feedback,
                    "strengths": ans.evaluation.strengths_json,
                    "improvements": ans.evaluation.improvements_json,
                    "rubric_breakdown": ans.evaluation.rubric_breakdown_json,
                    "evaluation_mode": ans.evaluation.evaluation_mode,
                } if ans and ans.evaluation else None,
                "speech_metric": {
                    "word_count": ans.speech_metric.word_count,
                    "duration_seconds": ans.speech_metric.duration_seconds,
                    "speaking_rate_wpm": ans.speech_metric.speaking_rate_wpm,
                    "pause_count": ans.speech_metric.pause_count,
                    "total_silence_seconds": ans.speech_metric.total_silence_seconds,
                    "filler_word_count": ans.speech_metric.filler_word_count,
                    "filler_words": ans.speech_metric.filler_words_json,
                    "fluency_score": ans.speech_metric.fluency_score,
                    "detected_language": ans.speech_metric.detected_language,
                    "transcription_engine": ans.speech_metric.transcription_engine,
                } if ans and ans.speech_metric else None,
                "visual_metric": {
                    "frames_analyzed": ans.visual_metric.frames_analyzed,
                    "face_detected_ratio": ans.visual_metric.face_detected_ratio,
                    "avg_head_yaw_deg": ans.visual_metric.avg_head_yaw_deg,
                    "avg_head_pitch_deg": ans.visual_metric.avg_head_pitch_deg,
                    "head_movement_variance": ans.visual_metric.head_movement_variance,
                    "centered_gaze_ratio": ans.visual_metric.centered_gaze_ratio,
                    "visual_attention_score": ans.visual_metric.visual_attention_score,
                    "dominant_gaze_direction": ans.visual_metric.dominant_gaze_direction,
                    "limitations_notice": ans.visual_metric.limitations_notice,
                    "cv_engine": ans.visual_metric.cv_engine,
                } if ans and ans.visual_metric else None,
            })

        all_sessions = self.repo.list_sessions_for_user(user.id)
        comparisons = [
            {
                "session_id": s.id,
                "title": s.title,
                "job_role_name": s.job_role_name,
                "overall_score": s.report.overall_score,
                "technical_score": s.report.technical_score,
                "communication_score": s.report.communication_score,
                "created_at": s.created_at,
            }
            for s in all_sessions
            if s.report is not None
        ][:10]

        return {
            "session_id": session.id,
            "title": session.title,
            "job_role_name": session.job_role_name,
            "language": session.language,
            "difficulty": session.difficulty,
            "interview_type": session.interview_type,
            "overall_score": report.overall_score,
            "technical_score": report.technical_score,
            "relevance_score": report.relevance_score,
            "communication_score": report.communication_score,
            "speech_score": report.speech_score,
            "visual_score": report.visual_score,
            "strengths": report.strengths_json,
            "weaknesses": report.weaknesses_json,
            "recommendations": report.recommendations_json,
            "learning_resources": report.learning_resources_json,
            "measured_metrics_summary": report.measured_metrics_summary_json,
            "subjective_assessment_summary": report.subjective_assessment_summary,
            "is_demo_mode": report.is_demo_mode,
            "question_breakdown": question_breakdown,
            "previous_sessions_comparison": comparisons,
            "created_at": report.created_at,
        }

    def _build_recommendations(
        self,
        technical: float,
        relevance: float,
        communication: float,
        speech: float,
        has_speech: bool,
        is_ar: bool,
    ) -> List[str]:
        recs: List[str] = []
        if is_ar:
            if technical < 75:
                recs.append("عزّز إجاباتك التقنية بذكر المفاهيم الأساسية ومقايضات التصميم (Trade-offs) والاختبارات.")
            if relevance < 75:
                recs.append("اقرأ السؤال بعناية وأجب مباشرة عن النقطة المطلوبة قبل إضافة تفاصيل جانبية.")
            if communication < 75:
                recs.append("استخدم هيكلة واضحة مثل أسلوب STAR في الأسئلة السلوكية وأضف أمثلة عملية بالأرقام.")
            if has_speech and speech < 75:
                recs.append("حافظ على سرعة تحدث متوازنة (120-150 كلمة/دقيقة) وقلل من كلمات الحشو.")
            if not recs:
                recs.append("أداء ممتاز! انتقل إلى مستوى صعوبة أعلى مع أسئلة المتابعة لتعزيز الجاهزية.")
        else:
            if technical < 75:
                recs.append("Deepen technical answers by explicitly explaining architecture trade-offs, edge cases, and validation.")
            if relevance < 75:
                recs.append("Anchor the first two sentences directly to the question prompt before expanding with background context.")
            if communication < 75:
                recs.append("Structure behavioral and scenario answers using STAR (Situation, Task, Action, measurable Result).")
            if has_speech and speech < 75:
                recs.append("Aim for a steady conversational pace (115–155 WPM) and pause briefly instead of using filler words.")
            if not recs:
                recs.append("Strong overall performance! Challenge yourself with 'Hard' difficulty sessions and follow-up probing.")
        return recs

    def _build_learning_resources(
        self, role_name: str, technical: float, communication: float, is_ar: bool
    ) -> List[Dict[str, str]]:
        resources = [
            {
                "title": "System Design Primer (GitHub)" if not is_ar else "دليل تصميم الأنظمة (System Design Primer)",
                "category": "Technical Architecture",
                "url": "https://github.com/donnemartin/system-design-primer",
            },
            {
                "title": "STAR Behavioral Interview Guide" if not is_ar else "دليل المقابلات السلوكية بأسلوب STAR",
                "category": "Communication",
                "url": "https://www.themuse.com/advice/star-interview-method",
            },
            {
                "title": f"{role_name} Roadmap & Core Competencies",
                "category": "Role Preparation",
                "url": "https://roadmap.sh",
            },
        ]
        if technical < 75:
            resources.append({
                "title": "Machine Learning & Engineering Evaluation Metrics",
                "category": "Fundamentals",
                "url": "https://scikit-learn.org/stable/modules/model_evaluation.html",
            })
        return resources
