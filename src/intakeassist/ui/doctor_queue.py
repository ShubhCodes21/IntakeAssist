"""Page: doctor queue (cards, urgent pinned first) and the summary review."""

import streamlit as st

from intakeassist.ui import client, demo, style
from intakeassist.ui.client import DEFAULT_API_URL, ApiError

MAX_CARDS = 40

api = st.session_state.get("api_url", DEFAULT_API_URL)
owner = demo.owner_id()


def flags_and_conversation(session: dict) -> None:
    for f in session["flags"]:
        where = f'"{f["matched_phrase"]}", turn {f["turn"]}'
        if f["partial"]:
            st.warning(f"Partial match {f['rule_id']}: {f['rule_name']} ({where})")
        else:
            st.error(f"Red flag {f['rule_id']}: {f['rule_name']} ({where})")
    with st.expander("Conversation", expanded=session["status"] == "urgent"):
        for turn in session["messages"]:
            with st.chat_message("user" if turn["role"] == "patient" else "assistant"):
                st.markdown(turn["text"])
    with st.expander("Extracted history"):
        st.json(session["patient_history"])


def review_view(thread_id: str) -> None:
    if st.button("← Back to queue", key="back"):
        st.session_state.pop("case", None)
        st.rerun()
    example = st.session_state.get("case_example", False)
    try:
        session = client.get_session(api, thread_id, owner)
    except ApiError as exc:
        st.error(f"Could not load the case: {exc}")
        return
    head = st.columns([3, 1], vertical_alignment="center")
    head[0].subheader(f"Case {thread_id[:8]} · {session['patient_id'] or 'no id'}")
    with head[1]:
        style.badge(style.case_kind({"status": session["status"]}, session))
    reason = style.priority_reason({}, session)
    if reason and session["status"] != "urgent":
        st.markdown(f"**Priority for the doctor:** {style.md_escape(reason)}")
    flags_and_conversation(session)

    left, right = st.columns(2)
    if session["awaiting_review"]:
        draft = session["draft_summary"] or ""
        with left:
            st.markdown("**Draft summary**")
            st.markdown(style.summary_markdown(draft))
        with right:
            if example:
                st.caption("Example case: read-only.")
            edited = st.text_area("Edit, then approve", draft, height=520, disabled=example)
            if st.button("Approve", key="approve", type="primary", disabled=example):
                try:
                    result = client.review(api, thread_id, edited, owner)
                except ApiError as exc:
                    st.error(f"Not saved: {exc}")
                else:
                    st.success(f"Saved. Status: {result['status']}")
                    st.markdown("**Changes from the draft**")
                    st.code(
                        result["summary_diff"] or "(no changes)", language="diff", wrap_lines=True
                    )
    elif session["final_summary"]:
        with left:
            st.markdown("**Final summary**")
            st.markdown(style.summary_markdown(session["final_summary"]))
        with right:
            st.markdown("**Changes from the draft**")
            st.code(session["summary_diff"] or "(no changes)", language="diff", wrap_lines=True)


def queue_view() -> None:
    top = st.columns([4, 1])
    top[1].button("Refresh", key="refresh", width="stretch")
    try:
        queue = client.get_queue(api, owner)
    except ApiError as exc:
        st.error(f"Could not load the queue: {exc}")
        return
    if not queue:
        st.info("The queue is empty.")
        return
    for item in queue[:MAX_CARDS]:
        try:
            session = client.get_session(api, item["thread_id"], owner)
        except ApiError:
            session = None
        history = (session or {}).get("patient_history") or {}
        with st.container(border=True):
            cols = st.columns([1.4, 4, 1, 1], vertical_alignment="center")
            kind = style.case_kind(item, session)
            with cols[0]:
                style.badge(kind)
                st.caption(style.local_time(item["created_at"]))
            complaint = history.get("chief_complaint") or "No complaint recorded yet"
            cols[1].markdown(f"**{style.md_escape(complaint)}**")
            age = history.get("age")
            example = " · example" if item.get("is_example") else ""
            cols[1].caption(
                f"Age {age if age is not None else '-'} · {item['patient_id'] or 'no id'} · "
                f"{item['status'].replace('_', ' ')}{example}"
            )
            if kind == "priority":
                cols[1].markdown(
                    f"**Priority:** {style.md_escape(style.priority_reason(item, session))}"
                )
            with cols[2]:
                st.badge(style.language_label((session or {}).get("language")), color="blue")
            if cols[3].button("Open", key=f"open-{item['thread_id']}", width="stretch"):
                st.session_state["case"] = item["thread_id"]
                st.session_state["case_example"] = bool(item.get("is_example"))
                st.rerun()


st.title("Doctor queue")
case = st.session_state.get("case")
if case:
    review_view(case)
else:
    queue_view()
