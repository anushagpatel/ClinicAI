"""ClinicAI look and feel: one stylesheet, a handful of icons, the sidebar and the top bar.

Pages call `page_header`, `card`, `avatar` and `icon` so every screen shares one visual language.
Colours live in .streamlit/config.toml (theme) and in TOKENS below (custom HTML).
"""
import html

import streamlit as st

TOKENS = {
    "canvas": "#F3F5F9",
    "surface": "#FFFFFF",
    "ink": "#1B2433",
    "muted": "#667085",
    "line": "#E3E7EE",
    "accent": "#2457E6",
    "accent_tint": "#EAF0FE",
    "green": "#127A4B",
    "green_tint": "#E7F6EE",
}

# Line icons (Lucide, ISC licence), drawn at 24x24 with the current text colour.
_ICON_PATHS = {
    "stethoscope": '<path d="M11 2v2"/><path d="M5 2v2"/><path d="M5 3H4a2 2 0 0 0-2 2v4a6 6 0 0 0 12 0V5a2 2 0 0 0-2-2h-1"/>'
                   '<path d="M8 15a6 6 0 0 0 12 0v-3"/><circle cx="20" cy="10" r="2"/>',
    "mic": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/>'
           '<line x1="12" x2="12" y1="19" y2="22"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
             '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "calendar": '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4"/><path d="M8 2v4"/>'
                '<path d="M3 10h18"/><path d="m9 16 2 2 4-4"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 '
              '6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
            '<path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
}


def icon(name, size=20, stroke=1.9):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
            % (size, size, stroke, _ICON_PATHS[name]))


def esc(value):
    return html.escape(str(value if value not in (None, "") else "Not recorded"))


def initials(name):
    parts = [p for p in str(name or "").replace("-", " ").split() if p[:1].isalpha()]
    return ("".join(p[0] for p in parts[:2]) or "?").upper()


def avatar(name, size="md"):
    return '<div class="avatar avatar-%s" aria-hidden="true">%s</div>' % (size, html.escape(initials(name)))


def page_header(title, subtitle=""):
    sub = '<p class="page-sub">%s</p>' % html.escape(subtitle) if subtitle else ""
    st.markdown('<div class="page-head"><h1 class="page-title">%s</h1>%s</div>' % (html.escape(title), sub),
                unsafe_allow_html=True)


def card(key):
    """A white surface. Keys must be unique on the page; the CSS hooks on the 'card_' prefix."""
    return st.container(key="card_" + key)


def section_title(text, hint=""):
    h = '<span class="section-hint">%s</span>' % html.escape(hint) if hint else ""
    st.markdown('<div class="section-title"><h3>%s</h3>%s</div>' % (html.escape(text), h), unsafe_allow_html=True)


def step(number, title, body=""):
    """Numbered heading for a real sequence (the consultation flow)."""
    b = '<p>%s</p>' % html.escape(body) if body else ""
    st.markdown('<div class="step"><span class="step-n">%d</span><div><h3>%s</h3>%s</div></div>'
                % (number, html.escape(title), b), unsafe_allow_html=True)


