import streamlit as st
import requests

st.title("🧠 AI Skill Gap Analyzer")

if st.button("Check Backend Status"):
    try:
        response = requests.get("http://127.0.0.1:8000/health")
        st.success("Backend connected successfully!")
        st.json(response.json())
    except:
        st.error("Backend not reachable")