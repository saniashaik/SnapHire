"""
SnapHire — Book a Session (Customer)
"""

import streamlit as st
from datetime import date
import datetime as _dt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from db_connect import init_db, get_photographer, add_booking_customer, confirm_payment, PLATFORM_FEE_PERCENT


init_db()

if not st.session_state.get("user") or st.session_state.user["role"] != "customer":
    st.error("Access denied. Please log in as a customer.")
    st.stop()


# ── Phase 3: Final confirmation ───────────────────────────────
if st.session_state.get("_booking_success"):
    info = st.session_state.pop("_booking_success")
    st.success(
        f"🎉 Booking confirmed & payment received! Reference: **{info['ref']}**  \n"
        f"Your session with **{info['photographer']}** is now **upcoming**."
    )
    st.info(
        f"💳 Payment method: **{info['method']}**  |  Transaction ID: `{info['payment_ref']}`"
    )
    c1, c2 = st.columns(2)
    with c1:
        if st.button("📋 View My Bookings", type="primary", use_container_width=True):
            st.switch_page("pages/c_my_bookings.py")
    with c2:
        if st.button("🔍 Browse More Photographers", use_container_width=True):
            st.switch_page("pages/c_browse.py")
    st.stop()


# ── Phase 2: Payment ──────────────────────────────────────────
if st.session_state.get("_pending_booking"):
    booking = st.session_state["_pending_booking"]

    st.title("💳 Complete Payment")
    st.caption(f"Booking with **{booking['photographer']}** · Ref: `{booking['ref']}`")
    st.divider()

    left, right = st.columns([3, 1])

    with right:
        with st.container(border=True):
            st.subheader("Order Summary")
            st.markdown(f"**{booking['service']}**")
            try:
                _booking_d = _dt.datetime.strptime(booking["date"], "%Y-%m-%d").strftime("%B %d, %Y")
            except Exception:
                _booking_d = booking["date"]
            st.markdown(f"📅 {_booking_d}  ·  🕐 {booking['time']}")
            st.markdown(f"📍 {booking['location']}")
            st.divider()
            st.markdown(f"Session fee: ${booking['total']:.2f}")
            st.markdown(f"Platform fee: ${booking['platform_fee']:.2f}")
            st.divider()
            st.markdown(f"### Total Due: **${booking['total']:.2f}**")

    with left:
        method = st.radio(
            "Payment Method",
            ["💳 Credit / Debit Card", "🅿️ PayPal", "🏦 Bank Transfer"],
            horizontal=True,
            key="pay_method",
        )
        st.divider()

        # Pre-initialise so validation block never hits NameError
        cardholder = card_num = expiry = cvv = paypal_email = ""

        with st.form("payment_form"):
            if method == "💳 Credit / Debit Card":
                st.subheader("Card Details")
                cardholder = st.text_input("Cardholder Name *", placeholder="John Smith")
                card_num   = st.text_input("Card Number *", placeholder="1234 5678 9012 3456", max_chars=19)
                col_e, col_c, col_z = st.columns(3)
                expiry = col_e.text_input("Expiry (MM/YY) *", placeholder="08/27", max_chars=5)
                cvv    = col_c.text_input("CVV *", placeholder="123", max_chars=4, type="password")
                col_z.text_input("ZIP Code", placeholder="90001", max_chars=10)

            elif method == "🅿️ PayPal":
                st.subheader("PayPal")
                st.info("Enter your PayPal email to simulate the PayPal payment flow.")
                paypal_email = st.text_input("PayPal Email *", placeholder="you@paypal.com")

            else:
                st.subheader("Bank Transfer")
                st.info(
                    "Transfer the amount to the account below. "
                    "Your booking will be confirmed once payment clears (1–2 business days)."
                )
                st.markdown(f"""
| | |
|---|---|
| **Bank** | SnapHire Trust Bank |
| **Account Name** | SnapHire Inc. |
| **Routing No.** | 021000021 |
| **Account No.** | 4920-8847-1100 |
| **Reference** | `{booking['ref']}` |
""")

            pay_btn = st.form_submit_button(
                f"Pay ${booking['total']:.2f}",
                type="primary",
                use_container_width=True,
            )

        if pay_btn:
            errors = []
            if method == "💳 Credit / Debit Card":
                if not cardholder.strip():
                    errors.append("Cardholder name is required.")
                digits = card_num.replace(" ", "").replace("-", "")
                if not digits.isdigit() or len(digits) < 13:
                    errors.append("Please enter a valid card number (13–16 digits).")
                if not expiry.strip() or len(expiry) < 5:
                    errors.append("Please enter a valid expiry date (MM/YY).")
                if not cvv.strip() or len(cvv) < 3:
                    errors.append("Please enter a valid CVV.")
            elif method == "🅿️ PayPal":
                if not paypal_email.strip() or "@" not in paypal_email:
                    errors.append("Please enter a valid PayPal email address.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                method_label = method.split(" ", 1)[1].strip()  # strip emoji prefix
                payment_ref  = confirm_payment(booking["id"], method_label)
                st.session_state["_booking_success"] = {
                    "ref":          booking["ref"],
                    "photographer": booking["photographer"],
                    "method":       method_label,
                    "payment_ref":  payment_ref,
                }
                del st.session_state["_pending_booking"]
                st.rerun()

        st.divider()
        if st.button("← Cancel booking", use_container_width=True):
            del st.session_state["_pending_booking"]
            st.rerun()

    st.stop()


# ── Phase 1: Session details ──────────────────────────────────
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
            "8:00 AM", "9:00 AM", "10:00 AM", "11:00 AM",
            "12:00 PM", "1:00 PM", "2:00 PM", "3:00 PM",
            "4:00 PM", "5:00 PM", "6:00 PM",
        ]
        time_str  = st.selectbox("Session Time *", time_options, index=2)
        location  = st.text_input("Shooting Location *", placeholder="e.g. Central Park, New York")
        notes     = st.text_area("Special Notes / Requests", placeholder="Any specific requirements...")
        submitted = st.form_submit_button(
            "Continue to Payment →", type="primary", use_container_width=True
        )

with right:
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

if submitted:
    if not location.strip():
        st.error("Please enter a shooting location.")
    else:
        booking = add_booking_customer({
            "customer_id":       st.session_state.user["id"],
            "photographer_id":   photographer_id,
            "photographer_name": p["name"],
            "service_id":        selected_svc["id"],
            "service":           selected_svc["name"],
            "date":              str(booked_date),
            "time":              time_str,
            "location":          location.strip(),
            "notes":             notes.strip(),
            "status":            "pending",
            "total":             price,
            "platform_fee":      platform_fee,
        })
        st.session_state["_pending_booking"] = {
            "id":           booking["id"],
            "ref":          booking["booking_ref"],
            "photographer": p["name"],
            "service":      selected_svc["name"],
            "date":         str(booked_date),
            "time":         time_str,
            "location":     location.strip(),
            "total":        price,
            "platform_fee": platform_fee,
        }
        st.session_state.book_photographer_id = None
        st.rerun()
