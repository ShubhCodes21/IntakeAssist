"""Look and shared pieces of the Streamlit UI (Task 12): the small custom CSS, the demo
banner, status / language labels and the urgent panel. No external CSS or JS.

Text from the API (patient or bot messages) is never put into raw HTML unescaped.
"""

from __future__ import annotations

import html
from datetime import datetime, timedelta, timezone

import streamlit as st

# Shown on every page (CLAUDE.md, Task 12).
BANNER = (
    "Demo with synthetic patients only. Not a medical service. Do not enter real health "
    "information. In an emergency call 108 or 112."
)

MAX_TURNS = 8  # same as Settings.max_turns; shown as "question N of up to 8"

LANGUAGE_LABELS = {"en": "EN", "hi": "हिंदी", "hinglish": "Hinglish"}

IST = timezone(timedelta(hours=5, minutes=30))

CSS = """
.ia-banner {
  background: #FFF7E6; border: 1px solid #F0C36D; border-radius: 8px;
  padding: 0.6rem 0.9rem; margin-bottom: 1rem; color: #5C4400; font-size: 0.95rem;
}
.ia-urgent {
  background: #B42318; color: #FFFFFF; border-radius: 10px;
  padding: 1.2rem 1.4rem; margin: 0.8rem 0 1rem 0;
}
.ia-urgent .ia-urgent-text { font-size: 1.05rem; line-height: 1.5; }
.ia-urgent .ia-urgent-numbers {
  font-size: 2.6rem; font-weight: 800; letter-spacing: 0.05em; margin-top: 0.6rem;
}
[data-testid="stChatMessage"] { border-radius: 12px; padding: 0.6rem 0.8rem; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: #E6F4F1;
}
.st-key-go_chat button, .st-key-go_queue button { min-height: 4.5rem; font-size: 1.25rem; }
"""

_MD_SPECIAL = "\\`*_{}[]()#+-.!|<>~"


def md_escape(text: str) -> str:
    """Patient text shown inside Markdown (e.g. bold): escape Markdown characters."""
    return "".join("\\" + c if c in _MD_SPECIAL else c for c in text)


def setup_page() -> None:
    """Custom CSS and the demo banner; call once per run, before the page."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    st.markdown(f'<div class="ia-banner">{html.escape(BANNER)}</div>', unsafe_allow_html=True)


def language_label(language: str | None) -> str:
    return LANGUAGE_LABELS.get(language or "", "EN")


def question_counter(messages: list[dict]) -> str:
    """ "question 3 of up to 8": the number of bot questions asked so far."""
    asked = sum(1 for m in messages if m["role"] == "assistant")
    return f"question {min(max(asked, 1), MAX_TURNS)} of up to {MAX_TURNS}"


def priority_reason(item: dict, session: dict | None) -> str | None:
    return item.get("priority_reason") or (session or {}).get("priority_reason")


def case_kind(item: dict, session: dict | None) -> str:
    """urgent | priority | safety | routine, for the queue badge."""
    if item.get("pinned") or item.get("status") == "urgent":
        return "urgent"
    if priority_reason(item, session):
        return "priority"
    if session and (session.get("asked_probes") or any(f["partial"] for f in session["flags"])):
        return "safety"
    return "routine"


KIND_BADGES = {
    "urgent": ("URGENT", "red"),
    "priority": ("PRIORITY", "violet"),
    "safety": ("Safety questions asked", "orange"),
    "routine": ("Routine", "gray"),
}


def badge(kind: str) -> None:
    label, color = KIND_BADGES[kind]
    st.badge(label, color=color)


def summary_markdown(text: str) -> str:
    """The summary as Markdown with its line breaks kept: a hard break after every line
    that is not part of the field table (Markdown would join them into one paragraph)."""
    lines = text.splitlines()
    out = []
    for i, line in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        table = line.lstrip().startswith("|")
        next_is_block = nxt.lstrip().startswith(("|", "-"))
        keep = not table and line.strip() and nxt.strip() and not next_is_block
        out.append(line + ("  " if keep else ""))
    return "\n".join(out)


def local_time(iso: str) -> str:
    """ISO timestamp from the API -> "31 Dec, 14:05" in India time."""
    try:
        when = datetime.fromisoformat(iso).astimezone(IST)
    except ValueError:
        return iso
    return when.strftime("%d %b, %H:%M")


def urgent_panel(message: str) -> None:
    """Full-width red panel: the fixed emergency message (approved text, from the API)
    and 108 / 112 in large text. No other wording is added."""
    text = html.escape(message).replace("\n", "<br/>")
    st.markdown(
        '<div class="ia-urgent" role="alert">'
        f'<div class="ia-urgent-text">{text}</div>'
        '<div class="ia-urgent-numbers">108 · 112</div>'
        "</div>",
        unsafe_allow_html=True,
    )
