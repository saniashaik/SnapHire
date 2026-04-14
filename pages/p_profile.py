"""
SnapHire — Photographer Profile Management (Frontend Only)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer_by_user_id, update_photographer, add_portfolio_photo, remove_portfolio_photo

init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "photographer":
    st.error("Access denied. Please log in as a photographer.")
    st.stop()

user    = st.session_state.user
pp_id   = user.get("photographer_id") or 0
p       = get_photographer_by_user_id(user["id"])

if not p:
    st.warning("Profile not found.")
    st.stop()

st.title("👤 My Profile")
st.caption("Update your public profile to attract more customers.")
st.divider()

col1, col2, col3 = st.columns(3)
col1.metric("Avg Rating",    f"⭐ {p['avg_rating']:.1f}")
col2.metric("Reviews",       p["total_reviews"])
col3.metric("Sessions Done", p["completed_sessions"])
st.divider()

st.subheader("Edit Profile")

SPECIALTIES = [
    "Wedding Photography", "Portrait Photography", "Commercial Photography",
    "Event Photography", "Landscape Photography", "Fashion Photography",
    "Sports Photography", "Real Estate Photography", "Newborn Photography",
    "Headshot Photography", "Food Photography", "Pet Photography",
    "Aerial Photography", "Music Photography", "Children Photography",
    "Lifestyle Photography", "Other",
]

with st.form("profile_form"):
    col_a, col_b = st.columns(2)
    with col_a:
        first_name = st.text_input("First Name *", value=p["first_name"])
        specialty  = st.selectbox(
            "Primary Specialty", SPECIALTIES,
            index=SPECIALTIES.index(p["specialty"]) if p["specialty"] in SPECIALTIES else len(SPECIALTIES)-1,
        )
        price = st.number_input("Price per Hour ($)", min_value=0.0, value=float(p["price_per_hour"]), step=5.0)
    with col_b:
        last_name     = st.text_input("Last Name *", value=p["last_name"])
        location      = st.text_input("Location", value=p["location"], placeholder="City, State")
        response_time = st.text_input("Response Time", value=p["response_time"], placeholder="e.g. < 1 hour")

    bio       = st.text_area("Bio / About Me", value=p["bio"], height=120,
                             placeholder="Tell customers about yourself, your style, and experience...")
    available = st.checkbox("Available for New Bookings", value=bool(p["available"]))

    st.divider()
    saved = st.form_submit_button("Save Profile", type="primary", use_container_width=True)

if saved:
    if not first_name.strip() or not last_name.strip():
        st.error("First name and last name are required.")
    else:
        update_photographer(pp_id, {
            "first_name":    first_name.strip(),
            "last_name":     last_name.strip(),
            "name":          f"{first_name.strip()} {last_name.strip()}",
            "bio":           bio.strip(),
            "location":      location.strip(),
            "specialty":     specialty,
            "price_per_hour": float(price),
            "available":     available,
            "response_time": response_time.strip(),
        })
        st.session_state.user["name"]       = f"{first_name.strip()} {last_name.strip()}"
        st.session_state.user["first_name"] = first_name.strip()
        st.session_state.user["last_name"]  = last_name.strip()
        st.success("Profile saved successfully!")
        st.rerun()

# ── Portfolio photos ──────────────────────────────────────────
st.divider()
st.subheader("Portfolio Photos")

portfolio = p.get("portfolio", [])
if portfolio:
    cols = st.columns(3)
    for i, url in enumerate(portfolio):
        with cols[i % 3]:
            st.image(url, use_container_width=True)
            if st.button("Remove", key=f"rm_{i}"):
                remove_portfolio_photo(pp_id, i)
                st.success("Photo removed.")
                st.rerun()
else:
    st.info("No portfolio photos yet.")

st.subheader("Add Portfolio Photo")
with st.form("add_photo_form"):
    photo_url = st.text_input("Image URL", placeholder="https://example.com/photo.jpg")
    caption   = st.text_input("Caption (optional)")
    add_photo = st.form_submit_button("Add Photo")

if add_photo:
    if not photo_url.strip():
        st.error("Please enter an image URL.")
    else:
        add_portfolio_photo(pp_id, photo_url.strip(), caption.strip())
        st.success("Photo added to portfolio!")
        st.rerun()
