"""Personalized Dynamic Interview Question Generator (English & Arabic)."""

import random
from typing import Any, Dict, List, Optional

from app.ai.llm_provider import get_llm_provider


def _pick_type_distribution(interview_type: str, num_questions: int) -> List[str]:
    if interview_type != "mixed":
        return [interview_type] * num_questions
    cycle = ["technical", "behavioral", "technical", "situational", "hr"]
    return [cycle[i % len(cycle)] for i in range(num_questions)]


def _build_local_question(
    q_type: str,
    idx: int,
    role_title: str,
    skills: List[str],
    missing_skills: List[str],
    projects: List[Dict[str, Any]],
    experience: List[Dict[str, Any]],
    difficulty: str,
    language: str,
) -> Dict[str, Any]:
    """Dynamically synthesize a personalized question anchored to CV context and role."""
    skill = skills[idx % len(skills)] if skills else role_title
    gap_skill = missing_skills[idx % len(missing_skills)] if missing_skills else skill
    project_name = projects[idx % len(projects)].get("name", "your recent project") if projects else None
    exp_item = experience[idx % len(experience)].get("role_and_org", "your previous role") if experience else None

    if language == "ar":
        if q_type == "technical":
            if project_name and idx % 2 == 0:
                text = (
                    f"في مشروعك '{project_name}'، كيف طبّقت {skill}؟ "
                    f"وما أبرز التحديات التقنية والحلول البديلة (trade-offs) التي واجهتها بمستوى {difficulty}؟"
                )
            elif missing_skills and idx % 3 == 2:
                text = (
                    f"يتطلب دور {role_title} معرفة بـ {gap_skill}. كيف تربط خبرتك الحالية في {skill} "
                    f"بمفاهيم {gap_skill} عند تصميم نظام عملي؟"
                )
            else:
                text = (
                    f"بالنسبة لدور {role_title}، اشرح كيف تستخدم {skill} في بيئة إنتاجية، "
                    f"وكيف تقيس الأداء وتتعامل مع الأخطاء والحالات الحدية."
                )
            concepts = f"{skill}, architecture, performance, error handling, trade-offs"
            topic = skill
        elif q_type == "behavioral":
            anchor = exp_item or project_name or f"مجال {role_title}"
            text = (
                f"حدّثني عن موقف صعب واجهته أثناء العمل في {anchor} وتطلّب استخدام {skill}. "
                "استخدم أسلوب STAR (الموقف، المهمة، الإجراء، النتيجة)."
            )
            concepts = "situation, task, action, result, ownership, collaboration"
            topic = "Behavioral / STAR"
        elif q_type == "situational":
            text = (
                f"تخيّل أنك تعمل كـ {role_title} ولاحظت تراجعاً مفاجئاً في أداء نظام يعتمد على {skill} "
                "قبل موعد التسليم بساعات. ما خطواتك العملية لتشخيص المشكلة وحلها؟"
            )
            concepts = "triage, root cause analysis, communication, mitigation, verification"
            topic = f"Scenario: {skill}"
        else:  # hr
            text = (
                f"ما الذي يحفزك للتقدم لدور {role_title}؟ وكيف تساهم مهاراتك في {', '.join(skills[:3]) or role_title} "
                "في إضافة قيمة حقيقية للفريق خلال أول 90 يوماً؟"
            )
            concepts = "motivation, role alignment, 90-day plan, teamwork, growth"
            topic = "Career Alignment"
    else:
        if q_type == "technical":
            if project_name and idx % 2 == 0:
                if difficulty == "hard":
                    text = (
                        f"In your project '{project_name}', how did you architect and optimize {skill}? "
                        f"Walk through scalability bottlenecks, trade-offs, and failure modes."
                    )
                elif difficulty == "easy":
                    text = (
                        f"In your project '{project_name}', what role did {skill} play, "
                        f"and why did you choose it for that task?"
                    )
                else:
                    text = (
                        f"Referring to '{project_name}', explain how you applied {skill}, "
                        f"how you validated correctness, and what you would improve next."
                    )
            elif missing_skills and idx % 3 == 2:
                text = (
                    f"The {role_title} role values {gap_skill}. Drawing from your experience with {skill}, "
                    f"how would you approach designing and testing a component involving {gap_skill}?"
                )
            else:
                if difficulty == "hard":
                    text = (
                        f"As a {role_title}, design a production-grade solution using {skill}. "
                        f"Discuss latency, data integrity, testing strategy, and monitoring trade-offs."
                    )
                else:
                    text = (
                        f"For a {role_title} position, explain core principles of {skill} and describe "
                        f"a concrete way you would debug or benchmark an issue in it."
                    )
            concepts = f"{skill}, design, validation, performance, trade-offs"
            topic = skill
        elif q_type == "behavioral":
            anchor = exp_item or project_name or f"your {role_title} preparation"
            text = (
                f"Tell me about a challenging technical or team situation during {anchor} involving {skill}. "
                "How did you handle it using the STAR method (Situation, Task, Action, Result)?"
            )
            concepts = "situation, task, action, measurable result, reflection"
            topic = "Behavioral (STAR)"
        elif q_type == "situational":
            text = (
                f"Imagine you join as a {role_title} and discover a critical regression in a {skill} module "
                "right before a release deadline. Walk me through your triage, stakeholder communication, and fix."
            )
            concepts = "diagnosis, prioritization, communication, rollback or patch, postmortem"
            topic = f"Scenario ({skill})"
        else:  # hr
            top_skills = ", ".join(skills[:3]) if skills else role_title
            text = (
                f"Why are you targeting the {role_title} role, and how do your strengths in {top_skills} "
                "position you to contribute within your first 90 days?"
            )
            concepts = "motivation, alignment, strengths, 90-day impact, learning goals"
            topic = "Motivation & Fit"

    return {
        "order_index": idx + 1,
        "question_text": text,
        "question_type": q_type,
        "difficulty": difficulty,
        "topic": topic,
        "expected_concepts": concepts,
    }


