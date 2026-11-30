"""Custom CSS. Streamlit supplies the widgets; this file supplies the look."""

import streamlit as st


def inject_styles() -> None:
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

          :root {
            --iq-ink: #12243a;
            --iq-muted: #61738b;
            --iq-teal: #087f75;
            --iq-teal-bright: #39d6bb;
            --iq-border: #e2eaf2;
            --iq-surface: #ffffff;
            --iq-background: #f3f7fb;
          }

          html, body, [class*="css"] {
            font-family: "DM Sans", "Segoe UI", sans-serif;
          }

          .stApp {
            background:
              radial-gradient(ellipse at 12% 0%, rgba(196, 239, 234, 0.26), transparent 34rem),
              var(--iq-background);
            color: var(--iq-ink);
          }

          .block-container {
            max-width: 1120px;
            padding-top: 1.8rem;
            padding-bottom: 4rem;
          }

          header[data-testid="stHeader"] { background: transparent; }
          footer { visibility: hidden; height: 0; }

          h1, h2, h3, h4 {
            color: var(--iq-ink);
            font-family: "Manrope", "Segoe UI", sans-serif;
            letter-spacing: -0.035em;
          }

          p, li, label, [data-testid="stMarkdownContainer"] {
            line-height: 1.58;
          }

          div.stButton > button {
            min-height: 2.85rem;
            border: 1px solid #d8e2ec;
            border-radius: 12px;
            color: var(--iq-ink);
            font-weight: 700;
            transition: transform 140ms ease, box-shadow 140ms ease, border-color 140ms ease;
          }

          div.stButton > button:hover {
            border-color: #8bcfc5;
            box-shadow: 0 7px 18px rgba(18, 60, 75, 0.09);
            transform: translateY(-1px);
          }

          div.stButton > button[kind="primary"] {
            border: 0;
            color: #ffffff;
            background: linear-gradient(135deg, #0b8d7f 0%, #096a69 100%);
            box-shadow: 0 8px 18px rgba(8, 127, 117, 0.2);
          }

          .iq-hero {
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 2rem;
            min-height: 285px;
            margin: 0 0 1.35rem;
            padding: 2.65rem 2.7rem;
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 28px;
            color: #f8fbff;
            background:
              radial-gradient(circle at 87% 14%, rgba(57, 214, 187, 0.31), transparent 19rem),
              radial-gradient(circle at 100% 100%, rgba(67, 117, 255, 0.2), transparent 23rem),
              linear-gradient(125deg, #10243b 0%, #133d50 58%, #086e70 125%);
            box-shadow: 0 24px 55px rgba(16, 36, 59, 0.16);
          }

          .iq-hero::after {
            position: absolute;
            right: -5.3rem;
            bottom: -9.5rem;
            width: 23rem;
            height: 23rem;
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 50%;
            content: "";
            box-shadow: 0 0 0 2.2rem rgba(255,255,255,0.025), 0 0 0 4.4rem rgba(255,255,255,0.02);
            pointer-events: none;
          }

          .iq-hero-copy { position: relative; z-index: 1; max-width: 42rem; }

          .iq-kicker {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            margin: 0 0 1rem;
            padding: 0.35rem 0.72rem;
            border: 1px solid rgba(255,255,255,0.19);
            border-radius: 999px;
            color: #c9fff3;
            background: rgba(255,255,255,0.08);
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.11em;
            text-transform: uppercase;
          }

          .iq-hero h1 {
            margin: 0;
            color: #ffffff;
            font-family: "Manrope", "Segoe UI", sans-serif;
            font-size: clamp(2.8rem, 6vw, 4.6rem);
            font-weight: 800;
            letter-spacing: -0.075em;
            line-height: 0.98;
          }

          .iq-hero h1 span { color: #65e4cc; }

          .iq-hero p {
            max-width: 39rem;
            margin: 1.15rem 0 0;
            color: rgba(244, 250, 255, 0.84);
            font-size: 1.08rem;
            line-height: 1.65;
          }

          .iq-hero-aside {
            position: relative;
            z-index: 1;
            flex: 0 0 220px;
            padding: 1.2rem;
            border: 1px solid rgba(255,255,255,0.15);
            border-radius: 18px;
            background: rgba(255,255,255,0.075);
            backdrop-filter: blur(8px);
          }

          .iq-hero-stat { padding: 0.62rem 0; }
          .iq-hero-stat + .iq-hero-stat { border-top: 1px solid rgba(255,255,255,0.13); }
          .iq-hero-stat strong { display: block; color: #ffffff; font-size: 1.06rem; }
          .iq-hero-stat span { color: rgba(233, 246, 250, 0.7); font-size: 0.82rem; }

          .iq-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.85rem;
            margin: 0.3rem 0 1.8rem;
          }

          .iq-card {
            min-height: 100%;
            padding: 1.1rem;
            border: 1px solid var(--iq-border);
            border-radius: 18px;
            background: var(--iq-surface);
            box-shadow: 0 8px 24px rgba(18, 36, 58, 0.035);
          }

          .iq-step {
            margin: 0 0 0.45rem;
            color: var(--iq-teal);
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.09em;
            text-transform: uppercase;
          }

          .iq-card h3 {
            margin: 0 0 0.38rem;
            color: var(--iq-ink);
            font-size: 1rem;
          }

          .iq-card p {
            margin: 0;
            color: var(--iq-muted);
            font-size: 0.9rem;
            line-height: 1.5;
          }

          .iq-section-title {
            margin: 0.35rem 0 0.2rem;
            color: var(--iq-ink);
            font-family: "Manrope", "Segoe UI", sans-serif;
            font-size: 1.7rem;
            font-weight: 800;
            letter-spacing: -0.05em;
          }

          .iq-section-copy {
            margin: 0 0 1rem;
            color: var(--iq-muted);
            font-size: 0.96rem;
          }

          .iq-pill {
            display: inline-flex;
            align-items: center;
            margin-top: 0.4rem;
            padding: 0.23rem 0.65rem;
            border: 1px solid #a8e8dc;
            border-radius: 999px;
            color: #086c62;
            background: #e4faf5;
            font-size: 0.76rem;
            font-weight: 800;
          }

          .iq-note {
            margin-top: 1rem;
            color: #74849a;
            font-size: 0.88rem;
            text-align: center;
          }

          [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: var(--iq-border);
            border-radius: 18px;
            background: rgba(255,255,255,0.86);
            box-shadow: 0 8px 22px rgba(18, 36, 58, 0.035);
          }

          [class*="st-key-iq-category-"] [data-testid="stVerticalBlockBorderWrapper"],
          [class*="st-key-iq-difficulty-"] [data-testid="stVerticalBlockBorderWrapper"],
          [class*="st-key-iq-length-"] [data-testid="stVerticalBlockBorderWrapper"] {
            height: 100%;
            transition: transform 150ms ease, box-shadow 150ms ease, border-color 150ms ease;
          }

          [class*="st-key-iq-category-"] [data-testid="stVerticalBlockBorderWrapper"]:hover,
          [class*="st-key-iq-difficulty-"] [data-testid="stVerticalBlockBorderWrapper"]:hover,
          [class*="st-key-iq-length-"] [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #a4dcd3;
            box-shadow: 0 12px 25px rgba(18, 60, 75, 0.08);
            transform: translateY(-2px);
          }

          [class*="st-key-iq-question-card"] [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: #d7e8e7;
            background: linear-gradient(145deg, #ffffff 0%, #f7fbfb 100%);
          }

          [class*="st-key-iq-followup-card"] [data-testid="stVerticalBlockBorderWrapper"],
          [class*="st-key-iq-report-followup-"] [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: #a8ded6;
            background: linear-gradient(145deg, #f7fffd 0%, #effaf8 100%);
          }

          [class*="st-key-iq-report-improvement-"] [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: #d5d3f0;
            background: linear-gradient(145deg, #fbfaff 0%, #f5f4ff 100%);
          }

          .iq-category-icon {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 2.6rem;
            height: 2.6rem;
            margin-bottom: 0.45rem;
            border-radius: 13px;
            background: #e8f7f5;
            font-size: 1.35rem;
          }

          .iq-session-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            margin: 0.9rem 0 0.6rem;
            padding: 0.9rem 1.05rem;
            border: 1px solid var(--iq-border);
            border-radius: 16px;
            background: #ffffff;
          }

          .iq-session-bar strong { display: block; color: var(--iq-ink); }
          .iq-session-bar span { color: var(--iq-muted); font-size: 0.88rem; }

          [data-testid="stProgress"] > div > div > div > div {
            background: linear-gradient(90deg, #087f75, #42c9ae);
            border-radius: 999px;
          }

          [data-testid="stProgress"] > div {
            height: 0.55rem;
            border-radius: 999px;
            background: #e4edf3;
          }

          div[data-testid="stTextArea"] textarea {
            min-height: 8rem;
            border: 1px solid #d7e2eb;
            border-radius: 14px;
            background: #ffffff;
            line-height: 1.55;
          }

          div[data-testid="stTextArea"] textarea:focus {
            border-color: #38a99a;
            box-shadow: 0 0 0 3px rgba(8, 127, 117, 0.1);
          }

          .iq-report-hero {
            display: flex;
            align-items: center;
            gap: 1.2rem;
            margin: 0.8rem 0 1.2rem;
            padding: 1.35rem;
            border: 1px solid #dcebe9;
            border-radius: 22px;
            background: linear-gradient(120deg, #ffffff 0%, #effaf8 100%);
          }

          .iq-score-ring {
            display: grid;
            flex: 0 0 94px;
            place-items: center;
            width: 94px;
            height: 94px;
            border-radius: 50%;
            background: conic-gradient(#0b8d7f var(--iq-score-angle), #d9e9e7 0deg);
            box-shadow: inset 0 0 0 1px rgba(8,127,117,0.08);
          }

          .iq-score-ring span {
            display: grid;
            place-items: center;
            width: 76px;
            height: 76px;
            border-radius: 50%;
            color: var(--iq-ink);
            background: #ffffff;
            font-family: "Manrope", "Segoe UI", sans-serif;
            font-size: 1.28rem;
            font-weight: 800;
          }

          .iq-report-hero h2 { margin: 0; font-size: 1.35rem; }
          .iq-report-hero p { margin: 0.25rem 0 0; color: var(--iq-muted); }

          .iq-report-label {
            margin: 1.3rem 0 0.55rem;
            color: #08766c;
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.1em;
            text-transform: uppercase;
          }

          .iq-followup-heading {
            color: #08766c;
            font-family: "Manrope", "Segoe UI", sans-serif;
            font-size: 1.05rem;
            font-weight: 800;
          }

          [class*="st-key-iq-report-improvement-"] .iq-followup-heading {
            color: #5146a4;
          }

          [data-testid="stVegaLiteChart"],
          [data-testid="stArrowVegaLiteChart"] {
            overflow: hidden;
            border: 1px solid var(--iq-border);
            border-radius: 16px;
            background: #ffffff;
          }

          [data-testid="stMetric"] {
            padding: 0.8rem 0.9rem;
            border: 1px solid var(--iq-border);
            border-radius: 15px;
            background: #ffffff;
          }

          [data-testid="stMetricLabel"] { color: var(--iq-muted); }

          [data-testid="stSidebar"] {
            border-right: 1px solid #e3ebf2;
            background: #f8fbfd;
          }

          .iq-sidebar-brand {
            display: flex;
            align-items: center;
            gap: 0.7rem;
            margin: 0.15rem 0 0.7rem;
          }

          .iq-sidebar-mark {
            display: grid;
            place-items: center;
            width: 2.45rem;
            height: 2.45rem;
            border-radius: 12px;
            color: #ffffff;
            background: linear-gradient(135deg, #0b8d7f, #16435a);
            font-family: "Manrope", sans-serif;
            font-size: 0.82rem;
            font-weight: 800;
          }

          .iq-sidebar-brand strong { display: block; color: var(--iq-ink); }
          .iq-sidebar-brand small { color: var(--iq-muted); font-size: 0.75rem; }

          [data-testid="stSidebar"] div.stButton > button {
            background: #ffffff;
            text-align: left;
          }

          @media (max-width: 900px) {
            .iq-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .iq-hero { padding: 2rem; }
            .iq-hero-aside { flex-basis: 185px; }
          }

          @media (max-width: 680px) {
            .block-container { padding: 1rem 1rem 2.5rem; }
            .iq-hero {
              align-items: flex-start;
              flex-direction: column;
              gap: 1.25rem;
              min-height: auto;
              padding: 1.6rem 1.35rem;
              border-radius: 22px;
            }
            .iq-hero-aside {
              display: flex;
              flex-basis: auto;
              width: 100%;
              gap: 0.8rem;
              padding: 0.65rem 0.85rem;
            }
            .iq-hero-stat { flex: 1; padding: 0.25rem 0.2rem; }
            .iq-hero-stat + .iq-hero-stat {
              border-top: 0;
              border-left: 1px solid rgba(255,255,255,0.13);
              padding-left: 0.85rem;
            }
            .iq-hero h1 { font-size: 3rem; }
            .iq-hero p { font-size: 0.98rem; }
            .iq-grid { grid-template-columns: 1fr 1fr; gap: 0.6rem; }
            .iq-card { padding: 0.85rem; }
            .iq-session-bar { align-items: flex-start; flex-direction: column; }
            .iq-report-hero { align-items: flex-start; padding: 1rem; }
            .iq-score-ring { flex-basis: 76px; width: 76px; height: 76px; }
            .iq-score-ring span { width: 62px; height: 62px; font-size: 1.05rem; }
            [data-testid="stHorizontalBlock"] { flex-direction: column; gap: 0.65rem; }
            [data-testid="column"] {
              width: 100% !important;
              flex: 1 1 100% !important;
            }
          }

          @media (max-width: 390px) {
            .iq-grid { grid-template-columns: 1fr; }
            .iq-hero-aside { gap: 0.4rem; }
            .iq-hero-stat strong { font-size: 0.92rem; }
            .iq-hero-stat span { font-size: 0.72rem; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
