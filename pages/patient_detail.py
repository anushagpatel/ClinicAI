import html
from datetime import date,datetime
from zoneinfo import ZoneInfo
import streamlit as st
import database as db
from ui import avatar, card, page_header, section_title

def readable(value):
    if value is None or value=="" or value==[] or value=={}: return "Not recorded"
    if isinstance(value,dict): return "; ".join(f"{k.replace('_',' ').title()}: {readable(v)}" for k,v in value.items())
    if isinstance(value,list): return "; ".join(readable(v) for v in value)
    return str(value)
def esc(v): return html.escape(readable(v))
def pretty_date(v):
    try: return date.fromisoformat(str(v)[:10]).strftime("%b %d, %Y")
    except (ValueError,TypeError): return readable(v)
def local_time(v):
    try: return datetime.fromisoformat(str(v).replace("Z","+00:00")).astimezone(ZoneInfo("America/New_York")).strftime("%I:%M %p").lstrip("0")
    except (ValueError,TypeError): return "Not recorded"

patient_id=st.session_state.get("selected_patient_id")
if not patient_id:
    page_header("Patient chart", "No chart is open.")
    with card("no_patient"):
        st.markdown('<div class="empty">Search for a patient and open their chart to see details, follow-ups and the clinical timeline.</div>',unsafe_allow_html=True)
        if st.button("Find a patient",type="primary",icon=":material/search:"): st.switch_page("pages/patient_records.py")
    st.stop()
try:
    patient=db.get("Patients",patient_id)
    if not patient: raise ValueError("Patient record not found")
    records=db.records_for_patient(patient_id)
    st.session_state["selected_patient_name"]=patient.get("name") or ""
except Exception as exc:
    st.error(f"Unable to load patient: {exc}"); st.stop()

@st.dialog("Edit Patient Information",width="large")
def edit_patient():
    with st.form("edit_profile"):
        a,b=st.columns(2)
        with a:
            name=st.text_input("Full name",value=patient.get("name") or "")
            dob=st.text_input("Date of birth (YYYY-MM-DD)",value=patient.get("dob") or "")
            age=st.number_input("Age",0,120,int(patient.get("age") or 0))
            phone=st.text_input("Phone",value=patient.get("phone") or "")
            insurer=st.text_input("Insurance",value=patient.get("insurance_company") or "")
        with b:
            email=st.text_input("Email",value=patient.get("email") or "")
            member=st.text_input("Insurance member ID",value=patient.get("insurance_member_id") or "")
            address=st.text_input("Address",value=patient.get("address") or "")
            allergies=st.text_area("Allergies",value=readable(patient.get("allergies")) if patient.get("allergies") else "")
            history=st.text_area("Medical history",value=readable(patient.get("medical_history")) if patient.get("medical_history") else "")
        save=st.form_submit_button("Save Changes",type="primary")
    if save:
        try:
            if not name.strip(): raise ValueError("Name required")
            if dob.strip(): date.fromisoformat(dob.strip())
            db.update_patient(patient_id,name.strip(),int(age))
            db.update_patient_details(patient_id,dob=dob.strip(),phone=phone,email=email,insurance_company=insurer,insurance_member_id=member,address=address,allergies=allergies,medical_history=history)
            st.rerun()
        except Exception as exc: st.error(f"Unable to save: {exc}")

@st.dialog("Edit Follow-up Appointment")
def edit_appointment(appointment):
    try: current=datetime.fromisoformat(appointment["appointment_at"]).astimezone(ZoneInfo("America/New_York"))
    except Exception: st.error("Invalid appointment date"); return
    with st.form("appointment_edit_form"):
        day=st.date_input("Appointment date",value=current.date())
        time=st.text_input("Time (12-hour)",value=current.strftime("%I:%M %p").lstrip("0"))
        reason=st.text_input("Reason",value=appointment.get("reason") or "Follow-up")
        submit=st.form_submit_button("Save Appointment",type="primary")
    if submit:
        try:
            from shared import parse_appointment_time
            new_dt=parse_appointment_time(day.isoformat(),time).replace(tzinfo=ZoneInfo("America/New_York"))
            db.reschedule_appointment(appointment["appointment_id"],patient_id,new_dt.isoformat(),reason.strip())
            st.rerun()
        except Exception as exc: st.error(f"Unable to reschedule: {exc}")

