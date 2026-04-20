"""
SnapHire — Photographer Booking Management (Frontend Only)
"""

import streamlit as st
import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer_bookings, update_booking_status

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "photographer":
    st.error("Access denied. Please log in as a photographer.")
    st.stop()

pp_id = st.session_state.user.get("photographer_id") or 0

st.title("📅 Manage Bookings")
st.divider()

_STATUS_OPTIONS = ["All", "Pending", "Upcoming", "Completed", "Cancelled"]
_default_filter = st.session_state.pop("_booking_filter", "All")
_default_idx    = _STATUS_OPTIONS.index(_default_filter) if _default_filter in _STATUS_OPTIONS else 0

col1, _ = st.columns([2, 3])
with col1:
    status_filter = st.selectbox("Filter by Status", _STATUS_OPTIONS, index=_default_idx)

all_bookings = get_photographer_bookings(pp_id)
bookings = all_bookings if status_filter == "All" else [
    b for b in all_bookings if b["status"] == status_filter.lower()
]
bookings = sorted(bookings, key=lambda b: b["date"], reverse=True)

# ── Stats bar ─────────────────────────────────────────────────
pending   = sum(1 for b in all_bookings if b["status"] == "pending")
upcoming  = sum(1 for b in all_bookings if b["status"] == "upcoming")
completed = sum(1 for b in all_bookings if b["status"] == "completed")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Shown",  len(bookings))
c2.metric("🟡 Pending",   pending,  delta="need action" if pending else None)
c3.metric("🔵 Upcoming",  upcoming)
c4.metric("🟢 Completed", completed)
st.divider()

STATUS_EMOJI = {"pending": "🟡", "upcoming": "🔵", "completed": "🟢", "cancelled": "🔴"}

if not bookings:
    st.info("No bookings found for the selected filter.")
else:
    for b in bookings:
        emoji = STATUS_EMOJI.get(b["status"], "⚪")
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
            try:
                _d = datetime.datetime.strptime(b["date"], "%Y-%m-%d").strftime("%B %d, %Y")
            except Exception:
                _d = b["date"]
            c1.markdown(f"**{b['booking_ref']}**  \n👤 {b['customer_name']}")
            c2.markdown(f"📅 {_d}  \n🕐 {b['time']}")
            c3.markdown(f"🎯 {b['service']} ({b['duration']})  \n📍 {b['location']}")
            c4.markdown(f"{emoji} **{b['status'].title()}**")

            if b.get("notes"):
                with st.expander("Notes"):
                    st.caption(b["notes"])

            # Action buttons for pending bookings
            if b["status"] == "pending":
                ba1, ba2, ba3 = st.columns(3)
                with ba1:
                    if st.button("✅ Confirm", key=f"confirm_{b['id']}", type="primary"):
                        update_booking_status(b["booking_ref"], "upcoming")
                        st.success("Booking confirmed!")
                        st.rerun()
                with ba2:
                    if st.button("❌ Cancel", key=f"cancel_{b['id']}"):
                        update_booking_status(b["booking_ref"], "cancelled")
                        st.warning("Booking cancelled.")
                        st.rerun()
            elif b["status"] == "upcoming":
                if st.button("✔️ Mark as Completed", key=f"complete_{b['id']}"):
                    update_booking_status(b["booking_ref"], "completed")
                    st.success("Booking marked as completed!")
                    st.rerun()
