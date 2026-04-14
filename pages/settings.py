"""
SnapHire — Account Settings (MySQL Database)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, query_one, execute
from werkzeug.security import generate_password_hash, check_password_hash

init_db()

if not st.session_state.get("user"):
    st.error("Please log in to access settings.")
    st.stop()

user    = st.session_state.user
user_id = user["id"]

st.title("⚙️ Account Settings")
st.divider()

tab_profile, tab_password, tab_notif = st.tabs(["👤 Profile", "🔒 Change Password", "🔔 Notifications"])

# ── Profile tab ───────────────────────────────────────────────
with tab_profile:
    u = query_one("""
        SELECT first_name, last_name, email, phone,
               address_line1, address_line2, city, state, zip_code, country
        FROM   users WHERE id = %s
    """, (user_id,))

    if not u:
        st.warning("User record not found.")
        st.stop()

    with st.form("settings_profile_form"):
        col1, col2 = st.columns(2)
        with col1:
            first_name = st.text_input("First Name *",    value=u["first_name"] or "")
            email      = st.text_input("Email",           value=u["email"] or "", disabled=True,
                                       help="Email cannot be changed.")
            address1   = st.text_input("Address Line 1", value=u["address_line1"] or "")
            city       = st.text_input("City",            value=u["city"] or "")
        with col2:
            last_name  = st.text_input("Last Name *",     value=u["last_name"] or "")
            phone      = st.text_input("Phone",           value=u["phone"] or "", placeholder="+1 234 567 8900")
            address2   = st.text_input("Address Line 2", value=u["address_line2"] or "")
            zip_code   = st.text_input("ZIP Code",        value=u["zip_code"] or "")

        col3, col4 = st.columns(2)
        with col3:
            state = st.text_input("State / Province", value=u["state"] or "", placeholder="e.g. California")
        with col4:
            st.empty()

        save_profile = st.form_submit_button("Save Profile", type="primary", use_container_width=True)

    if save_profile:
        if not first_name.strip() or not last_name.strip():
            st.error("First name and last name are required.")
        else:
            execute("""
                UPDATE users
                SET first_name=%s, last_name=%s, phone=%s,
                    address_line1=%s, address_line2=%s,
                    city=%s, state=%s, zip_code=%s
                WHERE id=%s
            """, (
                first_name.strip(), last_name.strip(),
                phone.strip() or None,
                address1.strip() or None, address2.strip() or None,
                city.strip() or None, state.strip() or None,
                zip_code.strip() or None,
                user_id,
            ))
            st.session_state.user["first_name"] = first_name.strip()
            st.session_state.user["last_name"]  = last_name.strip()
            st.session_state.user["name"]       = f"{first_name.strip()} {last_name.strip()}"
            st.success("Profile updated successfully!")

# ── Password tab ──────────────────────────────────────────────
with tab_password:
    st.subheader("Change Password")

    with st.form("password_form"):
        current_pw = st.text_input("Current Password", type="password")
        new_pw     = st.text_input("New Password (min 8 chars)", type="password")
        confirm_pw = st.text_input("Confirm New Password", type="password")
        save_pw    = st.form_submit_button("Change Password", type="primary", use_container_width=True)

    if save_pw:
        if not current_pw or not new_pw or not confirm_pw:
            st.error("All fields are required.")
        elif len(new_pw) < 8:
            st.error("New password must be at least 8 characters.")
        elif new_pw != confirm_pw:
            st.error("New passwords do not match.")
        else:
            row = query_one("SELECT password_hash FROM users WHERE id=%s", (user_id,))
            if not row or not check_password_hash(row["password_hash"], current_pw):
                st.error("Current password is incorrect.")
            else:
                execute(
                    "UPDATE users SET password_hash=%s WHERE id=%s",
                    (generate_password_hash(new_pw), user_id),
                )
                st.success("Password changed successfully!")

# ── Notifications tab ─────────────────────────────────────────
with tab_notif:
    st.subheader("Notification Preferences")

    prefs = query_one(
        "SELECT * FROM notification_preferences WHERE user_id=%s", (user_id,)
    )

    if not prefs:
        execute("INSERT IGNORE INTO notification_preferences (user_id) VALUES (%s)", (user_id,))
        prefs = {"booking_confirm": 1, "new_messages": 1, "reviews": 1,
                 "reminders": 1, "promotions": 0}

    with st.form("notif_form"):
        booking_confirm = st.checkbox("Booking Confirmations", value=bool(prefs.get("booking_confirm", 1)))
        new_messages    = st.checkbox("New Messages",          value=bool(prefs.get("new_messages", 1)))
        reviews         = st.checkbox("Review Notifications",  value=bool(prefs.get("reviews", 1)))
        reminders       = st.checkbox("Session Reminders",     value=bool(prefs.get("reminders", 1)))
        promotions      = st.checkbox("Promotions & Updates",  value=bool(prefs.get("promotions", 0)))
        save_notif      = st.form_submit_button("Save Preferences", type="primary", use_container_width=True)

    if save_notif:
        execute("""
            UPDATE notification_preferences
            SET booking_confirm=%s, new_messages=%s, reviews=%s,
                reminders=%s, promotions=%s
            WHERE user_id=%s
        """, (
            1 if booking_confirm else 0,
            1 if new_messages    else 0,
            1 if reviews         else 0,
            1 if reminders       else 0,
            1 if promotions      else 0,
            user_id,
        ))
        st.success("Notification preferences saved!")
