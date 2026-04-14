"""
SnapHire — Photographer Earnings Overview (Frontend Only)
"""

import streamlit as st
import datetime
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

st.title("💰 Earnings Overview")
st.caption("Your financial performance and payout history.")
st.divider()

MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
bookings = get_photographer_bookings(pp_id)
completed = [b for b in bookings if b["status"] == "completed"]

# Monthly breakdown
monthly_earnings = {m: 0 for m in MONTHS}
monthly_sessions = {m: 0 for m in MONTHS}
for b in completed:
    try:
        dt = datetime.datetime.strptime(b["date"], "%Y-%m-%d")
        m  = dt.strftime("%b")
        if m in monthly_earnings:
            monthly_earnings[m] += int(b["net_payout"])
            monthly_sessions[m] += 1
    except Exception:
        pass

total_earnings   = sum(monthly_earnings.values())
best_month       = max(monthly_earnings, key=monthly_earnings.get)
completed_cnt    = len(completed)
lifetime         = sum(b["net_payout"] for b in completed)

# ── Summary metrics ───────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("This Year's Earnings",  f"${total_earnings:,}")
col2.metric("Lifetime Earnings",     f"${lifetime:,.0f}")
col3.metric("Completed Sessions",    completed_cnt)
col4.metric("Best Month",            f"{best_month} (${monthly_earnings[best_month]:,})")

st.divider()

# ── Monthly chart ─────────────────────────────────────────────
st.subheader("Monthly Earnings — Current Year")
st.bar_chart(monthly_earnings, use_container_width=True)

st.divider()

# ── Payout history ────────────────────────────────────────────
st.subheader("Completed Sessions History")

if completed:
    for b in sorted(completed, key=lambda x: x["date"], reverse=True):
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([2, 1, 1, 1, 1])
            c1.markdown(f"**{b['booking_ref']}**  \n👤 {b['customer_name']}")
            c2.markdown(f"📅 {b['date']}")
            c3.markdown(f"**{b['service']}**")
            c4.markdown(f"Gross: **${int(b['total'])}**")
            c5.markdown(f"✅ Net: **${int(b['net_payout'])}**")
else:
    st.info("No completed sessions yet. Complete your first session to see earnings here.")

# ── Revenue by service ────────────────────────────────────────
st.divider()
st.subheader("Revenue by Service")

svc_revenue = {}
for b in completed:
    svc = b["service"]
    if svc not in svc_revenue:
        svc_revenue[svc] = {"bookings": 0, "revenue": 0}
    svc_revenue[svc]["bookings"] += 1
    svc_revenue[svc]["revenue"]  += int(b["net_payout"])

if svc_revenue:
    chart_data = {svc: data["revenue"] for svc, data in svc_revenue.items()}
    st.bar_chart(chart_data, use_container_width=True)
    for svc, data in svc_revenue.items():
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**{svc}**")
        c2.metric("Bookings", data["bookings"])
        c3.metric("Revenue",  f"${data['revenue']}")
else:
    st.info("No revenue data yet. Complete bookings to see your revenue breakdown.")