# ---------------------------------------------------------------------------------------------------
# Stylesheet
# ---------------------------------------------------------------------------------------------------
_CSS = """
<style>
:root {
  --canvas: %(canvas)s; --surface: %(surface)s; --ink: %(ink)s; --muted: %(muted)s; --line: %(line)s;
  --accent: %(accent)s; --accent-tint: %(accent_tint)s; --green: %(green)s; --green-tint: %(green_tint)s;
}

/* ---- frame -------------------------------------------------------------------------------- */
[data-testid="stHeader"] { background: transparent; }
[data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 1240px; padding: 1.25rem 2rem 3rem; }
h1, h2, h3, h4 { color: var(--ink); letter-spacing: -0.015em; }
[data-testid="stHeaderActionElements"] { display: none; }          /* no anchor-link icons on headings */
:focus-visible { outline: 2px solid var(--accent) !important; outline-offset: 2px; }

/* ---- sidebar ------------------------------------------------------------------------------ */
[data-testid="stSidebar"] { border-right: 1px solid var(--line); }
[data-testid="stSidebarHeader"] { padding-bottom: 0; height: 2.25rem; }
[data-testid="stSidebarUserContent"] { padding-top: 0; }
.brand { display: flex; align-items: center; gap: .8rem; padding: .25rem .25rem 1rem; }
.brand-tile { width: 44px; height: 44px; border-radius: 12px; background: var(--accent); color: #fff;
  display: grid; place-items: center; flex: none; }
.brand-name { font-weight: 650; font-size: 1.08rem; color: var(--ink); line-height: 1.2; }
.brand-sub { font-size: .84rem; color: var(--muted); }
.nav-label { font-size: .8rem; color: var(--muted); font-weight: 500; margin: .9rem 0 .3rem .6rem; }
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] { padding: .55rem .75rem; border-radius: .65rem; }
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover { background: var(--canvas); }
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p { font-size: .96rem; color: #3A4456; }
[data-testid="stSidebar"] [data-testid="stPageLink"] { margin-bottom: -.35rem; }
.sidebar-note { margin: 1.6rem .4rem 0; padding: .85rem .9rem; border-radius: .75rem; background: var(--canvas);
  color: var(--muted); font-size: .82rem; line-height: 1.45; }
.sidebar-note b { color: var(--ink); font-weight: 600; }

/* ---- top bar ------------------------------------------------------------------------------ */
.st-key-topbar { background: var(--surface); border: 1px solid var(--line); border-radius: 16px;
  padding: .55rem .6rem .55rem .7rem; margin-bottom: 1.6rem; }
.st-key-topbar [data-testid="stTextInputRootElement"] { background: var(--canvas); border-color: transparent;
  border-radius: .7rem; }
.st-key-topbar input { font-size: .95rem; }
.st-key-topbar_cta button { white-space: nowrap; }

/* ---- surfaces ----------------------------------------------------------------------------- */
[class*="st-key-card_"] { background: var(--surface); border: 1px solid var(--line); border-radius: 18px;
  padding: 1.35rem 1.5rem; box-shadow: 0 1px 2px rgba(16, 24, 40, .04); }
.page-head { margin: .2rem 0 1.25rem; }
.page-title { font-size: 1.85rem; font-weight: 700; margin: 0; padding: 0; }
.page-sub { color: var(--muted); font-size: 1.02rem; margin: .35rem 0 0; max-width: 62ch; }
.section-title { display: flex; align-items: baseline; justify-content: space-between; gap: 1rem; }
.section-title h3 { font-size: 1.08rem; font-weight: 650; margin: 0 0 .6rem; padding: 0; }
.section-hint { color: var(--muted); font-size: .85rem; }
.eyebrow { color: var(--muted); font-size: .95rem; font-weight: 500; margin: 2rem 0 .75rem; }

/* ---- home --------------------------------------------------------------------------------- */
.st-key-card_welcome { padding: 2.4rem 2.6rem; }
.welcome { display: flex; align-items: center; justify-content: space-between; gap: 2rem; }
.welcome h1 { font-size: clamp(1.8rem, 3.2vw, 2.55rem); font-weight: 700; line-height: 1.15; margin: 0; padding: 0; }
.welcome p { color: var(--muted); font-size: 1.08rem; line-height: 1.55; margin: .9rem 0 1rem; max-width: 58ch; }
.welcome-art { flex: none; }
.pill { display: inline-flex; align-items: center; gap: .45rem; padding: .3rem .8rem; border-radius: 999px;
  background: var(--accent-tint); color: var(--accent); font-size: .88rem; font-weight: 500; }
.pill::before { content: ""; width: 7px; height: 7px; border-radius: 50%%; background: currentColor; }
.icon-tile { width: 46px; height: 46px; border-radius: 12px; background: var(--accent-tint); color: var(--accent);
  display: grid; place-items: center; margin-bottom: 1.1rem; }
.feature h3 { font-size: 1.12rem; font-weight: 650; margin: 0 0 .5rem; padding: 0; }
.feature p { color: var(--muted); line-height: 1.55; margin: 0 0 .4rem; min-height: 4.7em; }
[class*="st-key-card_feature"] [data-testid="stPageLink-NavLink"] { padding-left: 0; }
[class*="st-key-card_feature"] [data-testid="stPageLink-NavLink"] p { font-weight: 600; color: var(--ink); }
[class*="st-key-card_feature"] [data-testid="stPageLink-NavLink"]:hover { background: transparent; }
[class*="st-key-card_feature"] [data-testid="stPageLink-NavLink"]:hover p { color: var(--accent); }
.tip { display: flex; align-items: center; gap: .9rem; margin-top: 1.6rem; padding: 1rem 1.25rem;
  border-radius: 14px; background: #EBEFF6; color: #3A4456; font-size: .96rem; }
.tip .tip-icon { width: 36px; height: 36px; border-radius: 50%%; background: #DCE5F7; color: var(--accent);
  display: grid; place-items: center; flex: none; }
.appt-row { display: flex; align-items: center; gap: .9rem; }
.date-chip { width: 52px; flex: none; text-align: center; border-radius: 10px; background: var(--accent-tint);
  color: var(--accent); padding: .35rem 0; line-height: 1.1; }
.date-chip b { display: block; font-size: 1.15rem; }
.date-chip span { font-size: .72rem; font-weight: 600; }
.appt-main b { color: var(--ink); font-weight: 600; }
.appt-main div { color: var(--muted); font-size: .88rem; }
.empty { color: var(--muted); font-size: .95rem; padding: .25rem 0; }

/* ---- consultation ------------------------------------------------------------------------- */
.step { display: flex; gap: .85rem; align-items: flex-start; margin-bottom: .9rem; }
.step-n { width: 30px; height: 30px; flex: none; border-radius: 50%%; background: var(--accent-tint); color: var(--accent);
  display: grid; place-items: center; font-weight: 650; font-size: .92rem; }
.step h3 { font-size: 1.08rem; font-weight: 650; margin: .15rem 0 0; padding: 0; }
.step p { color: var(--muted); font-size: .92rem; margin: .2rem 0 0; }
.context-bar { display: flex; align-items: center; gap: .7rem; padding: .65rem .9rem; margin-bottom: 1rem;
  border: 1px solid var(--line); border-radius: 12px; background: var(--surface); color: #3A4456; font-size: .94rem; }

/* ---- patients ----------------------------------------------------------------------------- */
.avatar { border-radius: 50%%; background: var(--accent-tint); color: var(--accent); font-weight: 650;
  display: grid; place-items: center; flex: none; }
.avatar-md { width: 42px; height: 42px; font-size: .95rem; }
.avatar-lg { width: 64px; height: 64px; font-size: 1.35rem; }
.person { display: flex; align-items: center; gap: .9rem; }
.person b { font-size: 1.02rem; color: var(--ink); font-weight: 600; }
.person .meta { color: var(--muted); font-size: .87rem; margin-top: .1rem; }
.chips { display: flex; flex-wrap: wrap; gap: .45rem; margin-top: .45rem; }
.chip { padding: .2rem .65rem; border-radius: 999px; background: var(--canvas); border: 1px solid var(--line);
  color: #3A4456; font-size: .84rem; }
.profile-name { font-size: 1.7rem; font-weight: 700; color: var(--ink); line-height: 1.2; }
.fields { display: grid; grid-template-columns: 1fr 1fr; gap: .95rem 1.2rem; }
.field-label { color: var(--muted); font-size: .8rem; }
.field-value { color: var(--ink); font-size: .95rem; margin-top: .1rem; overflow-wrap: break-word; }
.field-wide { grid-column: 1 / -1; }
.booking { border: 1px solid var(--line); border-radius: 12px; padding: .8rem .95rem; margin-bottom: .5rem; }
.booking-top { display: flex; align-items: center; justify-content: space-between; gap: .6rem; }
.booking-when { font-weight: 600; color: var(--ink); }
.booking-why { color: var(--muted); font-size: .88rem; margin-top: .2rem; }
.status-ok { padding: .15rem .6rem; border-radius: 999px; background: var(--green-tint); color: var(--green);
  font-size: .78rem; font-weight: 600; }

/* ---- timeline ----------------------------------------------------------------------------- */
.timeline { max-height: 60vh; overflow-y: auto; padding: .25rem .5rem 0 .2rem; }
.tl-item { position: relative; padding: 0 0 1.25rem 1.6rem; }
.tl-item::before { content: ""; position: absolute; left: 5px; top: 1.1rem; bottom: 0; width: 2px; background: var(--line); }
.tl-item:last-child::before { display: none; }
.tl-dot { position: absolute; left: 0; top: .3rem; width: 12px; height: 12px; border-radius: 50%%;
  background: var(--surface); border: 3px solid var(--accent); }
.tl-item.tl-appt .tl-dot { border-color: var(--green); }
.tl-head { display: flex; align-items: center; gap: .55rem; flex-wrap: wrap; }
.tl-date { font-weight: 600; color: var(--ink); font-size: .93rem; }
.tl-kind { font-size: .76rem; font-weight: 600; padding: .1rem .55rem; border-radius: 999px;
  background: var(--accent-tint); color: var(--accent); }
.tl-appt .tl-kind { background: var(--green-tint); color: var(--green); }
.tl-body { margin-top: .35rem; padding: .75rem .9rem; border-radius: 10px; background: var(--canvas); }
.tl-body p { margin: 0 0 .3rem; color: #3A4456; font-size: .93rem; line-height: 1.5; }
.tl-body p:last-child { margin-bottom: 0; }
.tl-body span { color: var(--muted); }

/* ---- dialogs and small screens ------------------------------------------------------------ */
[data-testid="stDialog"] [role="dialog"] { border-radius: 18px; }
@media (max-width: 900px) {
  [data-testid="stMainBlockContainer"] { padding: 1rem 1rem 2rem; }
  .welcome-art { display: none; }
  .st-key-card_welcome { padding: 1.6rem; }
  .fields { grid-template-columns: 1fr; }
  .feature p { min-height: 0; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
</style>
""" % TOKENS


