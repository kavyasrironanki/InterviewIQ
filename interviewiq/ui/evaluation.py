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
    score = max(0, min(100, int(report["overall_score"])))
    st.markdown(
        f"""
        <section class="iq-report-hero">
          <div class="iq-score-ring" style="--iq-score-angle:{score * 3.6}deg">
            <span>{score}</span>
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
        "The overall score is the average of all question scores. Unanswered questions count as zero."
    )

    question_feedback = report["question_feedback"]
    st.markdown("#### Question scores")
    st.bar_chart(
        {
            "Question": [
                f"Q{item['question_number']}" for item in question_feedback
            ],
            "Score": [item["score"] for item in question_feedback],
        },
        x="Question",
        y="Score",
        height=250,
        color="#087f75",
    )

    score_dimensions = (
        ("Correctness", "correctness_score"),
        ("Relevance", "relevance_score"),
        ("Completeness", "completeness_score"),
        ("Communication", "communication_score"),
    )
    st.markdown("#### Performance by skill")
    st.bar_chart(
        {
            "Skill": [label for label, _ in score_dimensions],
            "Average score": [
                round(
                    sum(item[field] for item in question_feedback)
                    / len(question_feedback)
                )
                for _, field in score_dimensions
            ],
        },
        x="Skill",
        y="Average score",
        height=230,
        color="#4d6bc5",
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

            st.metric("Question score", f"{feedback['score']}/100")
            score_columns = st.columns(4)
            score_columns[0].metric(
                "Correctness", f"{feedback['correctness_score']}/100"
            )
            score_columns[1].metric(
                "Relevance", f"{feedback['relevance_score']}/100"
            )
            score_columns[2].metric(
                "Completeness", f"{feedback['completeness_score']}/100"
            )
            score_columns[3].metric(
                "Communication", f"{feedback['communication_score']}/100"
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
                st.metric("Follow-up score", f"{feedback['follow_up_score']}/100")
                st.write(feedback["follow_up_feedback"])

            with st.container(border=True, key=f"iq-report-improvement-{number}"):
                st.markdown(
                    '<div class="iq-followup-heading">✦ Answer Improvement Simulator</div>',
                    unsafe_allow_html=True,
                )
                st.markdown("**Improved model answer**")
                if question.get("question_type") == "coding":
                    st.code(feedback["improved_model_answer"], language="python")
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
