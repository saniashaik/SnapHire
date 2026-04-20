"""
SnapHire — My Bookings (Customer, Frontend Only)
"""

import streamlit as st
import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_customer_bookings

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "customer":
    st.error("Access denied. Please log in as a customer.")
    st.stop()

user        = st.session_state.user
customer_id = user["id"]

st.title("📋 My Bookings")
st.divider()

_STATUS_OPTIONS = ["All", "Pending", "Upcoming", "Completed", "Cancelled"]
_default_filter = st.session_state.pop("_booking_filter", "All")
_default_idx    = _STATUS_OPTIONS.index(_default_filter) if _default_filter in _STATUS_OPTIONS else 0

col1, _ = st.columns([2, 3])
with col1:
    status_filter = st.selectbox("Filter by Status", _STATUS_OPTIONS, index=_default_idx)

bookings = get_customer_bookings(customer_id)
if status_filter != "All":
    bookings = [b for b in bookings if b["status"] == status_filter.lower()]

bookings = sorted(bookings, key=lambda b: b["date"], reverse=True)

# ── Stats bar ─────────────────────────────────────────────────
all_bookings = get_customer_bookings(customer_id)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total",      len(all_bookings))
c2.metric("🟡 Pending",  sum(1 for b in all_bookings if b["status"] == "pending"))
c3.metric("🔵 Upcoming", sum(1 for b in all_bookings if b["status"] == "upcoming"))
c4.metric("🟢 Completed",sum(1 for b in all_bookings if b["status"] == "completed"))
st.divider()

STATUS_EMOJI = {"pending": "🟡", "upcoming": "🔵", "completed": "🟢", "cancelled": "🔴"}

if not bookings:
    st.info("No bookings found for the selected filter.")
    if st.button("Browse Photographers →", type="primary"):
        st.switch_page("pages/c_browse.py")
else:
    for b in bookings:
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
            if b.get("notes"):
                with st.expander("Notes"):
                    st.caption(b["notes"])