def age_text(p):
    a=p.get("age")
    return f"{int(a)} years" if a not in (None,"") else "Age not recorded"

with card("profile_head"):
    head,edit,back=st.columns([5,1,1],vertical_alignment="center")
    with head:
        chips=[f"Born {pretty_date(patient.get('dob'))}" if patient.get("dob") else "Date of birth not recorded",age_text(patient),f"ID {patient_id}"]
        st.markdown('<div class="person">'+avatar(patient.get("name"),"lg")+'<div><div class="profile-name">'+esc(patient.get("name") or "Patient")+'</div><div class="chips">'+"".join(f'<span class="chip">{html.escape(c)}</span>' for c in chips)+'</div></div></div>',unsafe_allow_html=True)
    with edit:
        if st.button("Edit details",type="primary",icon=":material/edit:",width="stretch"): edit_patient()
    with back:
        if st.button("Back to search",icon=":material/arrow_back:",width="stretch"): st.switch_page("pages/patient_records.py")

left,right=st.columns([1.05,1.8],gap="medium")
with left:
    with card("details"):
        section_title("Patient details")
        fields=[("Phone","phone",False),("Member ID","insurance_member_id",False),("Insurance","insurance_company",True),("Email","email",True),("Address","address",True),("Allergies","allergies",True),("Medical history","medical_history",True)]
        st.markdown('<div class="fields">'+"".join(f'<div class="{"field-wide" if wide else ""}"><div class="field-label">{esc(label)}</div><div class="field-value">{esc(patient.get(key))}</div></div>' for label,key,wide in fields)+'</div>',unsafe_allow_html=True)
    with card("followups"):
        section_title("Follow-up appointments")
        appts=[a for a in records.get("Appointments",[]) if str(a.get("status","")).lower() in ("booked","confirmed","scheduled")]
        if not appts: st.markdown('<div class="empty">No confirmed follow-up yet. Book one when you save a consultation report.</div>',unsafe_allow_html=True)
        for a in appts:
            st.markdown(f'<div class="booking"><div class="booking-top"><span class="booking-when">{esc(pretty_date(a.get("appointment_at")))}, {esc(local_time(a.get("appointment_at")))}</span><span class="status-ok">Scheduled</span></div><div class="booking-why">{esc(a.get("reason"))}</div></div>',unsafe_allow_html=True)
            if st.button("Reschedule",key="edit_"+str(a.get("appointment_id")),type="tertiary",icon=":material/event:"): edit_appointment(a)
with right:
    with card("timeline"):
        section_title("Clinical timeline","Most recent first")
        events=[]
        for c in records.get("Consultations",[]):
            ex=c.get("extracted") or {}
            if not isinstance(ex,dict): ex={}
            symptoms=ex.get("symptoms") or []
            meds=ex.get("medications") or []
            if isinstance(symptoms,list): symptoms=", ".join(str(x) for x in symptoms)
            events.append((str(c.get("created_at") or ""),"Consultation",ex.get("summary") or symptoms or "Clinical report saved",symptoms,meds))
        for a in records.get("Appointments",[]):
            events.append((str(a.get("appointment_at") or a.get("created_at") or ""),"Appointment "+str(a.get("status") or "recorded").lower(),a.get("reason") or "Follow-up", "", []))
        events.sort(key=lambda x:x[0],reverse=True)
        if not events: st.markdown('<div class="empty">No consultations or appointments recorded yet.</div>',unsafe_allow_html=True)
        else:
            html_events=[]
            for dt,kind,summary,symptoms,meds in events:
                medication_text="; ".join(readable(m) for m in meds) if isinstance(meds,list) else readable(meds)
                extra=(f"<p><span>Symptoms:</span> {esc(symptoms)}</p>" if symptoms else "")+(f"<p><span>Medications discussed:</span> {esc(medication_text)}</p>" if meds else "")
                cls=" tl-appt" if kind.startswith("Appointment") else ""
                html_events.append(f'<div class="tl-item{cls}"><span class="tl-dot"></span><div class="tl-head"><span class="tl-date">{esc(pretty_date(dt))}</span><span class="tl-kind">{esc(kind)}</span></div><div class="tl-body"><p>{esc(summary)}</p>{extra}</div></div>')
            st.markdown('<div class="timeline">'+''.join(html_events)+'</div>',unsafe_allow_html=True)
        st.caption("Structured consultation events only. Raw audio transcripts are not shown.")
