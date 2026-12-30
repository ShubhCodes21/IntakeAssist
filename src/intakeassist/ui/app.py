"""Streamlit entry point: two pages, patient chat and doctor queue + review.

Run (with the API already running on port 8001):
    uv run streamlit run src/intakeassist/ui/app.py
(port 8502 and localhost-only come from .streamlit/config.toml)
"""

import streamlit as st

from intakeassist.ui.client import DEFAULT_API_URL

st.set_page_config(page_title="IntakeAssist (demo)", layout="wide")

with st.sidebar:
    st.session_state.setdefault("api_url", DEFAULT_API_URL)
    st.text_input("API URL", key="api_url")
    st.caption("Demo with synthetic patients only. Not for diagnosis.")

page = st.navigation(
    [
        st.Page("patient_chat.py", title="Patient chat", default=True),
        st.Page("doctor_queue.py", title="Doctor queue + review"),
    ]
)
page.run()
