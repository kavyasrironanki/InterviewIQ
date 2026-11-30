"""Domain, specialization, difficulty, and interview setup controls."""

import streamlit as st

from interviewiq.config import (
    DIFFICULTIES,
    DOMAINS,
    INTERVIEW_LENGTHS,
    get_categories_for_domain,
    get_category,
    get_difficulty,
)
from interviewiq.state import start_interview


_CUSTOM_ROLE_STYLES = {
    "Auto-detect from role": "auto",
    "Programming / software": "programming",
    "Technical / engineering": "technical",
    "Numerical / analytical": "analytical",
    "Professional / behavioral": "professional",
}


def _render_domain_dashboard() -> None:
    st.markdown(
        '<p class="iq-report-label">01 · Choose your branch or career area</p>',
        unsafe_allow_html=True,
    )
    selected_domain = st.session_state.domain_id
    for row_start in range(0, len(DOMAINS), 3):
        columns = st.columns(3)
        for column, domain in zip(columns, DOMAINS[row_start : row_start + 3]):
            with column:
                with st.container(border=True, key=f"iq-category-{domain.id}"):
                    st.markdown(
                        f'<span class="iq-category-icon">{domain.icon}</span>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"### {domain.name}")
                    st.write(domain.blurb)
                    if domain.id == "custom_role":
                        st.caption("Bring your own branch, specialization, or job title.")
                    else:
                        st.caption(
                            f"{len(domain.specializations)} specializations to explore"
                        )
                    is_selected = selected_domain == domain.id
                    if is_selected:
                        st.markdown(
                            '<span class="iq-pill">Selected</span>',
                            unsafe_allow_html=True,
                        )
                    if st.button(
                        "Selected" if is_selected else "Explore",
                        key=f"choose_domain_{domain.id}",
                        type="primary" if is_selected else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state.domain_id = domain.id
                        st.session_state.category = None
                        st.session_state.specialization_id = None
                        st.session_state.custom_role_name = ""
                        st.rerun()


def _render_specialization_selection(domain_id: str) -> tuple[str | None, str, str]:
    domain = next(item for item in DOMAINS if item.id == domain_id)
    if domain_id == "custom_role":
        role_name = st.text_input(
            "Your branch, specialization, or job role",
            key="custom_role_input",
            placeholder="For example: Robotics Engineer or Product Manager",
            help="Use the role title you want Gemini to tailor questions and feedback for.",
        ).strip()
        st.session_state.custom_role_name = role_name
        role_style_label = st.selectbox(
            "Question style",
            options=tuple(_CUSTOM_ROLE_STYLES),
            key="custom_role_style",
            help="Auto-detect is a good starting point; choose a style if your role spans several areas.",
        )
        return "custom_role", role_name, _CUSTOM_ROLE_STYLES[role_style_label]

    specializations = get_categories_for_domain(domain_id)
    specialization_ids = [item.id for item in specializations]
    current_id = st.session_state.category
    default_index = (
        specialization_ids.index(current_id)
        if current_id in specialization_ids
        else 0
    )
    st.markdown(
        f'<p class="iq-report-label">02 · Choose a {domain.name} specialization</p>',
        unsafe_allow_html=True,
    )
    category_id = st.selectbox(
        "Specialization",
        options=specialization_ids,
        index=default_index,
        format_func=lambda value: get_category(value).name,
        key=f"specialization_{domain_id}",
    )
    category = get_category(category_id)
    st.caption(category.blurb)
    return category_id, category.name, "auto"


def render_setup() -> None:
    st.markdown(
        '<p class="iq-section-title">Build your practice round</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="iq-section-copy">Choose your career path, difficulty, and interview length. Gemini will tailor the round to your selection.</p>',
        unsafe_allow_html=True,
    )
    _render_domain_dashboard()

    domain_id = st.session_state.domain_id
    category_id = None
    role_name = ""
    role_style = "auto"
    if domain_id:
        selected_domain = next(item for item in DOMAINS if item.id == domain_id)
        st.markdown(
            f'<p class="iq-report-label">02 · Define your {selected_domain.name} interview</p>',
            unsafe_allow_html=True,
        )
        category_id, role_name, role_style = _render_specialization_selection(domain_id)
        st.session_state.category = category_id
        st.session_state.specialization_id = category_id
        st.session_state.role_name = role_name
        st.session_state.role_style = role_style

    st.markdown(
        '<p class="iq-report-label">03 · Choose your difficulty</p>',
        unsafe_allow_html=True,
    )
    diff_columns = st.columns(len(DIFFICULTIES))
    for column, difficulty in zip(diff_columns, DIFFICULTIES):
        with column:
            with st.container(border=True, key=f"iq-difficulty-{difficulty.id}"):
                selected = st.session_state.difficulty == difficulty.id
                st.markdown(
                    f"### {difficulty.label}"
                    + ("  ·  Selected" if selected else "")
                )
                st.write(difficulty.detail)
                st.caption(
                    {
                        "beginner": "Build confidence with the essentials.",
                        "intermediate": "Apply concepts and explain your choices.",
                        "advanced": "Explore trade-offs and edge cases.",
                    }[difficulty.id]
                )
                if st.button(
                    "Selected" if selected else f"Choose {difficulty.label}",
                    key=f"diff_{difficulty.id}",
                    type="primary" if selected else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.difficulty = difficulty.id
                    st.rerun()

    st.markdown(
        '<p class="iq-report-label">04 · Choose your interview length</p>',
        unsafe_allow_html=True,
    )
    length_columns = st.columns(len(INTERVIEW_LENGTHS))
    for column, question_count in zip(length_columns, INTERVIEW_LENGTHS):
        with column:
            with st.container(border=True, key=f"iq-length-{question_count}"):
                selected = st.session_state.question_count == question_count
                st.markdown(
                    f"### {question_count} questions"
                    + ("  ·  Selected" if selected else "")
                )
                st.write(
                    {
                        5: "A focused, quick practice round.",
                        10: "A balanced round with more coverage.",
                        15: "A deeper, full-length practice interview.",
                    }[question_count]
                )
                if st.button(
                    "Selected" if selected else f"Choose {question_count}",
                    key=f"length_{question_count}",
                    type="primary" if selected else "secondary",
                    use_container_width=True,
                ):
                    st.session_state.question_count = question_count
                    st.rerun()

    ready = bool(domain_id and category_id and role_name.strip())
    if ready:
        domain = next(item for item in DOMAINS if item.id == domain_id)
        difficulty = get_difficulty(st.session_state.difficulty)
        st.success(
            f"Ready to practice · {domain.name} · {role_name} · {difficulty.label} · "
            f"{st.session_state.question_count} questions"
        )
    else:
        st.info(
            "Choose a domain and specialization. For Custom Role, enter a role title to continue."
        )

    if st.button(
        "Start Interview",
        type="primary",
        disabled=not ready,
        use_container_width=True,
    ):
        start_interview(
            category_id,
            st.session_state.difficulty,
            domain_id,
            role_name,
            role_style,
            st.session_state.question_count,
        )
        st.rerun()
