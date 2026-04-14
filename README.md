# SnapHire — Frontend Only (No Database)

Photographer booking platform UI built with Streamlit. All data is stored in-memory via `st.session_state` — no MySQL, SQLite, or any database required.

---

## Requirements

- Python 3.10+
- Streamlit only

```bash
pip install -r requirements.txt
```

---

## Run

```bash
cd SnapHire_Frontend
streamlit run app.py
```

Open the printed URL (e.g. `http://localhost:8501`).

---

## Demo Accounts

Click the quick-access buttons on the login page, or log in manually:

| Role         | Email                      | Password      |
|--------------|----------------------------|---------------|
| Customer     | `john@snaphire.com`        | `password123` |
| Photographer | `alexrivera@snaphire.com`  | `password123` |

You can also register new accounts via the "Create Account" tab — they persist for the session.

---

## Project Structure

```
SnapHire_Frontend/
├── app.py                        # Entry point & navigation
├── data_store.py                 # In-memory data (replaces database/)
├── requirements.txt
├── .streamlit/
│   └── config.toml
└── pages/
    ├── login.py                  # Login & sign-up
    ├── c_dashboard.py            # Customer dashboard
    ├── c_browse.py               # Browse photographers
    ├── c_photographer_profile.py # Photographer public profile
    ├── c_book.py                 # Book a session
    ├── c_my_bookings.py          # Customer bookings list
    ├── p_dashboard.py            # Photographer dashboard
    ├── p_profile.py              # Photographer profile editor
    ├── p_services.py             # Service management
    ├── p_bookings.py             # Booking management (confirm/cancel/complete)
    ├── p_earnings.py             # Earnings & payout overview
    └── settings.py               # Account settings (shared)
```

---

## Notes

- Data resets on every server restart (in-memory only).
- To add more demo photographers or bookings, edit the seed lists at the top of `data_store.py`.
- No `.env` file needed.
