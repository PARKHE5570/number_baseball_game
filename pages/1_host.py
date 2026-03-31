"""호스트: 방 만들기 (별도 URL 경로 /1_host)"""

import streamlit as st

from game_core import create_room
from ui_theme import inject_theme

st.set_page_config(page_title="호스트 · 방 만들기", page_icon="🛠️", layout="centered")
inject_theme()

if "nb_room" not in st.session_state:
    st.session_state.nb_room = ""
if "nb_name" not in st.session_state:
    st.session_state.nb_name = ""

st.markdown("## 호스트 · 방 만들기")
st.caption("Colab에서는 이 노트북/프로세스 하나만 실행하고, 나온 URL의 **참가자 입장** 링크를 공유하세요.")

with st.container():
    code = st.text_input("방 코드", value=st.session_state.nb_room, placeholder="예: TEAM7", key="host_code")
    name = st.text_input("닉네임 (1번, 방 안에서 유일)", value=st.session_state.nb_name, key="host_name")
    num = st.select_slider("방 인원", options=[2, 3, 4], value=2)

    if st.button("방 만들기", type="primary", use_container_width=True):
        ok, msg = create_room(code, name, num)
        if ok:
            st.session_state.nb_room = code.strip().upper()
            st.session_state.nb_name = name.strip()
            st.success(msg)
            st.balloons()
            st.page_link("pages/3_game.py", label="게임 화면으로 이동", icon="🎯", use_container_width=True)
        else:
            st.error(msg)

st.divider()
st.page_link("Home.py", label="← 시작으로", icon="🏠")
