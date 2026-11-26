import html
from datetime import datetime

import streamlit as st

import database as db
from ui import avatar, card, esc, page_header, section_title


def fmt(d):
    try:
        return datetime.fromisoformat(str(d).replace("Z", "+00:00")).strftime("%b %d, %Y")
    except (ValueError, TypeError):
        return "Date not recorded"


def timeline(patient_id):
    data = db.records_for_patient(patient_id)
    events = []
    for c in data.get("Consultations", []):
        ex = c.get("extracted") or {}
        if not isinstance(ex, dict):
            ex = {}
        symptoms = ex.get("symptoms") or []
        if isinstance(symptoms, list):
            symptoms = ", ".join(str(v) for v in symptoms)
        events.append((str(c.get("created_at") or ""), "Consultation", ex.get("summary") or symptoms or "Clinical note saved"))
    for a in data.get("Appointments", []):
        events.append((str(a.get("appointment_at") or a.get("created_at") or ""),
                       "Appointment " + str(a.get("status") or "recorded").lower(), a.get("reason") or "Follow-up visit"))
    events.sort(key=lambda x: x[0], reverse=True)
    if not events:
        st.markdown('<div class="empty">No consultations or appointments recorded for this patient yet.</div>',
                    unsafe_allow_html=True)
        return
    st.markdown('<div class="timeline">' + "".join(
        '<div class="tl-item%s"><span class="tl-dot"></span><div class="tl-head"><span class="tl-date">%s</span>'
        '<span class="tl-kind">%s</span></div><div class="tl-body"><p>%s</p></div></div>'
        % (" tl-appt" if kind.startswith("Appointment") else "", esc(fmt(dt)), esc(kind), esc(desc))
        for dt, kind, desc in events) + "</div>", unsafe_allow_html=True)


def run_search(query):
    try:
        st.session_state["patient_matches"] = db.search_patients_by_name(query)
        st.session_state["patient_searched"] = True
        st.session_state["patient_query_done"] = query
    except Exception as exc:
        st.error(f"Search failed: {exc}")


page_header("Patients", "Search by full or partial name. Check the date of birth before you open a chart.")

pending = st.session_state.pop("pending_search", None)
if pending:
    st.session_state["records_query"] = pending

with card("search"):
    with st.form("patient_search", border=False):
        left, right = st.columns([5, 1], vertical_alignment="bottom")
        with left:
            name = st.text_input("Patient name", key="records_query", placeholder="For example Emily, Carter or Emi",
                                 icon=":material/search:")
        with right:
            search = st.form_submit_button("Search", type="primary", width="stretch")

if search or pending:
    run_search(name)

if st.session_state.get("patient_searched"):
    matches = st.session_state.get("patient_matches", [])
    query = st.session_state.get("patient_query_done", "")
    st.markdown('<div class="eyebrow">%d %s%s</div>' % (
        len(matches), "patient" if len(matches) == 1 else "patients",
        ' matching "%s"' % html.escape(query) if query else ""), unsafe_allow_html=True)
    if not matches:
        with card("no_results"):
            st.markdown('<div class="empty">No patients match that name. Try fewer letters, or record a consultation '
                        'to create the patient.</div>', unsafe_allow_html=True)
    for i, patient in enumerate(matches):
        with card("result_%d" % i):
            info, action = st.columns([5, 1.2], vertical_alignment="center")
            with info:
                st.markdown('<div class="person">%s<div><b>%s</b><div class="meta">Born %s&nbsp;&nbsp;|&nbsp;&nbsp;ID %s</div></div></div>'
                            % (avatar(patient.get("name")), esc(patient.get("name") or "Patient"),
                               esc(fmt(patient.get("dob")) if patient.get("dob") else "date not recorded"),
                               esc(patient["patient_id"])), unsafe_allow_html=True)
            with action:
                if st.button("Open chart", key=f"open_{patient['patient_id']}", type="primary", width="stretch"):
                    st.session_state["selected_patient_id"] = patient["patient_id"]
                    st.session_state["selected_patient_name"] = patient.get("name") or ""
                    st.switch_page("pages/patient_detail.py")
    if len(matches) == 1:
        with card("timeline"):
            section_title("Clinical timeline", "Most recent first")
            try:
                timeline(matches[0]["patient_id"])
            except Exception as exc:
                st.warning(f"Timeline unavailable: {exc}")
    elif len(matches) > 1:
        st.caption("Open a chart to see that patient's clinical timeline.")
else:
    with card("search_hint"):
        st.markdown('<div class="empty">Search for a patient to see their chart. New patients are created when you '
                    'save a consultation report.</div>', unsafe_allow_html=True)
