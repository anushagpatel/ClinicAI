import asyncio
import html

import streamlit as st

from shared import display_consultation_report, transcribe_audio, build_graph
from ui import card, page_header, step

if st.session_state.pop("report_save_message", None):
    st.toast("Patient record saved. Open Patients to see it.", icon=":material/check_circle:")

page_header("Voice consultation", "Record the visit, check the transcript, then generate a draft report to review.")

patient_name = st.session_state.get("selected_patient_name")
if st.session_state.get("selected_patient_id"):
    bar, clear = st.columns([6, 1.2], vertical_alignment="center")
    with bar:
        st.markdown('<div class="context-bar">The report will be added to <b>&nbsp;%s</b>\'s chart.</div>'
                    % html.escape(patient_name or "the open patient"), unsafe_allow_html=True)
    with clear:
        if st.button("New patient instead", type="tertiary", width="stretch"):
            st.session_state.pop("selected_patient_id", None)
            st.session_state.pop("selected_patient_name", None)
            st.rerun()

left, right = st.columns([1, 1.45], gap="medium")
with left:
    with card("record"):
        step(1, "Record the conversation", "Use your microphone. Recording stays in this session until you transcribe it.")
        audio = st.audio_input("Microphone", key="consultation_audio", label_visibility="collapsed")
        if st.button("Transcribe audio", type="primary", icon=":material/graphic_eq:", disabled=audio is None,
                     width="stretch"):
            try:
                with st.spinner("Transcribing..."):
                    text = transcribe_audio(audio.getvalue(), "wav")
                st.session_state["transcript"] = text
                st.session_state["pending_report"] = None
                st.rerun()
            except Exception as exc:
                st.error(f"Transcription failed: {exc}")

with right:
    with card("transcript"):
        step(2, "Check the transcript", "Fix names, doses or dates, then generate. The draft report opens for your review before anything is saved.")
        transcript = st.text_area("Transcript", key="transcript", height=300, label_visibility="collapsed",
                                  placeholder="The transcript appears here after you transcribe the recording.")
        if st.button("Generate report", type="primary", icon=":material/auto_awesome:",
                     disabled=not transcript.strip(), width="stretch"):
            try:
                with st.spinner("Generating report..."):
                    result = asyncio.run(build_graph().ainvoke(
                        {"transcript": transcript, "patient_id": st.session_state.get("selected_patient_id", "")}))
                if not result.get("extraction"):
                    raise ValueError("No report data generated")
                st.session_state["pending_report"] = result
                st.session_state["pending_patient_id"] = st.session_state.get("selected_patient_id", "")
                st.rerun()
            except Exception as exc:
                st.error(f"Unable to generate report: {exc}")

if st.session_state.get("pending_report"):
    display_consultation_report()
