"""Structural validation for generated quizzes.

``validate_quiz`` returns human-readable problems so both the generator (which
feeds them back to the model as a repair instruction) and the review gate can
use the same rules.  An empty list means the quiz is usable.
"""

from __future__ import annotations

from typing import Any

from ..i18n import t
from ..models import GeneratedQuiz, Quiz

CHOICES_PER_QUESTION = 4


def validate_quiz(
    quiz: GeneratedQuiz | Quiz,
    expected_questions: int | None = None,
) -> list[str]:
    """Return every structural problem with ``quiz`` (empty means valid)."""
    problems: list[str] = []

    questions = getattr(quiz, "questions", None)
    if not isinstance(questions, list):
        return [t("quiz has no questions")]

    if not questions:
        problems.append(t("quiz has no questions"))
    elif expected_questions is not None and len(questions) != expected_questions:
        problems.append(
            t("expected {expected} questions, got {got}", expected=expected_questions, got=len(questions))
        )

    for index, question in enumerate(questions, start=1):
        problems.extend(_question_problems(index, question))

    return problems


def _question_problems(index: int, question: Any) -> list[str]:
    problems: list[str] = []

    prompt = getattr(question, "prompt", None)
    if not isinstance(prompt, str) or not prompt.strip():
        problems.append(t("question {n}: prompt is empty", n=index))

    choices = getattr(question, "choices", None)
    if not isinstance(choices, (list, tuple)):
        problems.append(t("question {n}: choices must be a list of 4 strings", n=index))
        choices = []

    if len(choices) != CHOICES_PER_QUESTION:
        problems.append(
            t("question {n}: must have exactly {expected} choices, got {got}", n=index, expected=CHOICES_PER_QUESTION, got=len(choices))
        )

    cleaned: list[str] = []
    for position, choice in enumerate(choices, start=1):
        if not isinstance(choice, str) or not choice.strip():
            problems.append(t("question {n}: choice {position} is empty", n=index, position=position))
            continue
        cleaned.append(choice.strip())

    if len(cleaned) == len(choices) and len(set(cleaned)) != len(cleaned):
        problems.append(t("question {n}: choices must be distinct", n=index))

    answer_index = getattr(question, "answer_index", None)
    if isinstance(answer_index, bool) or not isinstance(answer_index, int):
        problems.append(t("question {n}: answer_index must be an integer 0-3", n=index))
    elif not 0 <= answer_index < CHOICES_PER_QUESTION:
        problems.append(
            t("question {n}: answer_index {value} is outside 0-3", n=index, value=answer_index)
        )

    return problems


__all__ = ["CHOICES_PER_QUESTION", "validate_quiz"]
