"""Presentation helpers for final interview feedback."""

import streamlit as st


def render_final_report(
    report: dict,
    questions: list[dict],
    answers: dict,
    follow_up_answers: dict | None = None,
) -> None:
    """Render the overall score and detailed feedback for a complete interview."""
    follow_up_answers = follow_up_answers or {}
    raw_score = report.get("overall_score")
    score = max(0, min(100, int(raw_score))) if raw_score is not None else 0
    score_label = str(score) if raw_score is not None else "N/A"
    st.markdown(
        f"""
        <section class="iq-report-hero">
          <div class="iq-score-ring" style="--iq-score-angle:{score * 3.6}deg">
            <span>{score_label}</span>
          </div>
          <div>
            <p class="iq-report-label">YOUR INTERVIEW SCORE</p>
            <h2>Final interview feedback</h2>
            <p>A complete review of your answers, follow-up responses, and next steps.</p>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        report.get(
            "score_method",
            "The overall score is the average of all question scores. Unanswered questions count as zero.",
        )
    )
    if report.get("feedback_source") == "local":
        st.info(
            "Gemini narrative feedback is not included. This report uses local keyword "
            "coverage and reference notes; it does not assess correctness or meaning."
        )
    elif report.get("feedback_source") == "gemini":
        st.caption("Narrative feedback is Gemini-generated; scores remain locally calculated.")

    question_feedback = report["question_feedback"]
    st.markdown("#### Question scores")
    scorable_questions = [
        item for item in question_feedback if item.get("score") is not None
    ]
    if scorable_questions:
        st.bar_chart(
            {
                "Question": [
                    f"Q{item['question_number']}" for item in scorable_questions
                ],
                "Score": [item["score"] for item in scorable_questions],
            },
            x="Question",
            y="Score",
            height=250,
            color="#087f75",
        )
    else:
        st.caption("No question scores are available because no reference notes could be scored.")

    score_dimensions = (
        ("Correctness", "correctness_score"),
        ("Relevance", "relevance_score"),
        ("Completeness", "completeness_score"),
        ("Communication", "communication_score"),
    )
    st.markdown("#### Performance by skill")
    available_dimensions = [
        (label, field)
        for label, field in score_dimensions
        if any(item.get(field) is not None for item in question_feedback)
    ]
    if available_dimensions:
        st.bar_chart(
            {
                "Skill": [label for label, _ in available_dimensions],
                "Average score": [
                    round(
                        sum(
                            item[field]
                            for item in question_feedback
                            if item.get(field) is not None
                        )
                        / sum(
                            item.get(field) is not None
                            for item in question_feedback
                        )
                    )
                    for _, field in available_dimensions
                ],
            },
            x="Skill",
            y="Average score",
            height=230,
            color="#4d6bc5",
        )
    else:
        st.caption(
            "Correctness, relevance, completeness, and communication are not scored "
            "by the local keyword-coverage method."
        )

    strengths, mistakes = st.columns(2)
    with strengths:
        with st.container(border=True):
            st.markdown("### ✦ Your strengths")
            st.caption("What you demonstrated well")
            for item in report["strengths"]:
                st.markdown(f"- {item}")
    with mistakes:
        with st.container(border=True):
            st.markdown("### Areas to strengthen")
            st.caption("Concepts and details to revisit")
            for item in report["mistakes_and_missing_concepts"]:
                st.markdown(f"- {item}")

    improvement, preparation = st.columns(2)
    with improvement:
        st.markdown("#### Improvement priorities")
        for item in report["areas_for_improvement"]:
            st.markdown(f"- {item}")
    with preparation:
        st.markdown("#### Your preparation plan")
        for item in report["preparation_recommendations"]:
            st.markdown(f"- {item}")

    feedback_by_number = {item["question_number"]: item for item in question_feedback}
    st.markdown('<p class="iq-section-title">Question-by-question review</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="iq-section-copy">Open a question to see your answer, scores, and personalized coaching.</p>',
        unsafe_allow_html=True,
    )
    for number, question in enumerate(questions, start=1):
        feedback = feedback_by_number[number]
        score_label = (
            f"{feedback['score']}/100"
            if feedback["answered"] and feedback.get("score") is not None
            else "Answered · not scored"
            if feedback["answered"]
            else "Unanswered · 0/100"
        )
        with st.expander(f"Question {number} · {score_label}", expanded=number == 1):
            st.markdown(question["prompt"])
            st.markdown("**Your answer**")
            answer = (answers.get(question["id"]) or "").strip()
            if answer and question.get("question_type") == "coding":
                st.code(answer, language="python")
            else:
                st.write(answer or "_Not answered._")

            question_score = feedback.get("score")
            st.metric(
                "Question score",
                f"{question_score}/100"
                if question_score is not None
                else "Not scored",
            )
            score_columns = st.columns(4)
            score_columns[0].metric(
                "Correctness",
                (
                    f"{feedback['correctness_score']}/100"
                    if feedback.get("correctness_score") is not None
                    else "Not scored"
                ),
            )
            score_columns[1].metric(
                "Relevance",
                (
                    f"{feedback['relevance_score']}/100"
                    if feedback.get("relevance_score") is not None
                    else "Not scored"
                ),
            )
            score_columns[2].metric(
                "Completeness",
                (
                    f"{feedback['completeness_score']}/100"
                    if feedback.get("completeness_score") is not None
                    else "Not scored"
                ),
            )
            score_columns[3].metric(
                "Communication",
                (
                    f"{feedback['communication_score']}/100"
                    if feedback.get("communication_score") is not None
                    else "Not scored"
                ),
            )
            st.write(feedback["feedback"])
            st.markdown("**Role-specific assessment**")
            for item in feedback["role_specific_evaluation"]:
                st.markdown(f"- {item}")

            item_strengths, item_mistakes = st.columns(2)
            with item_strengths:
                st.markdown("**Strengths**")
                for item in feedback["strengths"]:
                    st.markdown(f"- {item}")
            with item_mistakes:
                st.markdown("**Mistakes or missing concepts**")
                for item in feedback["mistakes_and_missing_concepts"]:
                    st.markdown(f"- {item}")

            st.markdown("**Suggestions**")
            for item in feedback["suggestions"]:
                st.markdown(f"- {item}")
            with st.container(border=True, key=f"iq-report-followup-{number}"):
                st.markdown(
                    '<div class="iq-followup-heading">✦ AI Follow-up Challenge</div>',
                    unsafe_allow_html=True,
                )
                st.markdown("**Follow-up question**")
                st.write(feedback["follow_up_question"])
                st.markdown("**Your follow-up answer**")
                follow_up_answer = (
                    follow_up_answers.get(question["id"]) or ""
                ).strip()
                st.write(follow_up_answer or "_Not answered._")
                st.metric(
                    "Follow-up completion",
                    "Submitted" if feedback["follow_up_answered"] else "Not submitted",
                )
                st.caption("Completion only; follow-up content is not locally graded.")
                st.write(feedback["follow_up_feedback"])

            with st.container(border=True, key=f"iq-report-improvement-{number}"):
                st.markdown(
                    '<div class="iq-followup-heading">✦ Answer Improvement Simulator</div>',
                    unsafe_allow_html=True,
                )
                st.markdown("**Improved model answer**")
                if question.get("question_type") == "coding":
                    if feedback.get("improved_answer_is_code", True):
                        st.code(feedback["improved_model_answer"], language="python")
                    else:
                        st.write(feedback["improved_model_answer"])
                    st.markdown("**Logic, edge cases, and complexity**")
                    st.write(feedback["improved_answer_explanation"])
                else:
                    st.write(feedback["improved_model_answer"])
                st.markdown("**What was missing or incorrect**")
                st.write(feedback["what_was_missing_or_incorrect"])
                st.markdown("**Why this answer is stronger**")
                st.write(feedback["why_improved_answer_is_stronger"])
            if question.get("question_type") == "coding":
                st.caption(
                    "Neither your code nor the model answer was executed; feedback is based on logical review."
                )
