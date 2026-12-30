"""Page 1: patient chat. Every bot message shown here came back from the API, i.e.
through output_guard or the approved fixed texts."""

import streamlit as st

from intakeassist.ui import client
from intakeassist.ui.client import DEFAULT_API_URL, ApiError

PATIENT_IDS = [None] + [f"SYN-{i:03d}" for i in range(1, 21)]

api = st.session_state.get("api_url", DEFAULT_API_URL)
st.title("Patient chat")

col1, col2 = st.columns([2, 1])
patient_id = col1.selectbox(
    "Synthetic patient", PATIENT_IDS, format_func=lambda p: p or "(no patient id)"
)
if col2.button("Start new intake", width="stretch"):
    try:
        st.session_state["thread_id"] = client.create_session(api, patient_id)["thread_id"]
    except ApiError as exc:
        st.error(f"Could not start the intake: {exc}")

thread_id = st.session_state.get("thread_id")
if not thread_id:
    st.stop()

try:
    session = client.get_session(api, thread_id)
except ApiError as exc:
    st.error(f"Could not load the session: {exc}")
    st.stop()

st.caption(f"Session {thread_id} · status: {session['status']}")
for turn in session["messages"]:
    role = "user" if turn["role"] == "patient" else "assistant"
    with st.chat_message(role):
        st.markdown(turn["text"])

open_for_messages = session["status"] == "in_progress" and not session["awaiting_review"]
if session["status"] == "urgent":
    st.error("Status: urgent")
text = st.chat_input("Type your message", disabled=not open_for_messages)
if text:
    try:
        client.send_message(api, thread_id, text)
    except ApiError as exc:
        st.error(f"Message not sent: {exc}")
    else:
        st.rerun()
