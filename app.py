"""DBA deployment smoke-test. No participant data is collected."""
import streamlit as st

st.set_page_config(page_title="DBA Research Lab", page_icon="🎲", layout="centered")
st.title("DBA Research Lab")
st.markdown("**City University of Macau · Dissertation prototype**")
language = st.radio("Language / 语言", ["English", "简体中文"], horizontal=True)
if language == "English":
    st.info("Development preview only. Participant recruitment and data collection are disabled.")
    st.subheader("Deployment check")
    st.success("The independent DBA application is running.")
    st.write("Research materials, experimental conditions and survey integration will be added after the study design and permissions are finalized.")
else:
    st.info("仅供开发测试，暂未开放参与者招募或数据收集。")
    st.subheader("部署检查")
    st.success("独立 DBA 应用已成功运行。")
    st.write("研究设计及所需权限确定后，再加入实验材料、实验条件与问卷平台对接。")
