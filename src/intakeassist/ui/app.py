"""Streamlit entry point: landing page, patient chat, doctor queue + review.

Run (with the API already running on port 8001):
    uv run streamlit run src/intakeassist/ui/app.py
(port 8502, localhost-only and the theme come from .streamlit/config.toml)
"""

import streamlit as st

from intakeassist.config import get_settings
from intakeassist.ui import demo, style
from intakeassist.ui.client import DEFAULT_API_URL

settings = get_settings()
st.set_page_config(page_title="IntakeAssist (demo)", layout="wide")
if settings.demo_mode:
    st.set_option("client.showErrorDetails", False)  # no tracebacks for visitors
style.setup_page()  # custom CSS + the demo banner, on every page
demo.refuse_if_misconfigured(settings)  # fail closed
demo.gate(settings)  # access code (demo mode only)

if settings.demo_mode:
    # Fixed: a visitor must not point the server's HTTP client anywhere else.
    st.session_state["api_url"] = DEFAULT_API_URL
else:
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
