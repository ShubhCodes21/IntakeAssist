"""Landing page: what this is, the two main pages, and synthetic scenarios to try."""

import streamlit as st

ABOUT = (
    "IntakeAssist takes a patient's history before a general OPD consultation, in "
    "English, Hindi or Hinglish. It asks a few short questions, and it stops at once "
    "with a fixed emergency message when a red-flag rule fires. Otherwise it hands a "
    "structured summary to the doctor, who edits and approves it. The bot never "
    "diagnoses, suggests medicines or gives doses. Its red-flag phrase rules were "
    "reviewed by a practising physician; an additional AI check that can only escalate "
    "has not been reviewed yet."
)
# Keep the last sentence in sync with the physician's review of the second-layer check
# (eval/holdout/for_physician.md): update it when she has reviewed the descriptions.

# Synthetic opening messages; a scenario only pre-fills the chat, nothing is sent yet.
SCENARIOS = [
    ("English · knee pain (70 y)",
     "I'm 70 and my right knee has been hurting for two weeks, it gets worse on the stairs."),
    ("Hindi · cough", "तीन दिन से खांसी है और गले में खराश है।"),
    ("Hinglish · fever", "Mujhe 2 din se bukhar hai aur badan dard ho raha hai"),
    ("Hinglish · chest pain", "Kal se seene me halka dard hai"),
]  # fmt: skip

st.title("IntakeAssist")
st.write(ABOUT)

left, right = st.columns(2)
if left.button("Patient chat", key="go_chat", type="primary", width="stretch"):
    st.switch_page("patient_chat.py")
if right.button("Doctor queue", key="go_queue", width="stretch"):
    st.switch_page("doctor_queue.py")

st.subheader("Try a scenario")
for col, (i, (label, text)) in zip(st.columns(len(SCENARIOS)), enumerate(SCENARIOS), strict=True):
    with col.container(border=True):
        st.markdown(f"**{label}**")
        st.caption(text)
        if st.button("Use this message", key=f"scenario-{i}", width="stretch"):
            st.session_state.pop("thread_id", None)
            st.session_state["prefill"] = text
            st.switch_page("patient_chat.py")
