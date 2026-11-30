"""Session state for the welcome, interview, and summary screens."""

import hashlib
import json

import streamlit as st

from interviewiq.config import INTERVIEW_LENGTHS, QUESTIONS_PER_ROUND, get_category


def init_state() -> None:
    defaults = {
        "page": "welcome",
        "category": None,
        "domain_id": None,
        "specialization_id": None,
        "role_name": "",
        "role_style": "auto",
        "difficulty": "beginner",
        "question_count": QUESTIONS_PER_ROUND,
        "round": None,
        "questions": [],
        "index": 0,
        "answers": {},
        "follow_up_questions": {},
        "follow_up_answers": {},
        "follow_up_sources": {},
        "follow_up_errors": {},
        "notes_visible": {},
        "generation_error": None,
        "final_report": None,
        "final_report_error": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _sync_drafts() -> None:
    """Copy text-area drafts into the saved answers before leaving a page."""
    answers = st.session_state.get("answers")
    follow_up_answers = st.session_state.get("follow_up_answers")
    if not isinstance(answers, dict):
        return
    for key, value in list(st.session_state.items()):
        if (
            isinstance(key, str)
            and key.startswith("draft_followup_")
            and isinstance(value, str)
            and isinstance(follow_up_answers, dict)
        ):
            follow_up_answers[key.removeprefix("draft_followup_")] = value.strip()
        elif isinstance(key, str) and key.startswith("draft_") and isinstance(value, str):
            answers[key.removeprefix("draft_")] = value.strip()


def _clear_drafts() -> None:
    for key in list(st.session_state.keys()):
        if isinstance(key, str) and key.startswith("draft_"):
            del st.session_state[key]


def go(page: str) -> None:
    _sync_drafts()
    st.session_state.page = page


def start_interview(
    category: str,
    difficulty: str,
    domain_id: str | None = None,
    role_name: str | None = None,
    role_style: str = "auto",
    question_count: int = QUESTIONS_PER_ROUND,
) -> None:
    if question_count not in INTERVIEW_LENGTHS:
        raise ValueError(f"Interview length must be one of {INTERVIEW_LENGTHS}.")
    _clear_drafts()
    specialization = get_category(category)
    selected_domain = domain_id or specialization.domain_id
    selected_role = (role_name or specialization.name).strip()
    st.session_state.category = category
    st.session_state.domain_id = selected_domain
    st.session_state.specialization_id = category
    st.session_state.role_name = selected_role
    st.session_state.role_style = role_style
    st.session_state.difficulty = difficulty
    st.session_state.question_count = question_count
    st.session_state.round = {
        "category": category,
        "domain_id": selected_domain,
        "specialization_id": category,
        "role_name": selected_role,
        "role_style": role_style,
        "difficulty": difficulty,
        "question_count": question_count,
    }
    st.session_state.questions = []
    st.session_state.index = 0
    st.session_state.answers = {}
    st.session_state.follow_up_questions = {}
    st.session_state.follow_up_answers = {}
    st.session_state.follow_up_sources = {}
    st.session_state.follow_up_errors = {}
    st.session_state.notes_visible = {}
    st.session_state.generation_error = None
    st.session_state.final_report = None
    st.session_state.final_report_error = None
    st.session_state.page = "interview"


def interview_signature(
    category: str,
    questions: list[dict],
    answers: dict,
    follow_up_questions: dict | None = None,
    follow_up_answers: dict | None = None,
    role_name: str = "",
    role_style: str = "auto",
) -> str:
    """Create a stable fingerprint for one exact interview submission."""
    follow_up_questions = follow_up_questions or {}
    follow_up_answers = follow_up_answers or {}
    role_name = role_name or get_category(category).name
    snapshot = {
        "category": category,
        "role_name": role_name,
        "role_style": role_style,
        "question_count": len(questions),
        "questions": [
            {
                "id": question["id"],
                "prompt": question.get("prompt", ""),
                "question_type": question.get("question_type", "conceptual"),
                "sample_input": question.get("sample_input", ""),
                "expected_output": question.get("expected_output", ""),
                "constraints": question.get("constraints", []),
                "notes": question.get("notes", []),
                "answer": (answers.get(question["id"]) or "").strip(),
                "follow_up_question": follow_up_questions.get(question["id"], ""),
                "follow_up_answer": (
                    follow_up_answers.get(question["id"]) or ""
                ).strip(),
            }
            for question in questions
        ],
    }
    encoded = json.dumps(snapshot, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def active_round() -> dict | None:
    return st.session_state.get("round")
