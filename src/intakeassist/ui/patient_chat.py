"""Page: patient chat. Every bot message shown here came back from the API, i.e.
through output_guard or the approved fixed texts."""

import streamlit as st

from intakeassist.ui import client, demo, style
from intakeassist.ui.client import DEFAULT_API_URL, ApiError

PATIENT_IDS = [None] + [f"SYN-{i:03d}" for i in range(1, 21)]

api = st.session_state.get("api_url", DEFAULT_API_URL)
owner = demo.owner_id()


def show_api_error(prefix: str, exc: ApiError) -> None:
    if exc.status == 429:  # demo limit reached: a polite message, not an error
        st.info(exc.detail)
    else:
        st.error(f"{prefix}: {exc}")


title, new_chat = st.columns([4, 1], vertical_alignment="bottom")
title.title("Patient chat")
if new_chat.button("Start a new chat", key="new_chat", width="stretch"):
    st.session_state.pop("thread_id", None)
    st.session_state.pop("prefill", None)
    st.rerun()

thread_id = st.session_state.get("thread_id")
if not thread_id:
    patient_id = st.selectbox(
        "Synthetic patient", PATIENT_IDS, format_func=lambda p: p or "(no patient id)"
    )
    prefill = st.session_state.get("prefill")
    opening = None
    if prefill:
        opening = st.text_area("Opening message (synthetic example, you can edit it)", prefill)
    label = "Start chat and send" if prefill else "Start chat"
    if st.button(label, key="start", type="primary"):
        try:
            thread_id = client.create_session(api, patient_id, owner)["thread_id"]
        except ApiError as exc:
            show_api_error("Could not start the chat", exc)
            st.stop()
        st.session_state["thread_id"] = thread_id
        st.session_state.pop("prefill", None)
        if opening and opening.strip():
            try:
                client.send_message(api, thread_id, opening.strip(), owner)
            except ApiError as exc:
                show_api_error("Message not sent", exc)
                st.stop()
        st.rerun()
    st.stop()

try:
    session = client.get_session(api, thread_id, owner)
except ApiError as exc:
    st.error(f"Could not load the chat: {exc}")
    st.stop()

status = session["status"]
open_for_messages = status == "in_progress" and not session["awaiting_review"]

chips = st.columns([1, 3, 6], vertical_alignment="center")
with chips[0]:
    st.badge(style.language_label(session["language"]), color="blue")
if open_for_messages:
    chips[1].caption(style.question_counter(session["messages"]))

messages = session["messages"]
last_bot = next((i for i in range(len(messages) - 1, -1, -1)
                 if messages[i]["role"] == "assistant"), None)  # fmt: skip
for i, turn in enumerate(messages):
    if status == "urgent" and i == last_bot:
        continue  # the fixed emergency message is shown in the red panel below
    role = "user" if turn["role"] == "patient" else "assistant"
    with st.chat_message(role):
        st.markdown(turn["text"])

if status == "urgent" and last_bot is not None:
    style.urgent_panel(messages[last_bot]["text"])

text = st.chat_input(
    "Type your message" if open_for_messages else "This chat has ended",
    disabled=not open_for_messages,
)
if text:
    try:
        client.send_message(api, thread_id, text, owner)
    except ApiError as exc:
        show_api_error("Message not sent", exc)
    else:
        st.rerun()
