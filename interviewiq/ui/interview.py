"""One-question-at-a-time practice round powered by Gemini."""

import streamlit as st

from interviewiq.coach import local_notes
from interviewiq.config import QUESTIONS_PER_ROUND, get_category, get_difficulty
from interviewiq.gemini import (
    GeminiError,
    generate_final_interview_report,
    generate_follow_up_question,
    generate_interview_question,
)
from interviewiq.questions import get_fallback_question, get_question_type
from interviewiq.state import go, interview_signature


def _clear_follow_up(question_id: str) -> None:
    for key in (
        "follow_up_questions",
        "follow_up_answers",
        "follow_up_sources",
        "follow_up_errors",
    ):
        st.session_state[key].pop(question_id, None)
    draft_key = f"draft_followup_{question_id}"
    if draft_key in st.session_state:
        del st.session_state[draft_key]


def _save_and_generate_follow_up(
    question: dict, answer: str, round_info: dict
) -> None:
    question_id = question["id"]
    old_answer = (st.session_state.answers.get(question_id) or "").strip()
    if old_answer != answer:
        _clear_follow_up(question_id)
    st.session_state.answers[question_id] = answer

    follow_up_draft_key = f"draft_followup_{question_id}"
    if follow_up_draft_key in st.session_state:
        st.session_state.follow_up_answers[question_id] = st.session_state[
            follow_up_draft_key
        ].strip()
    if not answer:
        return
    if (
        st.session_state.follow_up_questions.get(question_id)
        and st.session_state.follow_up_sources.get(question_id) == answer
    ):
        return

    try:
        with st.spinner("Gemini is preparing a follow-up challenge..."):
            follow_up = generate_follow_up_question(
                question=question,
                answer=answer,
                category_id=round_info["category"],
                difficulty_id=round_info["difficulty"],
                role_name=round_info.get("role_name", ""),
                role_style=round_info.get("role_style", "auto"),
            )
    except GeminiError as exc:
        st.session_state.follow_up_errors[question_id] = str(exc)
    else:
        st.session_state.follow_up_questions[question_id] = follow_up
        st.session_state.follow_up_sources[question_id] = answer
        st.session_state.follow_up_answers.setdefault(question_id, "")
        st.session_state.follow_up_errors.pop(question_id, None)


def _ensure_current_question(
    round_info: dict, index: int, total: int, questions: list[dict]
) -> bool:
    """Generate the current question on demand if not created yet.

    Returns True when `questions[index]` is ready to render.
    """
    if index < len(questions):
        return True

    if not st.session_state.get("generation_error"):
        with st.spinner(f"Generating question {index + 1} of {total} with Gemini..."):
            try:
                question = generate_interview_question(
                    category_id=round_info["category"],
                    difficulty_id=round_info["difficulty"],
                    question_number=index + 1,
                    previous_prompts=[q["prompt"] for q in questions],
                    role_name=round_info.get("role_name", ""),
                    role_style=round_info.get("role_style", "auto"),
                )
            except GeminiError as exc:
                st.session_state.generation_error = str(exc)
            else:
                st.session_state.questions.append(question)
                st.session_state.generation_error = None
                return True

    st.error(st.session_state.generation_error)
    retry_col, fallback_col, back_col = st.columns(3)
    with retry_col:
        if st.button("Retry with Gemini", type="primary", use_container_width=True):
            st.session_state.generation_error = None
            st.rerun()
    with fallback_col:
        if st.button("Use built-in question", use_container_width=True):
            fallback = get_fallback_question(
                category=round_info["category"],
                difficulty=round_info["difficulty"],
                number=index + 1,
                used_prompts=[q["prompt"] for q in questions],
                role_name=round_info.get("role_name", ""),
                role_style=round_info.get("role_style", "auto"),
            )
            st.session_state.questions.append(fallback)
            st.session_state.generation_error = None
            st.rerun()
    with back_col:
        if index > 0:
            if st.button("Previous", use_container_width=True):
                st.session_state.generation_error = None
                st.session_state.index -= 1
                st.rerun()
        else:
            if st.button("Back to welcome", use_container_width=True):
                st.session_state.generation_error = None
                go("welcome")
                st.rerun()
    return False


