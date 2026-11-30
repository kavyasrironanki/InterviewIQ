"""Persistent navigation."""

import streamlit as st

from interviewiq.config import APP_NAME
from interviewiq.state import go


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(
            f"""
            <div class="iq-sidebar-brand">
              <span class="iq-sidebar-mark">IQ</span>
              <div><strong>{APP_NAME}</strong><small>AI interview practice</small></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "Practice role-specific questions one round at a time. Your answers stay in this browser session."
        )

        if st.button("Welcome", use_container_width=True):
            go("welcome")
            st.rerun()

        questions = st.session_state.get("questions") or []
        round_info = st.session_state.get("round")
        page = st.session_state.get("page")
        if round_info and page != "interview":
            if st.button("Resume interview", use_container_width=True):
                go("interview")
                st.rerun()
        if questions and page != "summary":
            if st.button("View summary", use_container_width=True):
                go("summary")
                st.rerun()

        st.markdown("---")
        st.markdown(
            "**Powered by Gemini:** questions and feedback adapt to your selected domain, role, and difficulty."
        )
