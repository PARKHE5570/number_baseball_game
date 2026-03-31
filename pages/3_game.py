"""게임 화면"""

import streamlit as st

from game_core import board_text, get_room, status_text, submit_guess, submit_secret
from ui_theme import inject_theme

st.set_page_config(page_title="게임", page_icon="🎯", layout="centered")
inject_theme()

if "nb_room" not in st.session_state:
    st.session_state.nb_room = ""
if "nb_name" not in st.session_state:
    st.session_state.nb_name = ""

st.markdown("## 게임")
room = st.session_state.nb_room.strip().upper()
name = st.session_state.nb_name.strip()

if not room or not name:
    st.warning("먼저 **호스트** 또는 **참가자** 페이지에서 방을 만들거나 입장해 주세요.")
    c1, c2 = st.columns(2)
    with c1:
        st.page_link("pages/1_host.py", label="호스트 · 방 만들기", icon="🛠️", use_container_width=True)
    with c2:
        st.page_link("pages/2_join.py", label="참가자 · 입장", icon="🚪", use_container_width=True)
    st.stop()

r = get_room(room)
if not r:
    st.error("방을 찾을 수 없습니다. 방 코드를 확인하거나 다시 입장해 주세요.")
    st.stop()
if not any(p.name == name for p in r.players):
    st.error("이 방에 등록되지 않은 닉네임입니다.")
    st.stop()

# 상단 상태 바
st.markdown(
    f'<div style="background:rgba(99,102,241,0.15);border-radius:12px;padding:0.75rem 1rem;margin-bottom:1rem;border:1px solid rgba(99,102,241,0.3);">'
    f"<strong>방 {room}</strong> · <strong>{name}</strong><br/>"
    f'<span style="opacity:0.9;">{status_text(room, name)}</span></div>',
    unsafe_allow_html=True,
)

col_a, col_b = st.columns([1.1, 1])
with col_a:
    st.text_area("보드 · 로그", value=board_text(room, name), height=320, disabled=True, key="board_view")
with col_b:
    st.markdown("##### 비밀 번호")
    sec = st.text_input("1~9, 중복 없음 4자리", max_chars=4, label_visibility="collapsed", placeholder="4321", key="secret_field")
    if st.button("비밀 번호 제출", use_container_width=True):
        ok, msg = submit_secret(room, name, sec)
        if ok:
            st.success(msg)
        else:
            st.error(msg)
        st.rerun()

    st.markdown("##### 추측")
    g = st.text_input("추측 4자리", max_chars=4, label_visibility="collapsed", placeholder="1234", key="guess_field")
    if st.button("추측 제출", type="primary", use_container_width=True):
        ok, msg = submit_guess(room, name, g)
        if ok:
            st.success(msg)
        else:
            st.warning(msg)
        st.rerun()

if st.button("보드 새로고침", use_container_width=True):
    st.rerun()

st.divider()
c1, c2, c3 = st.columns(3)
with c1:
    st.page_link("pages/1_host.py", label="호스트", icon="🛠️")
with c2:
    st.page_link("pages/2_join.py", label="참가자", icon="🚪")
with c3:
    st.page_link("Home.py", label="시작", icon="🏠")
