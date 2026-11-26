"""ClinicAI multipage portal."""
import streamlit as st

st.set_page_config(page_title="ClinicAI | Doctor Workspace", page_icon="🩺", layout="wide",
                   initial_sidebar_state="expanded")

from ui import inject_css, render_sidebar, render_topbar  # noqa: E402

pg = st.navigation([
    st.Page("pages/home.py", title="Home", icon=":material/home:", url_path="home", default=True),
    st.Page("pages/consultation.py", title="Consultation", icon=":material/mic:", url_path="consultation"),
    st.Page("pages/patient_records.py", title="Patients", icon=":material/group:", url_path="patient-records"),
    st.Page("pages/patient_detail.py", title="Patient Profile", icon=":material/person:", url_path="patient-profile"),
], position="hidden")

current = pg.url_path or "home"
inject_css(current)
render_sidebar()
render_topbar(current)
pg.run()
