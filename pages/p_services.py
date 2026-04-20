"""
SnapHire — Services Management (Photographer, Frontend Only)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer_by_user_id, add_service, remove_service, get_photographer_bookings

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "photographer":
    st.error("Access denied. Please log in as a photographer.")
    st.stop()

user  = st.session_state.user
pp_id = user.get("photographer_id") or 0
p     = get_photographer_by_user_id(user["id"])

if not p:
    st.warning("Profile not found.")
    st.stop()

st.title("📋 Manage Services")
st.caption("Define the sessions you offer — customers will choose from these when booking.")
st.divider()

# ── Add service form ──────────────────────────────────────────
st.subheader("Add New Service")

DURATION_OPTIONS = [
    "30 minutes","45 minutes","1 hour","1.5 hours","2 hours",
    "3 hours","4 hours","6 hours","8 hours","10 hours","Custom",
]

with st.form("add_service_form"):
    col1, col2 = st.columns(2)
    with col1:
        svc_name = st.text_input("Service Name *", placeholder="e.g. Wedding Full Day")
        duration = st.selectbox("Duration", DURATION_OPTIONS, index=2)
    with col2:
        price       = st.number_input("Price ($) *", min_value=0.0, step=10.0, value=100.0)
        custom_dur  = st.text_input("Custom Duration (if selected above)", placeholder="e.g. 5 hours")

    description = st.text_area("Description", placeholder="What's included in this service?", height=80)
    add_svc     = st.form_submit_button("➕ Add Service", type="primary", use_container_width=True)

if add_svc:
    if not svc_name.strip():
        st.error("Service name is required.")
    elif price <= 0:
        st.error("Price must be greater than 0.")
    else:
        dur = custom_dur.strip() if duration == "Custom" and custom_dur.strip() else duration
        add_service(pp_id, {
            "name":        svc_name.strip(),
            "duration":    dur,
            "price":       float(price),
            "description": description.strip(),
        })
        st.success(f"Service '{svc_name.strip()}' added!")
        st.rerun()

st.divider()

# ── Current services ──────────────────────────────────────────
st.subheader("Your Services")

services = [s for s in p.get("services", []) if s.get("active", True)]

if not services:
    st.info("No services yet. Add your first service above.")
else:
    st.markdown(f"**{len(services)}** active service(s)")
    for svc in services:
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            with col1:
                st.markdown(f"**{svc['name']}**")
                if svc.get("description"):
                    st.caption(svc["description"][:100])
            with col2:
                st.markdown(f"⏱ {svc['duration']}")
            with col3:
                st.markdown(f"💵 **${int(float(svc['price']))}**")
            with col4:
                if st.button("Remove", key=f"del_svc_{svc['id']}", type="secondary"):
                    remove_service(pp_id, svc["id"])
                    st.success(f"Service '{svc['name']}' removed.")
                    st.rerun()

# ── Booking stats per service ─────────────────────────────────
st.divider()
st.subheader("Bookings per Service")

bookings = get_photographer_bookings(pp_id)
svc_stats = {}
for b in bookings:
    svc = b["service"]
    if svc not in svc_stats:
        svc_stats[svc] = {"bookings": 0, "revenue": 0.0}
    svc_stats[svc]["bookings"] += 1
    if b["status"] == "completed":
        svc_stats[svc]["revenue"] += float(b["net_payout"])

if svc_stats:
    for name, stats in svc_stats.items():
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**{name}**")
        c2.metric("Total Bookings",  stats["bookings"])
        c3.metric("Revenue Earned",  f"${int(stats['revenue'])}")
else:
    st.info("No booking data yet.")
