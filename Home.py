"""
멀티플레이 숫자 야구 — 시작 (Streamlit 멀티페이지)

실행: streamlit run Home.py
"""

import streamlit as st

from ui_theme import card_html, inject_theme

st.set_page_config(
    page_title="숫자 야구",
    page_icon="⚾",
    layout="centered",
    initial_sidebar_state="collapsed",
)

inject_theme()

st.markdown("# 숫자 야구")
st.caption("2~4인 · 1~9 중복 없는 4자리 · i번은 (i+1)번 맞추기")

st.markdown(
    """
    **규칙**  
    자리와 숫자가 같으면 스트라이크, 숫자만 같으면 볼입니다.  
    각자 상대 번호를 가장 먼저 맞춘 순서가 기록되며, 모두가 맞출 때까지 진행됩니다.
    """
)

st.divider()

c1, c2 = st.columns(2)

with c1:
    st.markdown(
        card_html(
            "호스트",
            "방 코드와 인원을 정하고 방을 만듭니다. "
            "아래 버튼은 <strong>방 만들기 전용 페이지</strong>로 이동합니다. "
            "참가자에게는 <strong>참가자 입장</strong> 링크를 따로 보내 주세요.",
        ),
        unsafe_allow_html=True,
    )
    st.page_link("pages/1_host.py", label="방 만들기 (호스트)", icon="🛠️", use_container_width=True)

with c2:
    st.markdown(
        card_html(
            "참가자",
            "호스트가 알려 준 방 코드와 닉네임으로 입장합니다. "
            "이 링크만 열면 호스트 화면과 섞이지 않습니다.",
        ),
        unsafe_allow_html=True,
    )
    st.page_link("pages/2_join.py", label="참가자 입장", icon="🚪", use_container_width=True)

st.divider()

st.page_link("pages/3_game.py", label="게임 화면으로 바로 가기", icon="🎯", use_container_width=True)
st.caption("방 생성 또는 입장 후 세션에 저장된 방·닉네임으로 이어서 플레이합니다.")

st.sidebar.markdown("### 메뉴")
st.sidebar.page_link("Home.py", label="시작", icon="🏠")
st.sidebar.page_link("pages/1_host.py", label="호스트 · 방 만들기", icon="🛠️")
st.sidebar.page_link("pages/2_join.py", label="참가자 · 입장", icon="🚪")
st.sidebar.page_link("pages/3_game.py", label="게임", icon="🎯")
