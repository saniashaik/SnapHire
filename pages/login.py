"""
SnapHire — Login & Sign Up (MySQL Database)
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, query_one, execute
from werkzeug.security import generate_password_hash, check_password_hash

init_db()

_COUNTRIES = [
    "United States", "Canada", "United Kingdom", "Australia", "Germany",
    "France", "India", "Japan", "Brazil", "Mexico", "Other",
]

st.title("📸 Welcome to SnapHire")
st.markdown("*The platform connecting photographers with clients.*")
st.divider()

tab_login, tab_signup = st.tabs(["🔐 Login", "✍️ Create Account"])

# ── LOGIN ─────────────────────────────────────────────────────
with tab_login:
    st.subheader("Sign In")
    with st.form("login_form"):
        email     = st.text_input("Email Address", placeholder="you@example.com")
        password  = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True, type="primary")

    if submitted:
        email_clean = email.strip().lower()

        if not email_clean or not password:
            st.error("Please enter your email and password.")
        else:
            row = query_one("""
                SELECT u.id, u.first_name, u.last_name, u.email,
                       u.password_hash, u.role, u.avatar_url,
                       pp.id AS photographer_id
                FROM   users u
                LEFT JOIN photographer_profiles pp ON pp.user_id = u.id
                WHERE  u.email = %s AND u.is_active = 1
                LIMIT  1
            """, (email_clean,))

            if not row:
                st.error("No account found with that email address.")
            elif not check_password_hash(row["password_hash"], password):
                st.error("Incorrect password. Please try again.")
            else:
                st.session_state.user = {
                    "id":              row["id"],
                    "name":            f"{row['first_name']} {row['last_name']}",
                    "first_name":      row["first_name"],
                    "last_name":       row["last_name"],
                    "email":           row["email"],
                    "role":            row["role"],
                    "avatar":          row.get("avatar_url") or "https://i.pravatar.cc/150?img=3",
                    "photographer_id": row.get("photographer_id"),
                }
                st.success(f"Welcome back, {row['first_name']}!")
                st.rerun()

# ── SIGN UP ───────────────────────────────────────────────────
with tab_signup:
    st.subheader("Create Account")

    with st.form("signup_form"):
        st.markdown("##### 🎭 Account Type")
        role_su = st.radio(
            "I want to register as",
            ["Customer", "Photographer"],
            horizontal=True,
        )
        st.divider()

        st.markdown("##### 👤 Personal Information")
        col1, col2, col3 = st.columns(3)
        with col1:
            first_name  = st.text_input("First Name *", placeholder="John")
        with col2:
            middle_name = st.text_input("Middle Name", placeholder="Edward")
        with col3:
            last_name   = st.text_input("Last Name *", placeholder="Smith")

        col4, col5 = st.columns(2)
        with col4:
            email_su = st.text_input("Email Address *", placeholder="you@example.com")
        with col5:
            phone_su = st.text_input("Phone Number", placeholder="+1 234 567 8900")

        col6, col7 = st.columns(2)
        with col6:
            password_su = st.text_input("Password * (min 8 chars)", type="password")
        with col7:
            confirm_pw  = st.text_input("Confirm Password *", type="password")

        st.divider()
        st.markdown("##### 🏠 Address")
        col8, col9 = st.columns(2)
        with col8:
            address1 = st.text_input("Address Line 1", placeholder="123 Main Street")
        with col9:
            address2 = st.text_input("Address Line 2", placeholder="Apt 4B (optional)")

        col10, col11 = st.columns(2)
        with col10:
            country = st.selectbox("Country", ["— Select Country —"] + _COUNTRIES)
        with col11:
            state_su = st.text_input("State / Province", placeholder="California")

        col12, col13 = st.columns(2)
        with col12:
            city_su = st.text_input("City", placeholder="Los Angeles")
        with col13:
            zip_su  = st.text_input("ZIP / Postal Code", placeholder="90001")

        st.divider()
        st.caption("Fields marked * are required.")
        submitted_su = st.form_submit_button(
            "✅ Create Account", use_container_width=True, type="primary"
        )

    if submitted_su:
        errors = []
        if not first_name.strip():      errors.append("First name is required.")
        if not last_name.strip():       errors.append("Last name is required.")
        if not email_su.strip():        errors.append("Email address is required.")
        if not password_su:             errors.append("Password is required.")
        elif len(password_su) < 8:      errors.append("Password must be at least 8 characters.")
        elif password_su != confirm_pw: errors.append("Passwords do not match.")

        if not errors:
            existing = query_one(
                "SELECT id FROM users WHERE email = %s", (email_su.strip().lower(),)
            )
            if existing:
                errors.append("An account with this email already exists.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            pwd_hash = generate_password_hash(password_su)
            new_id = execute("""
                INSERT INTO users
                    (first_name, middle_name, last_name, email, password_hash,
                     role, phone, address_line1, address_line2,
                     city, state, zip_code, country)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                first_name.strip(),
                middle_name.strip() or None,
                last_name.strip(),
                email_su.strip().lower(),
                pwd_hash,
                role_su.lower(),
                phone_su.strip() or None,
                address1.strip() or None,
                address2.strip() or None,
                city_su.strip() or None,
                state_su.strip() or None,
                zip_su.strip() or None,
                country if country != "— Select Country —" else None,
            ))

            if role_su.lower() == "photographer":
                execute("""
                    INSERT INTO photographer_profiles (user_id, price_per_hour)
                    VALUES (%s, 0.00)
                """, (new_id,))

            execute(
                "INSERT IGNORE INTO notification_preferences (user_id) VALUES (%s)",
                (new_id,)
            )

            st.success("🎉 Account created! You can now log in.")

st.divider()
