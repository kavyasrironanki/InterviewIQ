"""End-of-round recap."""

import streamlit as st

from interviewiq.coach import local_notes
from interviewiq.config import get_category, get_difficulty, get_domain
from interviewiq.state import go, interview_signature, start_interview
from interviewiq.ui.evaluation import render_final_report


def render_summary() -> None:
    questions = st.session_state.questions
    round_info = st.session_state.round
    if not questions or not round_info:
        st.info("Finish an interview to see a summary.")
        if st.button("Back to welcome"):
            go("welcome")
            st.rerun()
        return

    category = get_category(round_info["category"])
    difficulty = get_difficulty(round_info["difficulty"])
    domain = get_domain(round_info.get("domain_id", category.domain_id))
    role_name = round_info.get("role_name", category.name)
    role_style = round_info.get("role_style", "auto")
    answers = st.session_state.answers
    answered = sum(1 for question in questions if answers.get(question["id"]))
    follow_up_questions = st.session_state.follow_up_questions
    follow_up_answers = st.session_state.follow_up_answers
    signature = interview_signature(
        round_info["category"],
        questions,
        answers,
        follow_up_questions,
        follow_up_answers,
        role_name,
        role_style,
    )
    final_report = st.session_state.final_report
    has_current_report = bool(
        final_report and final_report.get("signature") == signature
    )

    st.markdown('<p class="iq-section-title">Round complete</p>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="iq-section-copy">{domain.icon} {domain.name} · {role_name} · {difficulty.label}</p>',
        unsafe_allow_html=True,
    )

    left, middle, right = st.columns(3)
    left.metric("Questions", len(questions))
    middle.metric("Answered", answered)
    right.metric("Still blank", len(questions) - answered)

    if has_current_report:
        render_final_report(
            final_report["report"], questions, answers, follow_up_answers
        )
    else:
        if final_report:
            st.warning(
                "Your answers changed after this report. Submit the interview again "
                "to generate updated feedback."
            )
        else:
            st.info(
                "Review your saved answers here. Submit the interview from its final "
                "question to get comprehensive feedback."
            )

        for number, question in enumerate(questions, start=1):
            answer = answers.get(question["id"], "")
            label = f"Question {number}" if answer else f"Question {number} · unanswered"
            with st.expander(label, expanded=number == 1):
                st.caption(
                    question.get("question_type", "conceptual")
                    .replace("-", " ")
                    .title()
                )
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
                st.markdown("**Your answer**")
                st.write(answer or "_Not answered._")
                st.markdown("**Practice notes**")
                for note in local_notes(question):
                    st.markdown(f"- {note}")

    again, fresh = st.columns(2)
    with again:
        if st.button("Practice this round again", type="primary", use_container_width=True):
            start_interview(
                round_info["category"],
                round_info["difficulty"],
                round_info.get("domain_id"),
                role_name,
                role_style,
                round_info.get("question_count", len(questions)),
            )
            st.rerun()
    with fresh:
        if st.button("Choose a new interview", use_container_width=True):
            go("welcome")
            st.rerun()