def render_interview() -> None:
    round_info = st.session_state.round
    if not round_info:
        st.warning("No interview is in progress.")
        if st.button("Back to welcome"):
            go("welcome")
            st.rerun()
        return

    questions = st.session_state.questions
    total = round_info.get("question_count", QUESTIONS_PER_ROUND)
    index = min(max(st.session_state.index, 0), total - 1)
    st.session_state.index = index
    category = get_category(round_info["category"])
    difficulty = get_difficulty(round_info["difficulty"])

    st.progress((index + 1) / total)
    role_name = round_info.get("role_name", category.name)
    role_style = round_info.get("role_style", "auto")
    question_type = (
        get_question_type(
            round_info["category"], index + 1, role_name, role_style
        )
        .replace("-", " ")
        .title()
    )
    st.markdown(
        f"""
        <div class="iq-session-bar">
          <div>
            <strong>Question {index + 1:02d} <span>of {total:02d}</span></strong>
            <span>{category.icon} {role_name} · {difficulty.label}</span>
          </div>
          <span class="iq-pill">{question_type}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not _ensure_current_question(round_info, index, total, questions):
        return

    question = questions[index]
    question_id = question["id"]

    with st.container(border=True, key="iq-question-card"):
        st.markdown('<p class="iq-report-label">INTERVIEW QUESTION</p>', unsafe_allow_html=True)
        st.markdown(question["prompt"])
        if question.get("sample_input"):
            st.markdown("**Sample input**")
            st.code(question["sample_input"], language="text")
            st.markdown("**Expected output**")
            st.code(question["expected_output"], language="text")
            if question.get("constraints"):
                st.markdown("**Constraints**")
                for constraint in question["constraints"]:
                    st.markdown(f"- {constraint}")

    draft_key = f"draft_{question_id}"
    if draft_key not in st.session_state:
        st.session_state[draft_key] = st.session_state.answers.get(question_id, "")

    st.markdown('<p class="iq-report-label">YOUR RESPONSE</p>', unsafe_allow_html=True)
    st.text_area(
        "Your code or solution" if question.get("question_type") == "coding" else "Your answer",
        key=draft_key,
        height=200,
        placeholder=(
            "Write your code or explain your solution."
            if question.get("question_type") == "coding"
            else "Write your answer in a few sentences or bullet points."
        ),
    )
    answer_text = st.session_state.get(draft_key, "").strip()
    if (
        question_id in st.session_state.follow_up_questions
        and st.session_state.follow_up_sources.get(question_id) != answer_text
    ):
        _clear_follow_up(question_id)

    previous, save, notes = st.columns(3)
    with previous:
        go_previous = st.button(
            "Previous",
            disabled=index == 0,
            use_container_width=True,
        )
    with save:
        save_clicked = st.button(
            "Save Answer",
            type="primary",
            use_container_width=True,
        )
    with notes:
        show_notes = st.button("Show Practice Notes", use_container_width=True)

    if save_clicked:
        _save_and_generate_follow_up(question, answer_text, round_info)
        if answer_text:
            if question_id in st.session_state.follow_up_questions:
                st.success("Answer saved. Your follow-up challenge is ready below.")
            else:
                st.success("Answer saved.")
        else:
            st.info("This answer is blank and will be marked unanswered.")
    if show_notes:
        st.session_state.notes_visible[question_id] = True
    if go_previous:
        _save_and_generate_follow_up(question, answer_text, round_info)
        st.session_state.generation_error = None
        st.session_state.index -= 1
        st.rerun()

    if index < total - 1:
        if st.button("Next Question", use_container_width=True):
            _save_and_generate_follow_up(question, answer_text, round_info)
            st.session_state.generation_error = None
            st.session_state.index += 1
            st.rerun()
    else:
        submission_answers = dict(st.session_state.answers)
        submission_answers[question_id] = answer_text
        submission_follow_up_answers = dict(st.session_state.follow_up_answers)
        follow_up_draft_key = f"draft_followup_{question_id}"
        if follow_up_draft_key in st.session_state:
            submission_follow_up_answers[question_id] = st.session_state[
                follow_up_draft_key
            ].strip()
        signature = interview_signature(
            round_info["category"],
            questions,
            submission_answers,
            st.session_state.follow_up_questions,
            submission_follow_up_answers,
            role_name,
            role_style,
        )
        unanswered = sum(
            not (submission_answers.get(item["id"]) or "").strip()
            for item in questions
        )
        if unanswered:
            st.info(
                f"{unanswered} question(s) are unanswered and will receive zero credit."
            )

        cached_report = st.session_state.final_report
        has_current_report = bool(
            cached_report and cached_report.get("signature") == signature
        )
        if st.button(
            "Submit Interview & Get Final Feedback",
            type="primary",
            disabled=has_current_report,
            use_container_width=True,
        ):
            _save_and_generate_follow_up(question, answer_text, round_info)
            follow_up_draft_key = f"draft_followup_{question_id}"
            if follow_up_draft_key in st.session_state:
                st.session_state.follow_up_answers[question_id] = st.session_state[
                    follow_up_draft_key
                ].strip()
            submission_answers = dict(st.session_state.answers)
            submission_follow_up_answers = dict(st.session_state.follow_up_answers)
            signature = interview_signature(
                round_info["category"],
                questions,
                submission_answers,
                st.session_state.follow_up_questions,
                submission_follow_up_answers,
                role_name,
                role_style,
            )
            cached_report = st.session_state.final_report
            if cached_report and cached_report.get("signature") == signature:
                go("summary")
                st.rerun()
            with st.spinner("Gemini is reviewing your complete interview..."):
                try:
                    report = generate_final_interview_report(
                        questions=questions,
                        answers=submission_answers,
                        category_id=round_info["category"],
                        follow_up_questions=dict(
                            st.session_state.follow_up_questions
                        ),
                        follow_up_answers=submission_follow_up_answers,
                        difficulty_id=round_info["difficulty"],
                        role_name=role_name,
                        role_style=role_style,
                    )
                except GeminiError as exc:
                    st.session_state.final_report_error = {
                        "signature": signature,
                        "message": str(exc),
                    }
                else:
                    st.session_state.final_report = {
                        "signature": signature,
                        "report": report,
                    }
                    st.session_state.final_report_error = None
                    go("summary")
                    st.rerun()

        if has_current_report and st.button(
            "View Final Feedback", use_container_width=True
        ):
            go("summary")
            st.rerun()
        report_error = st.session_state.final_report_error
        if report_error and report_error.get("signature") == signature:
            st.error(report_error["message"])

    if st.session_state.notes_visible.get(question_id):
        st.markdown("#### Practice notes")
        st.caption("A strong answer usually covers these points.")
        for note in local_notes(question):
            st.markdown(f"- {note}")

    if answer_text and not st.session_state.follow_up_questions.get(question_id):
        error = st.session_state.follow_up_errors.get(question_id)
        if error:
            st.warning(error)
        button_label = (
            "Retry Follow-up Generation"
            if error
            else "Generate Follow-up Challenge"
        )
        if st.button(button_label, use_container_width=True):
            _save_and_generate_follow_up(question, answer_text, round_info)
            st.rerun()

    follow_up = st.session_state.follow_up_questions.get(question_id)
    if follow_up:
        follow_up_answer_key = f"draft_followup_{question_id}"
        if follow_up_answer_key not in st.session_state:
            st.session_state[follow_up_answer_key] = st.session_state[
                "follow_up_answers"
            ].get(question_id, "")
        with st.container(border=True, key="iq-followup-card"):
            st.markdown(
                '<div class="iq-followup-heading">✦ AI Follow-up Challenge</div>',
                unsafe_allow_html=True,
            )
            st.caption(
                "A deeper question generated from your answer. Your response will be included in the final report."
            )
            st.write(follow_up)
            st.text_area(
                "Your follow-up answer",
                key=follow_up_answer_key,
                height=140,
                placeholder="Explain your reasoning or give a practical example.",
            )
