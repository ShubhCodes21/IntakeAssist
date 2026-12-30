"""Page 2: doctor queue (urgent pinned first) and summary review."""

import streamlit as st

from intakeassist.ui import client
from intakeassist.ui.client import DEFAULT_API_URL, ApiError

api = st.session_state.get("api_url", DEFAULT_API_URL)
st.title("Doctor queue")
st.button("Refresh")

try:
    queue = client.get_queue(api)
except ApiError as exc:
    st.error(f"Could not load the queue: {exc}")
    st.stop()

if not queue:
    st.info("The queue is empty.")
    st.stop()

st.dataframe(
    [
        {
            "": "📌 URGENT" if q["pinned"] else "",
            "patient": q["patient_id"] or "-",
            "status": q["status"],
            "started": q["created_at"][:16].replace("T", " "),
            "session": q["thread_id"],
        }
        for q in queue
    ],
    hide_index=True,
    width="stretch",
)


def label(q: dict) -> str:
    pin = "📌 " if q["pinned"] else ""
    return f"{pin}{q['patient_id'] or 'no id'} · {q['status']} · {q['thread_id'][:8]}"


selected = st.selectbox("Open a case", queue, format_func=label)
try:
    session = client.get_session(api, selected["thread_id"])
except ApiError as exc:
    st.error(f"Could not load the case: {exc}")
    st.stop()

st.subheader(f"Case {selected['thread_id'][:8]} · {session['status']}")

full = [f for f in session["flags"] if not f["partial"]]
partial = [f for f in session["flags"] if f["partial"]]
for f in full:
    st.error(
        f'Red flag {f["rule_id"]}: {f["rule_name"]} ("{f["matched_phrase"]}", turn {f["turn"]})'
    )
for f in partial:
    st.warning(f'Partial match {f["rule_id"]}: {f["rule_name"]} ("{f["matched_phrase"]}")')

with st.expander("Conversation", expanded=session["status"] == "urgent"):
    for turn in session["messages"]:
        who = "Patient" if turn["role"] == "patient" else "Assistant"
        st.markdown(f"**{who}:** {turn['text']}")

with st.expander("Extracted history"):
    st.json(session["patient_history"])

if session["awaiting_review"]:
    edited = st.text_area(
        "Draft summary (edit, then approve)", session["draft_summary"] or "", height=420
    )
    if st.button("Approve", type="primary"):
        try:
            result = client.review(api, selected["thread_id"], edited)
        except ApiError as exc:
            st.error(f"Not saved: {exc}")
        else:
            st.success(f"Saved. Status: {result['status']}")
            if result["summary_diff"]:
                st.code(result["summary_diff"], language="diff")
elif session["final_summary"]:
    st.text_area("Final summary", session["final_summary"], height=420, disabled=True)
    if session["summary_diff"]:
        st.code(session["summary_diff"], language="diff")
