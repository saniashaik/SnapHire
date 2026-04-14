"""
SnapHire — Photographer Public Profile (Customer View, Frontend Only)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer, get_photographers

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "customer":
    st.error("Access denied. Please log in as a customer.")
    st.stop()

photographer_id = st.session_state.get("view_photographer_id")
if not photographer_id:
    st.warning("No photographer selected. Please go back to Browse.")
    if st.button("← Back to Browse"):
        st.switch_page("pages/c_browse.py")
    st.stop()

p = get_photographer(photographer_id)
if not p:
    st.error("Photographer not found.")
    if st.button("← Back to Browse"):
        st.switch_page("pages/c_browse.py")
    st.stop()

rating = round(float(p["avg_rating"]), 1)
price  = int(p["price_per_hour"])

# ── Header ────────────────────────────────────────────────────
col_back, _ = st.columns([1, 8])
with col_back:
    if st.button("← Browse"):
        st.switch_page("pages/c_browse.py")

st.title(f"{'✅ ' if p['verified'] else ''}{p['name']}")
st.caption(f"📷 {p['specialty']}  |  📍 {p['location']}  |  Member since {p['joined']}")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Rating",   f"{'⭐' * int(rating)} {rating}")
col2.metric("Reviews",  p["total_reviews"])
col3.metric("Sessions", p["completed_sessions"])
col4.metric("Rate",     f"${price}/hr")

st.divider()

left, right = st.columns([2, 1])

with left:
    if p.get("bio"):
        st.subheader("About")
        st.markdown(p["bio"])

    # Services
    st.subheader("Services")
    active_services = [s for s in p["services"] if s.get("active", True)]
    if active_services:
        for svc in active_services:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.markdown(f"**{svc['name']}**")
                c2.markdown(f"⏱ {svc['duration']}")
                c3.markdown(f"💵 **${int(float(svc['price']))}**")
    else:
        st.info("No services listed yet.")

    # Portfolio
    if p.get("portfolio"):
        st.subheader("Portfolio")
        img_cols = st.columns(3)
        for i, url in enumerate(p["portfolio"]):
            with img_cols[i % 3]:
                st.image(url, use_container_width=True)

    # Reviews
    st.subheader("Reviews")
    if p.get("reviews"):
        for rv in p["reviews"]:
            with st.container(border=True):
                stars = "⭐" * int(rv["rating"])
                st.markdown(f"**{rv['reviewer']}** — {stars}  \n*{rv['date']}*")
                if rv.get("text"):
                    st.markdown(f'"{rv["text"]}"')
    else:
        st.info("No reviews yet.")

with right:
    # Booking card
    st.subheader("Book this Photographer")
    avail_label = "🟢 Available for Bookings" if p["available"] else "🔴 Currently Unavailable"
    st.markdown(avail_label)
    if p.get("response_time"):
        st.caption(f"⚡ Response time: {p['response_time']}")
    st.markdown(f"### ${price}/hr")

    if p["available"]:
        if st.button("📅 Book Now", type="primary", use_container_width=True):
            st.session_state.book_photographer_id = photographer_id
            st.switch_page("pages/c_book.py")
    else:
        st.button("Currently Unavailable", disabled=True, use_container_width=True)

    # Specialties
    if p.get("specialties"):
        st.subheader("Specialties")
        for sp in p["specialties"]:
            st.markdown(f"• {sp}")

    # Related photographers
    related = [
        r for r in get_photographers()
        if r["specialty"] == p["specialty"] and r["id"] != p["id"]
    ][:3]

    if related:
        st.subheader("Similar Photographers")
        for r in related:
            with st.container(border=True):
                st.markdown(f"**{r['name']}**")
                st.caption(f"⭐ {r['avg_rating']:.1f}")
                if st.button("View", key=f"rel_{r['id']}", use_container_width=True):
                    st.session_state.view_photographer_id = r["id"]
                    st.rerun()
