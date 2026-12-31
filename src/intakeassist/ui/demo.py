"""Public demo pieces of the UI (Task 13): fail-closed config check, access-code gate,
and a random owner id per browser session (visitor isolation)."""

from __future__ import annotations

import hmac
import uuid

import streamlit as st

from intakeassist.config import Settings, demo_problems

MAX_TRIES = 5


def refuse_if_misconfigured(settings: Settings) -> None:
    """Demo mode without an access code (or similar): show nothing but an error."""
    if demo_problems(settings):
        st.error("This demo is not configured correctly and cannot start.")
        st.stop()


def owner_id() -> str:
    """This browser session's random owner id (new tab = new visitor)."""
    if "owner_id" not in st.session_state:
        st.session_state["owner_id"] = uuid.uuid4().hex
    return st.session_state["owner_id"]


def code_matches(entered: str, expected: str) -> bool:
    return bool(expected) and hmac.compare_digest(entered.encode(), expected.encode())


def gate(settings: Settings) -> None:
    """Demo mode: ask for the access code before any page. 5 wrong tries lock this
    browser session. Returns only when the visitor may continue."""
    if not settings.demo_mode or st.session_state.get("access_ok"):
        return
    tries = st.session_state.get("access_tries", 0)
    if tries >= MAX_TRIES:
        st.error("Too many wrong codes. This session is locked.")
        st.stop()
    st.subheader("Access code")
    st.caption("This demo is shared with invited visitors only.")
    with st.form("access"):
        entered = st.text_input("Access code", type="password")
        submitted = st.form_submit_button("Enter")
    if submitted:
        if code_matches(entered, settings.demo_access_code):
            st.session_state["access_ok"] = True
            st.rerun()
        st.session_state["access_tries"] = tries + 1
        left = MAX_TRIES - tries - 1
        if left == 0:
            st.rerun()  # hide the form now: the next run shows only "locked"
        st.error(f"Wrong code. {left} tries left.")
    st.stop()
