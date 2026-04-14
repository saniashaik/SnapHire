"""
SnapHire — Streamlit Entry Point (Frontend Only, No Database)
"""

import streamlit as st

st.set_page_config(
    page_title="SnapHire",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state defaults ────────────────────────────────────
for key, default in [
    ("user", None),
    ("view_photographer_id", None),
    ("book_photographer_id", None),
    ("booking_service_name", None),
]:
    if key not in st.session_state:
        st.session_state[key] = default


def _sidebar_user_info():
    user = st.session_state.user
    with st.sidebar:
        st.markdown("### 📸 SnapHire")
        st.divider()
        st.markdown(f"**{user['name']}**")
        st.caption(f"Role: {user['role'].title()} · {user['email']}")
        st.divider()
        if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


def build_navigation():
    if not st.session_state.user:
        return st.navigation(
            [st.Page("pages/login.py", title="Login / Sign Up", icon="🔐", default=True)],
            position="hidden",
        )

    _sidebar_user_info()
    role = st.session_state.user["role"]

    if role == "customer":
        pages = [
            st.Page("pages/c_dashboard.py",            title="Dashboard",            icon="🏠", default=True),
            st.Page("pages/c_browse.py",               title="Browse Photographers", icon="🔍"),
            st.Page("pages/c_photographer_profile.py", title="Photographer Profile",  icon="👤"),
            st.Page("pages/c_book.py",                 title="Book a Session",        icon="📅"),
            st.Page("pages/c_my_bookings.py",          title="My Bookings",           icon="📋"),
            st.Page("pages/settings.py",               title="Settings",              icon="⚙️"),
        ]
    else:
        pages = [
            st.Page("pages/p_dashboard.py", title="Dashboard",  icon="🏠", default=True),
            st.Page("pages/p_profile.py",   title="My Profile", icon="👤"),
            st.Page("pages/p_services.py",  title="Services",   icon="📋"),
            st.Page("pages/p_bookings.py",  title="Bookings",   icon="📅"),
            st.Page("pages/p_earnings.py",  title="Earnings",   icon="💰"),
            st.Page("pages/settings.py",    title="Settings",   icon="⚙️"),
        ]

    return st.navigation(pages)


pg = build_navigation()
pg.run()
