"""
SnapHire — Browse Photographers (Frontend Only)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographers

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "customer":
    st.error("Access denied. Please log in as a customer.")
    st.stop()

st.title("🔍 Browse Photographers")
st.caption("Find the perfect photographer for your next shoot.")

# ── Filters sidebar ───────────────────────────────────────────
with st.sidebar:
    st.subheader("Filters")
    q           = st.text_input("Search by name, specialty, or location", placeholder="e.g. wedding, New York")
    all_specs   = sorted(set(p["specialty"] for p in get_photographers()))
    category    = st.selectbox("Specialty / Category", ["All"] + all_specs)
    min_rating  = st.slider("Minimum Rating", 0.0, 5.0, 0.0, 0.5)
    price_range = st.slider("Price per Hour ($)", 0, 500, (0, 500), 10)
    sort        = st.selectbox("Sort By", ["Rating", "Price: Low → High", "Price: High → Low", "Most Reviews"])
    available_only = st.checkbox("Available Only", value=True)
    st.divider()
    st.caption("Tip: Leave filters at default to see all photographers.")

# ── Filter logic ──────────────────────────────────────────────
photographers = get_photographers()

if available_only:
    photographers = [p for p in photographers if p["available"]]

if q:
    ql = q.lower()
    photographers = [
        p for p in photographers
        if ql in p["name"].lower() or ql in p["specialty"].lower() or ql in p["location"].lower()
    ]

if category and category != "All":
    photographers = [p for p in photographers if category.lower() in p["specialty"].lower()]

photographers = [p for p in photographers if min_rating <= p["avg_rating"]]
photographers = [p for p in photographers if price_range[0] <= p["price_per_hour"] <= price_range[1]]

sort_map = {
    "Rating":               lambda p: (-p["avg_rating"], -p["total_reviews"]),
    "Price: Low → High":    lambda p: p["price_per_hour"],
    "Price: High → Low":    lambda p: -p["price_per_hour"],
    "Most Reviews":         lambda p: -p["total_reviews"],
}
photographers = sorted(photographers, key=sort_map.get(sort, sort_map["Rating"]))

# ── Results ───────────────────────────────────────────────────
st.markdown(f"**{len(photographers)}** photographer(s) found")
st.divider()

if not photographers:
    st.info("No photographers match your filters. Try adjusting your search.")
else:
    for p in photographers:
        with st.container(border=True):
            c1, c2, c3 = st.columns([1, 4, 1])
            with c1:
                st.image(p["avatar"], width=80)
            with c2:
                avail_icon = "🟢" if p["available"] else "🔴"
                verified   = "✅" if p["verified"] else ""
                st.markdown(f"**{p['name']}** {verified}  &nbsp; {avail_icon} {'Available' if p['available'] else 'Unavailable'}")
                st.caption(f"📷 {p['specialty']}  |  📍 {p['location']}")
                stars = "⭐" * int(round(p["avg_rating"]))
                st.markdown(f"{stars} **{p['avg_rating']:.1f}** ({p['total_reviews']} reviews)  |  💵 **${p['price_per_hour']}/hr**")
                if p.get("bio"):
                    st.caption(p["bio"][:120] + "…" if len(p["bio"]) > 120 else p["bio"])
            with c3:
                if st.button("View Profile", key=f"view_{p['id']}", use_container_width=True):
                    st.session_state.view_photographer_id = p["id"]
                    st.switch_page("pages/c_photographer_profile.py")
                if p["available"]:
                    if st.button("Book Now", key=f"book_{p['id']}", use_container_width=True, type="primary"):
                        st.session_state.book_photographer_id = p["id"]
                        st.switch_page("pages/c_book.py")
