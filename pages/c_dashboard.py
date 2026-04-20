"""
SnapHire — Customer Dashboard (Frontend Only)
"""

import streamlit as st
import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographers, get_customer_bookings

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "customer":
    st.error("Access denied. Please log in as a customer.")
    st.stop()

user        = st.session_state.user
customer_id = user["id"]

st.title(f"Welcome back, {user['first_name']}! 👋")
st.caption("Here's a snapshot of your SnapHire activity.")
st.divider()

# ── Stats ─────────────────────────────────────────────────────
bookings = get_customer_bookings(customer_id)
stats = {
    "total_bookings": len(bookings),
    "upcoming":       sum(1 for b in bookings if b["status"] == "upcoming"),
    "completed":      sum(1 for b in bookings if b["status"] == "completed"),
    "pending":        sum(1 for b in bookings if b["status"] == "pending"),
}

col1, col2, col3, col4 = st.columns(4)
with col1:
    with st.container(border=True):
        st.metric("Total Bookings", stats["total_bookings"])
        if st.button("View All →", key="dash_all", use_container_width=True):
            st.session_state["_booking_filter"] = "All"
            st.switch_page("pages/c_my_bookings.py")
with col2:
    with st.container(border=True):
        st.metric("Upcoming", stats["upcoming"])
        if st.button("View →", key="dash_up", use_container_width=True):
            st.session_state["_booking_filter"] = "Upcoming"
            st.switch_page("pages/c_my_bookings.py")
with col3:
    with st.container(border=True):
        st.metric("Completed", stats["completed"])
        if st.button("View →", key="dash_comp", use_container_width=True):
            st.session_state["_booking_filter"] = "Completed"
            st.switch_page("pages/c_my_bookings.py")
with col4:
    with st.container(border=True):
        st.metric("Pending", stats["pending"],
                  delta="awaiting confirmation" if stats["pending"] else None)
        if st.button("View →", key="dash_pend", use_container_width=True):
            st.session_state["_booking_filter"] = "Pending"
            st.switch_page("pages/c_my_bookings.py")

st.divider()

# ── CTA if no bookings ────────────────────────────────────────
if stats["total_bookings"] == 0:
    st.info("You haven't made any bookings yet. Browse photographers to make your first booking!")
    if st.button("Browse Photographers", type="primary"):
        st.switch_page("pages/c_browse.py")

st.divider()

# ── Featured Photographers ────────────────────────────────────
st.subheader("Top-Rated Photographers")

featured = sorted(
    [p for p in get_photographers() if p["available"]],
    key=lambda p: (-p["avg_rating"], -p["total_reviews"])
)[:6]

if featured:
    cols = st.columns(3)
    for i, p in enumerate(featured):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"**{p['name']}** {'✅' if p['verified'] else ''}")
                st.caption(f"📷 {p['specialty']}  |  📍 {p['location']}")
                stars = "⭐" * int(round(p["avg_rating"]))
                st.markdown(f"{stars} {p['avg_rating']:.1f} ({p['total_reviews']} reviews)")
                st.markdown(f"💵 **${p['price_per_hour']}/hr**")
                if st.button("View Profile", key=f"feat_{p['id']}", use_container_width=True):
                    st.session_state.view_photographer_id = p["id"]
                    st.switch_page("pages/c_photographer_profile.py")

st.divider()

# ── Recent bookings ───────────────────────────────────────────
st.subheader("Recent Bookings")
recent = sorted(bookings, key=lambda b: b["date"], reverse=True)[:3]

STATUS_EMOJI = {"pending": "🟡", "upcoming": "🔵", "completed": "🟢", "cancelled": "🔴"}

if recent:
    for b in recent:
        emoji = STATUS_EMOJI.get(b["status"], "⚪")
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
            try:
                _d = datetime.datetime.strptime(b["date"], "%Y-%m-%d").strftime("%B %d, %Y")
            except Exception:
                _d = b["date"]
            c1.markdown(f"**{b['booking_ref']}**  \n📷 {b['photographer_name']}")
            c2.markdown(f"📅 {_d}  \n🕐 {b['time']}")
            c3.markdown(f"🎯 {b['service']}  \n📍 {b['location']}")
            c4.markdown(f"{emoji} **{b['status'].title()}**  \n💵 ${int(b['total'])}")
    if st.button("View All Bookings →"):
        st.switch_page("pages/c_my_bookings.py")
else:
    st.info("No bookings yet. Browse photographers to get started!")

st.divider()
st.subheader("Quick Actions")
q1, q2, q3 = st.columns(3)
with q1:
    if st.button("🔍 Browse Photographers", use_container_width=True):
        st.switch_page("pages/c_browse.py")
with q2:
    if st.button("📋 My Bookings", use_container_width=True):
        st.switch_page("pages/c_my_bookings.py")
with q3:
    if st.button("⚙️ Settings", use_container_width=True):
        st.switch_page("pages/settings.py")
