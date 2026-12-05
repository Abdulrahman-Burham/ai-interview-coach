"""Question Generation AI Module."""

from app.ai.question_generation.generator import (
    generate_follow_up_question,
    generate_interview_questions,
)

__all__ = ["generate_interview_questions", "generate_follow_up_question"]
