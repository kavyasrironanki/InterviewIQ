"""Local construction of final interview reports."""

from __future__ import annotations

import re


_STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "how",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "use",
        "when",
        "where",
        "with",
        "you",
        "your",
    }
)

SCORE_METHOD = (
    "Local key-point coverage: each question note counts as covered when at least "
    "half of its meaningful words appear in the answer. This is keyword matching, "
    "not a semantic correctness grade or an AI-generated score. The overall score "
    "is the mean of per-question scores (unanswered questions count as zero); it is "
    "unavailable if any answered question has no usable reference points."
)


def _meaningful_words(text: str) -> set[str]:
    return {
        word
        for word in re.findall(r"[a-z0-9]+", text.casefold())
        if len(word) > 1 and word not in _STOP_WORDS
    }


def _score_answer(
    answer: str, notes: list[str]
) -> tuple[int | None, list[str], list[str]]:
    usable_notes = [note.strip() for note in notes if note and note.strip()]
    if not answer.strip():
        return 0, [], usable_notes

    answer_words = _meaningful_words(answer)
    point_words = [(note, _meaningful_words(note)) for note in usable_notes]
    point_words = [(note, words) for note, words in point_words if words]
    if not point_words:
        return None, [], []

    covered = [
        note
        for note, words in point_words
        if len(answer_words & words) / len(words) >= 0.5
    ]
    covered_set = set(covered)
    missing = [note for note, _ in point_words if note not in covered_set]
    return round(100 * len(covered) / len(point_words)), covered, missing


def _unique(items: list[str], limit: int = 5) -> list[str]:
    seen: set[str] = set()
    result = []
    for item in items:
        normalized = item.casefold()
        if normalized not in seen:
            seen.add(normalized)
            result.append(item)
            if len(result) == limit:
                break
    return result


