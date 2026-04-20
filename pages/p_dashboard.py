"""
SnapHire — Photographer Dashboard (Frontend Only)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer_by_user_id, get_photographer_bookings

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "photographer":
    st.error("Access denied. Please log in as a photographer.")
    st.stop()

user  = st.session_state.user
pp_id = user.get("photographer_id") or 0
p     = get_photographer_by_user_id(user["id"]) or {}

st.title(f"📸 Dashboard — {user['first_name']}")
st.caption("Your photography business overview at a glance.")
st.divider()

# ── Stats ─────────────────────────────────────────────────────
bookings = get_photographer_bookings(pp_id)
stats = {
    "total_bookings":  len(bookings),
    "upcoming":        sum(1 for b in bookings if b["status"] == "upcoming"),
    "completed":       sum(1 for b in bookings if b["status"] == "completed"),
    "pending":         sum(1 for b in bookings if b["status"] == "pending"),
    "total_earnings":  sum(float(b["net_payout"]) for b in bookings if b["status"] == "completed"),
    "avg_rating":      p.get("avg_rating", 0),
    "total_reviews":   p.get("total_reviews", 0),
}

col1, col2, col3, col4 = st.columns(4)
with col1:
    with st.container(border=True):
        st.metric("Total Bookings", stats["total_bookings"])
        if st.button("View All →", key="pdash_all", use_container_width=True):
            st.session_state["_booking_filter"] = "All"
            st.switch_page("pages/p_bookings.py")
with col2:
    with st.container(border=True):
        st.metric("Pending", stats["pending"],
                  delta="awaiting action" if stats["pending"] else None)
        if st.button("Review →", key="pdash_pend", use_container_width=True):
            st.session_state["_booking_filter"] = "Pending"
            st.switch_page("pages/p_bookings.py")
with col3:
    with st.container(border=True):
        st.metric("Upcoming", stats["upcoming"])
        if st.button("View →", key="pdash_up", use_container_width=True):
            st.session_state["_booking_filter"] = "Upcoming"
            st.switch_page("pages/p_bookings.py")
with col4:
    with st.container(border=True):
        st.metric("Completed", stats["completed"])
        if st.button("View →", key="pdash_comp", use_container_width=True):
            st.session_state["_booking_filter"] = "Completed"
            st.switch_page("pages/p_bookings.py")

col5, col6, col7, col8 = st.columns(4)
with col5:
    with st.container(border=True):
        st.metric("Total Earnings", f"${stats['total_earnings']:.0f}")
        if st.button("Earnings →", key="pdash_earn", use_container_width=True):
            st.switch_page("pages/p_earnings.py")
with col6:
    with st.container(border=True):
        st.metric("Avg Rating", f"⭐ {stats['avg_rating']:.1f}")
        if st.button("My Profile →", key="pdash_rating", use_container_width=True):
            st.switch_page("pages/p_profile.py")
with col7:
    with st.container(border=True):
        st.metric("Total Reviews", stats["total_reviews"])
        if st.button("View Profile →", key="pdash_reviews", use_container_width=True):
            st.switch_page("pages/p_profile.py")
with col8:
    with st.container(border=True):
        st.metric("Sessions Done", stats["completed"])
        if st.button("Services →", key="pdash_svc", use_container_width=True):
            st.switch_page("pages/p_services.py")

st.divider()

# ── Monthly earnings chart ────────────────────────────────────
st.subheader("Earnings This Year")
MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
MONTH_MAP = {m: 0 for m in MONTHS}

import datetime
for b in bookings:
    if b["status"] == "completed":
        try:
            dt = datetime.datetime.strptime(b["date"], "%Y-%m-%d")
            month_name = dt.strftime("%b")
            if month_name in MONTH_MAP:
                MONTH_MAP[month_name] += int(b["net_payout"])
        except Exception:
            pass

import pandas as pd
import altair as alt
chart_df = pd.DataFrame({"Month": list(MONTH_MAP.keys()), "Earnings": list(MONTH_MAP.values())})
chart_df["Month"] = pd.Categorical(chart_df["Month"], categories=MONTHS, ordered=True)
chart = (
    alt.Chart(chart_df)
    .mark_bar()
    .encode(
        x=alt.X("Month", sort=MONTHS, title="Month"),
        y=alt.Y("Earnings", scale=alt.Scale(domainMin=0), title="Earnings ($)"),
    )
    .properties(height=300)
)
st.altair_chart(chart, use_container_width=True)

st.divider()

# ── Recent bookings ───────────────────────────────────────────
st.subheader("Recent Bookings")
recent = sorted(bookings, key=lambda b: b["date"], reverse=True)[:5]

STATUS_EMOJI = {"pending": "🟡", "upcoming": "🔵", "completed": "🟢", "cancelled": "🔴"}

if recent:
    for b in recent:
        emoji = STATUS_EMOJI.get(b["status"], "⚪")
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
            c1.markdown(f"**{b['booking_ref']}**  \n👤 {b['customer_name']}")
            try:
                _d = datetime.datetime.strptime(b["date"], "%Y-%m-%d").strftime("%B %d, %Y")
            except Exception:
                _d = b["date"]
            c2.markdown(f"📅 {_d}  \n🕐 {b['time']}")
            c3.markdown(f"🎯 {b['service']}  \n📍 {b['location']}")
            c4.markdown(f"{emoji} **{b['status'].title()}**  \n💵 ${int(b['total'])}")
    if st.button("View All Bookings →"):
        st.switch_page("pages/p_bookings.py")
else:
    st.info("No bookings yet. Complete your profile to attract customers!")
    if st.button("Edit Profile", type="primary"):
        st.switch_page("pages/p_profile.py")

st.divider()
st.subheader("Quick Actions")
qa1, qa2, qa3 = st.columns(3)
with qa1:
    if st.button("📋 Manage Services", use_container_width=True):
        st.switch_page("pages/p_services.py")
with qa2:
    if st.button("📅 View Bookings", use_container_width=True):
        st.switch_page("pages/p_bookings.py")
with qa3:
    if st.button("💰 Earnings Report", use_container_width=True):
        st.switch_page("pages/p_earnings.py")
