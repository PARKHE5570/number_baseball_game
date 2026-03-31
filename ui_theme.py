"""Streamlit 공통 스타일 (Noto Sans KR, 다크 톤 카드)."""

import streamlit as st


def inject_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&display=swap');
        html, body, [class*="stApp"] {
            font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif !important;
        }
        h1, h2, h3 { letter-spacing: -0.02em; font-weight: 600 !important; }
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 42rem;
        }
        div[data-testid="stSidebarNav"] { padding-top: 1rem; }
        .nb-card {
            background: linear-gradient(160deg, #1e1b4b 0%, #312e81 40%, #1e293b 100%);
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 16px;
            padding: 1.25rem 1.5rem;
            margin: 0.75rem 0;
            color: #e2e8f0;
            box-shadow: 0 12px 40px rgba(15, 23, 42, 0.35);
        }
        .nb-card h3 { color: #f8fafc; margin-top: 0; }
        .nb-muted { color: #94a3b8; font-size: 0.9rem; }
        .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #6366f1, #8b5cf6);
            border: none;
            font-weight: 600;
        }
        .stButton > button[kind="secondary"] {
            border-color: rgba(99,102,241,0.5);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def card_html(title: str, body: str) -> str:
    return f'<div class="nb-card"><h3>{title}</h3><p class="nb-muted" style="margin:0;">{body}</p></div>'
