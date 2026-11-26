import html
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import streamlit as st

import database as db
from ui import card, icon, section_title

CLINIC_TZ = ZoneInfo("America/New_York")

ART = """
<svg class="welcome-art" width="230" height="170" viewBox="0 0 230 170" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <ellipse cx="112" cy="94" rx="96" ry="66" fill="#EEF2FB"/>
  <rect x="58" y="28" width="104" height="118" rx="12" fill="#FFFFFF" stroke="#D5DEEE" stroke-width="2"/>
  <rect x="74" y="42" width="72" height="30" rx="7" fill="#EAF0FE"/>
  <path d="M110 48v18M101 57h18" stroke="#2457E6" stroke-width="5" stroke-linecap="round"/>
  <rect x="72" y="86" width="22" height="7" rx="3.5" fill="#E3E8F2"/>
  <rect x="72" y="100" width="22" height="7" rx="3.5" fill="#E3E8F2"/>
  <rect x="126" y="86" width="22" height="7" rx="3.5" fill="#E3E8F2"/>
  <rect x="126" y="100" width="22" height="7" rx="3.5" fill="#E3E8F2"/>
  <path d="M100 146v-24a10 10 0 0 1 20 0v24" fill="#EAF0FE" stroke="#D5DEEE" stroke-width="2"/>
  <line x1="40" y1="146" x2="184" y2="146" stroke="#D5DEEE" stroke-width="2" stroke-linecap="round"/>
  <circle cx="168" cy="118" r="22" fill="#2457E6"/>
  <path d="M168 108v20M158 118h20" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>
</svg>
"""


def greeting():
    hour = datetime.now(CLINIC_TZ).hour
    return "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"


@st.cache_data(ttl=60, show_spinner=False)
def upcoming_followups(limit=5):
    """Next confirmed bookings, soonest first, as plain values (cache-safe)."""
    now = datetime.now(timezone.utc)
    rows = []
    for a in db.list_items("Appointments", limit=2000):
        if str(a.get("status", "")).lower() not in ("booked", "confirmed", "scheduled"):
            continue
        try:
            when = datetime.fromisoformat(str(a.get("appointment_at")))
        except (TypeError, ValueError):
            continue
        if when.tzinfo is None or when < now:
            continue
        rows.append((when, a))
    rows.sort(key=lambda r: r[0])
    out = []
    for when, a in rows[:limit]:
        patient = db.get("Patients", a.get("patient_id")) or {}
        local = when.astimezone(CLINIC_TZ)
        out.append({"patient_id": str(a.get("patient_id") or ""), "name": str(patient.get("name") or "Unknown patient"),
                    "day": local.strftime("%d").lstrip("0"), "month": local.strftime("%b"),
                    "when": local.strftime("%A, %I:%M %p").replace(" 0", " "),
                    "reason": str(a.get("reason") or "Follow-up visit")})
    return out


with card("welcome"):
    st.markdown(
        '<div class="welcome"><div><h1>%s</h1>'
        "<p>Record a visit and ClinicAI drafts the clinical note for you to review. Patient histories and "
        "follow-ups are kept alongside, so the next visit starts with the full picture.</p>"
        '<span class="pill">%s</span></div>%s</div>' % (greeting(), datetime.now(CLINIC_TZ).strftime("%A, %B %d").replace(" 0", " "), ART),
        unsafe_allow_html=True)

st.markdown('<div class="eyebrow">Get started</div>', unsafe_allow_html=True)
FEATURES = [
    ("consult", "mic", "Record a consultation", "Capture the conversation, check the transcript and get a draft "
     "report with symptoms, medications and follow-up.", "pages/consultation.py", "Start consultation"),
    ("patients", "users", "Find a patient", "Search by full or partial name, confirm the date of birth and open "
     "the patient's chart and timeline.", "pages/patient_records.py", "Open patients"),
    ("followups", "calendar", "Manage follow-ups", "See confirmed bookings on each chart and reschedule them "
     "without leaving the patient's profile.", "pages/patient_records.py", "Find a chart"),
]
for col, (key, ic, title, body, page, cta) in zip(st.columns(3, gap="medium"), FEATURES):
    with col:
        with card("feature_" + key):
            st.markdown('<div class="feature"><div class="icon-tile">%s</div><h3>%s</h3><p>%s</p></div>'
                        % (icon(ic, 22), title, body), unsafe_allow_html=True)
            st.page_link(page, label=cta, icon=":material/arrow_forward:", icon_position="right")

st.markdown('<div style="height:1.4rem"></div>', unsafe_allow_html=True)
with card("upcoming"):
    section_title("Upcoming follow-ups", "Next five confirmed bookings")
    try:
        items = upcoming_followups()
    except Exception:
        items = None
        st.markdown('<div class="empty">Follow-ups could not be loaded. Check your AWS credentials and the '
                    'DDB_PREFIX setting, then reload the page.</div>', unsafe_allow_html=True)
    if items == []:
        st.markdown('<div class="empty">No follow-ups booked yet. Confirm one when you save a consultation '
                    'report and it will appear here.</div>', unsafe_allow_html=True)
    for i, item in enumerate(items or []):
        info, action = st.columns([6, 1.3], vertical_alignment="center")
        with info:
            st.markdown('<div class="appt-row"><div class="date-chip"><b>%s</b><span>%s</span></div>'
                        '<div class="appt-main"><b>%s</b><div>%s</div><div>%s</div></div></div>'
                        % (item["day"], item["month"], html.escape(item["name"]), item["when"],
                           html.escape(item["reason"])), unsafe_allow_html=True)
        with action:
            if st.button("Open chart", key="upcoming_%d" % i, width="stretch"):
                st.session_state["selected_patient_id"] = item["patient_id"]
                st.session_state["selected_patient_name"] = item["name"]
                st.switch_page("pages/patient_detail.py")
        if i < len(items) - 1:
            st.divider()

st.markdown('<div class="tip"><div class="tip-icon">%s</div><div>AI drafts can miss or mishear details. Read every '
            'report and correct it before you save it to the patient\'s record.</div></div>' % icon("shield", 18),
            unsafe_allow_html=True)
