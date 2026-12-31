"""Streamlit entry point: landing page, patient chat, doctor queue + review.

Run (with the API already running on port 8001):
    uv run streamlit run src/intakeassist/ui/app.py
(port 8502, localhost-only and the theme come from .streamlit/config.toml)
"""

import streamlit as st

from intakeassist.ui import style
from intakeassist.ui.client import DEFAULT_API_URL

st.set_page_config(page_title="IntakeAssist (demo)", layout="wide")
style.setup_page()  # custom CSS + the demo banner, on every page

with st.sidebar:
    st.session_state.setdefault("api_url", DEFAULT_API_URL)
    st.text_input("API URL", key="api_url")

page = st.navigation(
    [
        st.Page("home.py", title="Home", default=True),
        st.Page("patient_chat.py", title="Patient chat"),
        st.Page("doctor_queue.py", title="Doctor queue"),
    ]
)
page.run()