def build_local_final_interview_report(
    questions: list[dict],
    answers: dict,
    follow_up_questions: dict | None = None,
    follow_up_answers: dict | None = None,
) -> dict:
    """Build a complete report without depending on a Gemini request."""
    follow_up_questions = follow_up_questions or {}
    follow_up_answers = follow_up_answers or {}
    question_feedback = []
    all_covered: list[str] = []
    all_missing: list[str] = []

    for number, question in enumerate(questions, start=1):
        question_id = question["id"]
        answer_value = answers.get(question_id)
        answer = answer_value.strip() if isinstance(answer_value, str) else ""
        question_notes = question.get("notes")
        notes = [
            note.strip()
            for note in question_notes
            if isinstance(note, str) and note.strip()
        ] if isinstance(question_notes, (list, tuple)) else []
        follow_up_value = follow_up_answers.get(question_id)
        follow_up_answer = (
            follow_up_value.strip() if isinstance(follow_up_value, str) else ""
        )
        follow_up_question = follow_up_questions.get(question_id)
        if not isinstance(follow_up_question, str) or not follow_up_question.strip():
            follow_up_question = (
                "No follow-up challenge was generated during the interview."
            )
        score, covered, missing = _score_answer(answer, notes)
        all_covered.extend(covered)
        all_missing.extend(missing)

        if answer:
            if score is None:
                feedback = (
                    "An answer was submitted, but this question has no usable "
                    "practice-note rubric for a local coverage score."
                )
                strengths = ["An answer was submitted."]
                mistakes = ["No local reference-point comparison was available."]
            else:
                feedback = (
                    f"Local keyword matching found {len(covered)} of "
                    f"{len(covered) + len(missing)} practice-note points."
                )
                strengths = [
                    f"Keyword evidence found for: {point}" for point in covered
                ] or ["A non-empty answer was submitted."]
                mistakes = [
                    f"Keyword evidence not found for: {point}" for point in missing
                ] or ["No practice-note points were missed by the local keyword check."]
            suggestions = (
                [f"Address this reference point: {point}" for point in missing]
                or ["Compare the response with the practice notes and add supporting detail."]
            )
            improved_answer = (
                "Reference answer outline from the question's practice notes:\n"
                + "\n".join(f"- {note}" for note in notes)
                if notes
                else "No reference outline is available because this question has no practice notes."
            )
            improved_explanation = (
                "This outline is assembled from the question's existing practice notes. "
                "It is not a complete or AI-generated model answer."
            )
            missing_or_incorrect = (
                "; ".join(missing)
                if missing
                else "No missing point was identified by the local keyword check."
            )
            stronger_explanation = (
                "The outline makes the listed reference points explicit; it does not "
                "establish semantic correctness."
            )
            role_evaluation = [
                "Local evaluation checks only keyword coverage of practice notes; "
                "it does not assess role-specific correctness."
            ]
        else:
            feedback = "Not answered. No credit was awarded."
            strengths = ["No answer was submitted."]
            mistakes = ["No answer was submitted for this question."]
            suggestions = [
                "Submit an answer to receive feedback against the practice notes."
            ]
            role_evaluation = [
                "No submission to assess against the selected role's criteria."
            ]
            improved_answer = "Not generated because the main question was unanswered."
            improved_explanation = (
                "No answer was submitted, so no personalized solution is available."
            )
            missing_or_incorrect = "No answer was submitted for this question."
            stronger_explanation = (
                "Submit an answer to receive a reference answer outline."
            )

        question_feedback.append(
            {
                "question_number": number,
                "question_id": question_id,
                "question_type": question.get("question_type", "conceptual"),
                "answered": bool(answer),
                "score": score,
                "correctness_score": None,
                "relevance_score": None,
                "completeness_score": None,
                "communication_score": None,
                "feedback": feedback,
                "strengths": strengths,
                "mistakes_and_missing_concepts": mistakes,
                "suggestions": suggestions,
                "role_specific_evaluation": role_evaluation,
                "follow_up_question": follow_up_question,
                "follow_up_score": None,
                "follow_up_feedback": (
                    "Follow-up response submitted; local mode does not grade its content."
                    if follow_up_answer
                    else "No follow-up answer was submitted."
                ),
                "follow_up_answered": bool(follow_up_answer),
                "improved_model_answer": improved_answer,
                "improved_answer_explanation": improved_explanation,
                "improved_answer_is_code": False,
                "what_was_missing_or_incorrect": missing_or_incorrect,
                "why_improved_answer_is_stronger": stronger_explanation,
            }
        )

    scorable = [item["score"] for item in question_feedback]
    overall_score = (
        round(sum(scorable) / len(scorable))
        if all(score is not None for score in scorable)
        else None
    )
    answered_count = sum(item["answered"] for item in question_feedback)
    if answered_count == 0:
        strengths = ["No answers were submitted."]
        mistakes = ["All interview questions were unanswered."]
        areas_for_improvement = [
            "Attempt each question and support answers with relevant details."
        ]
        preparation_recommendations = [
            "Complete a practice interview and submit an answer for each question."
        ]
    else:
        strengths = _unique(
            [f"Reference point matched: {point}" for point in all_covered]
        ) or [f"Answers were submitted for {answered_count} of {len(questions)} questions."]
        mistakes = _unique(
            [f"Reference point not matched: {point}" for point in all_missing]
        ) or ["No reference points were missed by the local keyword check."]
        areas_for_improvement = _unique(
            [f"Review and address: {point}" for point in all_missing]
        ) or ["Continue supporting answers with clear examples and reasoning."]
        preparation_recommendations = _unique(
            [f"Practice explaining: {point}" for point in all_missing]
        ) or ["Review the practice notes and explain the reasoning behind each point."]

    return {
        "overall_score": overall_score,
        "question_feedback": question_feedback,
        "strengths": strengths,
        "mistakes_and_missing_concepts": mistakes,
        "areas_for_improvement": areas_for_improvement,
        "preparation_recommendations": preparation_recommendations,
        "score_method": SCORE_METHOD,
        "feedback_source": "local",
        "answered_count": answered_count,
        "question_count": len(questions),
    }