def generate_interview_questions(
    job_role_title: str,
    required_skills: List[str],
    competencies: List[str],
    cv_data: Optional[Dict[str, Any]],
    language: str = "en",
    difficulty: str = "medium",
    interview_type: str = "mixed",
    num_questions: int = 5,
) -> tuple[List[Dict[str, Any]], str]:
    """
    Generate personalized interview questions based on CV and target job role.
    Returns (questions_list, mode_used).
    """
    cv_skills = []
    projects = []
    experience = []
    missing_skills = list(required_skills)

    if cv_data:
        cv_skills = [s["skill_name"] if isinstance(s, dict) else str(s) for s in cv_data.get("skills", [])]
        projects = cv_data.get("projects", [])
        experience = cv_data.get("experience", [])
        cand_lower = {s.lower() for s in cv_skills}
        missing_skills = [r for r in required_skills if r.lower() not in cand_lower]

    combined_skills = cv_skills + [s for s in required_skills if s not in cv_skills]
    type_plan = _pick_type_distribution(interview_type, num_questions)

    provider = get_llm_provider()
    llm_response = provider.complete_json(
        system_prompt=(
            "You are an expert technical and behavioral interviewer. Generate personalized, non-generic "
            "interview questions grounded ONLY in the candidate's real CV profile and the target job role. "
            "Return JSON: {\"questions\": [{\"question_text\": str, \"question_type\": str, "
            "\"topic\": str, \"expected_concepts\": str}]}. "
            f"Respond strictly in {'Arabic' if language == 'ar' else 'English'}."
        ),
        user_prompt=(
            f"Role: {job_role_title}\n"
            f"Difficulty: {difficulty}\n"
            f"Number of questions: {num_questions}\n"
            f"Question types sequence: {type_plan}\n"
            f"Required Role Skills: {required_skills}\n"
            f"Competencies: {competencies}\n"
            f"Candidate CV Skills: {cv_skills}\n"
            f"Candidate Projects: {projects[:4]}\n"
            f"Candidate Experience: {experience[:4]}\n"
        ),
    )

    if llm_response and isinstance(llm_response.get("questions"), list) and llm_response["questions"]:
        generated: List[Dict[str, Any]] = []
        for idx, item in enumerate(llm_response["questions"][:num_questions]):
            q_text = str(item.get("question_text", "")).strip()
            if not q_text:
                continue
            generated.append({
                "order_index": idx + 1,
                "question_text": q_text,
                "question_type": str(item.get("question_type", type_plan[idx % len(type_plan)])),
                "difficulty": difficulty,
                "topic": str(item.get("topic", job_role_title))[:120],
                "expected_concepts": str(item.get("expected_concepts", ""))[:400],
            })
        if generated:
            return generated, provider.mode_name

    # Local dynamic personalized generation
    questions = [
        _build_local_question(
            q_type=type_plan[idx],
            idx=idx,
            role_title=job_role_title,
            skills=combined_skills,
            missing_skills=missing_skills,
            projects=projects,
            experience=experience,
            difficulty=difficulty,
            language=language,
        )
        for idx in range(num_questions)
    ]
    return questions, "demo"


def generate_follow_up_question(
    original_question: str,
    candidate_answer: str,
    topic: Optional[str],
    language: str = "en",
    difficulty: str = "medium",
) -> tuple[Dict[str, Any], str]:
    """Generate a targeted follow-up question probing deeper into the candidate's answer."""
    provider = get_llm_provider()
    llm_resp = provider.complete_json(
        system_prompt=(
            "Generate one concise, insightful follow-up interview question based on the candidate's answer. "
            "Return JSON: {\"question_text\": str, \"expected_concepts\": str}. "
            f"Language: {'Arabic' if language == 'ar' else 'English'}."
        ),
        user_prompt=f"Original Question: {original_question}\nCandidate Answer: {candidate_answer}",
    )
    if llm_resp and llm_resp.get("question_text"):
        return {
            "question_text": str(llm_resp["question_text"]),
            "question_type": "follow_up",
            "difficulty": difficulty,
            "topic": topic or "Follow-up",
            "expected_concepts": str(llm_resp.get("expected_concepts", "depth, edge cases, metrics")),
        }, provider.mode_name

    words = [w for w in candidate_answer.split() if len(w) > 4]
    anchor_term = random.choice(words[:8]) if words else (topic or "your approach")
    if language == "ar":
        q_text = (
            f"متابعة لإجابتك حول '{anchor_term}': ما البدائل التقنية التي فكرت بها، "
            "وكيف تتحقق بالأرقام أو الاختبارات من نجاح هذا الحل؟"
        )
    else:
        q_text = (
            f"Following up on your point regarding '{anchor_term}': what alternative trade-offs "
            "did you consider, and how would you measure or test whether this approach works at scale?"
        )

    return {
        "question_text": q_text,
        "question_type": "follow_up",
        "difficulty": difficulty,
        "topic": topic or "Follow-up",
        "expected_concepts": "trade-offs, validation, metrics, edge cases",
    }, "demo"
