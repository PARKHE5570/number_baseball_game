"""참가자: 방 입장 (별도 URL 경로 /2_join)"""

import streamlit as st

from game_core import join_room
from ui_theme import inject_theme

st.set_page_config(page_title="참가자 · 입장", page_icon="🚪", layout="centered")
inject_theme()

if "nb_room" not in st.session_state:
    st.session_state.nb_room = ""
if "nb_name" not in st.session_state:
    st.session_state.nb_name = ""

st.markdown("## 참가자 · 방 입장")
st.caption("호스트가 알려 준 **방 코드**를 입력하세요. (같은 서버·같은 실행 인스턴스여야 합니다.)")

code = st.text_input("방 코드", value=st.session_state.nb_room, placeholder="예: TEAM7", key="join_code")
name = st.text_input("닉네임 (방 안에서 유일)", value=st.session_state.nb_name, key="join_name")

if st.button("방 입장", type="primary", use_container_width=True):
    ok, msg = join_room(code, name)
    if ok:
        st.session_state.nb_room = code.strip().upper()
        st.session_state.nb_name = name.strip()
        st.success(msg)
        st.page_link("pages/3_game.py", label="게임 화면으로 이동", icon="🎯", use_container_width=True)
    else:
        st.error(msg)

st.divider()
st.page_link("Home.py", label="← 시작으로", icon="🏠")