def inject_css(active_nav):
    """active_nav: the url_path of the current page, highlighted in the sidebar."""
    active = """<style>
.st-key-nav-%(a)s [data-testid="stPageLink-NavLink"] { background: var(--accent-tint) !important; }
.st-key-nav-%(a)s [data-testid="stPageLink-NavLink"] p,
.st-key-nav-%(a)s [data-testid="stPageLink-NavLink"] span { color: var(--accent) !important; font-weight: 600; }
</style>""" % {"a": active_nav}
    st.markdown(_CSS + active, unsafe_allow_html=True)


# ---------------------------------------------------------------------------------------------------
# Chrome
# ---------------------------------------------------------------------------------------------------
NAV = [
    ("home", "pages/home.py", "Home", ":material/home:"),
    ("consultation", "pages/consultation.py", "Consultation", ":material/mic:"),
    ("patient-records", "pages/patient_records.py", "Patients", ":material/group:"),
]


def _nav_link(slug, page, label, icon_name):
    with st.container(key="nav-" + slug):
        st.page_link(page, label=label, icon=icon_name, width="stretch")


def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="brand"><div class="brand-tile">%s</div><div><div class="brand-name">ClinicAI</div>'
                    '<div class="brand-sub">Doctor workspace</div></div></div>' % icon("stethoscope", 22),
                    unsafe_allow_html=True)
        st.markdown('<div class="nav-label">Workspace</div>', unsafe_allow_html=True)
        for slug, page, label, ic in NAV:
            _nav_link(slug, page, label, ic)
        name = st.session_state.get("selected_patient_name")
        if st.session_state.get("selected_patient_id"):
            st.markdown('<div class="nav-label">Open chart</div>', unsafe_allow_html=True)
            _nav_link("patient-profile", "pages/patient_detail.py", name or "Current patient", ":material/person:")
        st.markdown('<div class="sidebar-note"></b> AI-drafted notes need a clinician\'s '
                    'review before they are saved.</div>', unsafe_allow_html=True)


def _queue_search():
    query = (st.session_state.get("topbar_search") or "").strip()
    if query:
        st.session_state["pending_search"] = query
    st.session_state["topbar_search"] = ""


def render_topbar(current):
    with st.container(key="topbar", horizontal=True, vertical_alignment="center", wrap=False):
        st.text_input("Search patients", key="topbar_search", placeholder="Search patients by name and press Enter",
                      label_visibility="collapsed", icon=":material/search:", on_change=_queue_search)
        with st.container(key="topbar_cta", width="content"):
            if current != "consultation":
                if st.button("New consultation", type="primary", icon=":material/mic:"):
                    st.switch_page("pages/consultation.py")
    if st.session_state.get("pending_search") and current != "patient-records":
        st.switch_page("pages/patient_records.py")
