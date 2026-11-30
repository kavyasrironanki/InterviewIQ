"""InterviewIQ entry point.

Run from the project folder:

    streamlit run app.py
"""

import streamlit as st

from interviewiq import __version__
from interviewiq.config import APP_NAME, TAGLINE
from interviewiq.state import init_state
from interviewiq.ui.interview import render_interview
from interviewiq.ui.sidebar import render_sidebar
from interviewiq.ui.styles import inject_styles
from interviewiq.ui.summary import render_summary
from interviewiq.ui.welcome import render_welcome


def main() -> None:
    st.set_page_config(
        page_title=APP_NAME,
        page_icon="🎯",
        layout="centered",
        initial_sidebar_state="expanded",
    )
    init_state()
    inject_styles()
    render_sidebar()

    page = st.session_state.page
    if page == "interview":
        render_interview()
    elif page == "summary":
        render_summary()
    else:
        render_welcome()

    st.caption(f"{APP_NAME} {__version__} · {TAGLINE}")


if __name__ == "__main__":
    main()
