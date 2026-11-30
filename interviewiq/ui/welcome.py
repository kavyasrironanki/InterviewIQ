"""Welcome screen with branding and interview setup."""

import streamlit as st

from interviewiq.config import APP_NAME, DOMAINS, SPECIALIZATIONS, TAGLINE
from interviewiq.ui.setup import render_setup


def render_welcome() -> None:
    st.markdown(
        f"""
        <section class="iq-hero">
          <div class="iq-hero-copy">
            <p class="iq-kicker">AI INTERVIEW STUDIO · {TAGLINE}</p>
            <h1>Interview<span>IQ</span></h1>
            <p>
              Practice with an AI interviewer, go deeper with answer-specific
              challenges, and finish with feedback you can put to work.
            </p>
          </div>
          <aside class="iq-hero-aside" aria-label="InterviewIQ features">
            <div class="iq-hero-stat">
              <strong>{len(DOMAINS)} career domains</strong>
              <span>{len(SPECIALIZATIONS)} specializations</span>
            </div>
            <div class="iq-hero-stat">
              <strong>5 · 10 · 15 questions</strong>
              <span>Choose your interview length</span>
            </div>
            <div class="iq-hero-stat">
              <strong>Personal feedback</strong>
              <span>Powered by Gemini</span>
            </div>
          </aside>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="iq-grid">
          <article class="iq-card">
            <p class="iq-step">Step 1</p>
            <h3>Choose your field</h3>
            <p>Explore engineering, IT, data, business, finance, and professional roles.</p>
          </article>
          <article class="iq-card">
            <p class="iq-step">Step 2</p>
            <h3>Set difficulty</h3>
            <p>Beginner, intermediate, or advanced. Switch any time before you start.</p>
          </article>
          <article class="iq-card">
            <p class="iq-step">Step 3</p>
            <h3>Take the challenge</h3>
            <p>Answer each question, then respond to a follow-up based on your answer.</p>
          </article>
          <article class="iq-card">
            <p class="iq-step">Step 4</p>
            <h3>Get your report</h3>
            <p>Review your score, strengths, next steps, and improved model answers.</p>
          </article>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_setup()
    st.markdown(
        f'<p class="iq-note">{APP_NAME} keeps interview answers in your current browser session. Refreshing starts a new session.</p>',
        unsafe_allow_html=True,
    )
