"""
SnapHire — Book a Session (Customer, Frontend Only)
"""

import uuid
import streamlit as st
from datetime import date
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer, add_booking_customer, PLATFORM_FEE_PERCENT

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "customer":
    st.error("Access denied. Please log in as a customer.")
    st.stop()

# ── Booking success banner ────────────────────────────────────
if st.session_state.get("_booking_success"):
    info = st.session_state.pop("_booking_success")
    st.success(
        f"🎉 Booking confirmed! Reference: **{info['ref']}**  \n"
        f"Your request has been sent to **{info['photographer']}**. "
        "They'll confirm shortly!"
    )
    c1, c2 = st.columns(2)
    with c1:
        if st.button("📋 View My Bookings", type="primary", use_container_width=True):
            st.switch_page("pages/c_my_bookings.py")
    with c2:
        if st.button("🔍 Browse More Photographers", use_container_width=True):
            st.switch_page("pages/c_browse.py")
    st.stop()

photographer_id = st.session_state.get("book_photographer_id")
if not photographer_id:
    st.warning("No photographer selected. Please browse and click 'Book Now'.")
    if st.button("← Back to Browse", use_container_width=True):
        st.switch_page("pages/c_browse.py")
    st.stop()

p = get_photographer(photographer_id)
if not p:
    st.error("Photographer not found.")
    if st.button("← Back to Browse"):
        st.switch_page("pages/c_browse.py")
    st.stop()

if not p["available"]:
    st.warning(f"{p['name']} is currently unavailable for bookings.")
    if st.button("← Back to Browse"):
        st.switch_page("pages/c_browse.py")
    st.stop()

services = [s for s in p["services"] if s.get("active", True)]

col_back, _ = st.columns([1, 8])
with col_back:
    if st.button("← Profile"):
        st.session_state.view_photographer_id = photographer_id
        st.switch_page("pages/c_photographer_profile.py")

st.title(f"📅 Book {p['name']}")
st.caption(f"📷 {p['specialty']}  |  📍 {p['location']}  |  ⭐ {p['avg_rating']:.1f}")
st.divider()

left, right = st.columns([3, 1])

with left:
    with st.form("booking_form"):
        st.subheader("Session Details")

        if not services:
            st.error("This photographer has no active services. Cannot book.")
            st.stop()

        svc_options  = {f"{s['name']} — {s['duration']} — ${int(float(s['price']))}": s for s in services}
        svc_choice   = st.selectbox("Select Service *", list(svc_options.keys()))
        selected_svc = svc_options[svc_choice]

        booked_date = st.date_input("Session Date *", min_value=date.today(), value=date.today())

        time_options = [
            "8:00 AM","9:00 AM","10:00 AM","11:00 AM",
            "12:00 PM","1:00 PM","2:00 PM","3:00 PM",
            "4:00 PM","5:00 PM","6:00 PM",
        ]
        time_str  = st.selectbox("Session Time *", time_options, index=2)
        location  = st.text_input("Shooting Location *", placeholder="e.g. Central Park, New York")
        notes     = st.text_area("Special Notes / Requests", placeholder="Any specific requirements...")
        submitted = st.form_submit_button("Confirm Booking", type="primary", use_container_width=True)

with right:
    # Live price summary (updates with selectbox outside form)
    price        = float(selected_svc["price"])
    platform_fee = round(price * PLATFORM_FEE_PERCENT / 100, 2)
    with st.container(border=True):
        st.subheader("Price Summary")
        st.markdown(f"**Service:** {selected_svc['name']}")
        st.markdown(f"**Duration:** {selected_svc['duration']}")
        st.markdown(f"Session fee: ${price:.2f}")
        st.markdown(f"Platform fee ({PLATFORM_FEE_PERCENT}%): ${platform_fee:.2f}")
        st.divider()
        st.markdown(f"### Total: ${price:.2f}")
        st.caption("Payment collected at time of session.")

# ── Handle submission ─────────────────────────────────────────
if submitted:
    errors = []
    if not location.strip():
        errors.append("Please enter a shooting location.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        booking = add_booking_customer({
            "customer_id":      st.session_state.user["id"],
            "photographer_id":  photographer_id,
            "photographer_name": p["name"],
            "service_id":       selected_svc["id"],
            "service":          selected_svc["name"],
            "date":             str(booked_date),
            "time":             time_str,
            "location":         location.strip(),
            "notes":            notes.strip(),
            "status":           "pending",
            "total":            price,
            "platform_fee":     platform_fee,
        })
        st.session_state["_booking_success"] = {
            "ref":          booking["booking_ref"],
            "photographer": p["name"],
        }
        st.session_state.book_photographer_id = None
        st.rerun()
