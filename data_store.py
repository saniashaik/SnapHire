"""
SnapHire — In-Memory Data Store (no database required)
All data lives in st.session_state under the key "db".
"""

import uuid
from datetime import date, datetime
import streamlit as st

PLATFORM_FEE_PERCENT = 10  # %

# ── Seed data ─────────────────────────────────────────────────

SEED_PHOTOGRAPHERS = [
    {
        "id": 1, "user_id": 31,
        "name": "Alex Rivera", "first_name": "Alex", "last_name": "Rivera",
        "email": "alexrivera@snaphire.com",
        "avatar": "https://i.pravatar.cc/150?img=12",
        "cover": "https://picsum.photos/seed/alex/900/400",
        "bio": "Award-winning wedding & portrait photographer with 8+ years crafting timeless images. I blend photojournalism with fine-art aesthetics to tell your unique story.",
        "location": "Los Angeles, CA",
        "specialty": "Wedding Photography",
        "price_per_hour": 250,
        "available": True,
        "verified": True,
        "response_time": "< 1 hour",
        "avg_rating": 4.9,
        "total_reviews": 127,
        "completed_sessions": 312,
        "joined": "January 2020",
        "specialties": ["Wedding Photography", "Portrait Photography"],
        "services": [
            {"id": 101, "name": "Wedding Full Day", "duration": "10 hours", "price": 2500, "description": "Full wedding day coverage with edited gallery", "active": True},
            {"id": 102, "name": "Engagement Session", "duration": "2 hours",  "price": 500,  "description": "Romantic outdoor engagement shoot", "active": True},
            {"id": 103, "name": "Portrait Session",   "duration": "1 hour",   "price": 250,  "description": "Professional portrait in studio or outdoors", "active": True},
        ],
        "portfolio": [
            "https://picsum.photos/seed/alex1/400/300",
            "https://picsum.photos/seed/alex2/400/300",
            "https://picsum.photos/seed/alex3/400/300",
            "https://picsum.photos/seed/alex4/400/300",
            "https://picsum.photos/seed/alex5/400/300",
            "https://picsum.photos/seed/alex6/400/300",
        ],
        "reviews": [
            {"reviewer": "John Demo",  "rating": 5, "date": "March 15, 2025", "text": "Alex was absolutely incredible. Our wedding photos exceeded every expectation!"},
            {"reviewer": "Emily Smith","rating": 5, "date": "February 10, 2025", "text": "Professional, creative, and so easy to work with. Highly recommend!"},
            {"reviewer": "Chris K.",   "rating": 4, "date": "January 22, 2025", "text": "Great results and quick turnaround. Will book again."},
        ],
    },
    {
        "id": 2, "user_id": 32,
        "name": "Maria Chen", "first_name": "Maria", "last_name": "Chen",
        "email": "mariachen@snaphire.com",
        "avatar": "https://i.pravatar.cc/150?img=47",
        "cover": "https://picsum.photos/seed/maria/900/400",
        "bio": "Commercial and fashion photographer based in New York. I specialize in creating bold, editorial imagery for brands and magazines.",
        "location": "New York, NY",
        "specialty": "Commercial Photography",
        "price_per_hour": 350,
        "available": True,
        "verified": True,
        "response_time": "< 2 hours",
        "avg_rating": 4.8,
        "total_reviews": 89,
        "completed_sessions": 201,
        "joined": "March 2019",
        "specialties": ["Commercial Photography", "Fashion Photography"],
        "services": [
            {"id": 201, "name": "Brand Shoot",    "duration": "4 hours", "price": 1400, "description": "Full brand identity photography session", "active": True},
            {"id": 202, "name": "Product Shoot",  "duration": "3 hours", "price": 1050, "description": "E-commerce product photography", "active": True},
            {"id": 203, "name": "Headshot Session","duration": "1 hour", "price": 350,  "description": "Professional corporate headshots", "active": True},
        ],
        "portfolio": [
            "https://picsum.photos/seed/maria1/400/300",
            "https://picsum.photos/seed/maria2/400/300",
            "https://picsum.photos/seed/maria3/400/300",
        ],
        "reviews": [
            {"reviewer": "John Demo",  "rating": 5, "date": "April 01, 2025", "text": "Maria's eye for detail is unmatched. Our product shots look stunning."},
            {"reviewer": "Emily Smith","rating": 4, "date": "March 12, 2025", "text": "Very professional and efficient. Great work!"},
        ],
    },
    {
        "id": 3, "user_id": 33,
        "name": "James Okafor", "first_name": "James", "last_name": "Okafor",
        "email": "jamesokafor@snaphire.com",
        "avatar": "https://i.pravatar.cc/150?img=68",
        "cover": "https://picsum.photos/seed/james/900/400",
        "bio": "Sports and event photographer with a passion for capturing decisive moments. Fast turnaround and dynamic compositions.",
        "location": "Chicago, IL",
        "specialty": "Sports Photography",
        "price_per_hour": 200,
        "available": True,
        "verified": False,
        "response_time": "< 3 hours",
        "avg_rating": 4.6,
        "total_reviews": 54,
        "completed_sessions": 143,
        "joined": "June 2021",
        "specialties": ["Sports Photography", "Event Photography"],
        "services": [
            {"id": 301, "name": "Sports Event Coverage", "duration": "4 hours", "price": 800, "description": "Game or tournament coverage", "active": True},
            {"id": 302, "name": "Team Photos",           "duration": "2 hours", "price": 400, "description": "Team and individual sports portraits", "active": True},
        ],
        "portfolio": [
            "https://picsum.photos/seed/james1/400/300",
            "https://picsum.photos/seed/james2/400/300",
            "https://picsum.photos/seed/james3/400/300",
            "https://picsum.photos/seed/james4/400/300",
        ],
        "reviews": [
            {"reviewer": "John Demo", "rating": 5, "date": "February 28, 2025", "text": "Got incredible shots of my son's basketball tournament!"},
        ],
    },
    {
        "id": 4, "user_id": 34,
        "name": "Sofia Reyes", "first_name": "Sofia", "last_name": "Reyes",
        "email": "sofiareyes@snaphire.com",
        "avatar": "https://i.pravatar.cc/150?img=25",
        "cover": "https://picsum.photos/seed/sofia/900/400",
        "bio": "Newborn and family photographer creating gentle, heartwarming images of life's most precious moments.",
        "location": "Austin, TX",
        "specialty": "Newborn Photography",
        "price_per_hour": 180,
        "available": False,
        "verified": True,
        "response_time": "< 4 hours",
        "avg_rating": 4.7,
        "total_reviews": 72,
        "completed_sessions": 189,
        "joined": "September 2020",
        "specialties": ["Newborn Photography", "Portrait Photography"],
        "services": [
            {"id": 401, "name": "Newborn Session", "duration": "3 hours", "price": 540, "description": "Safe, gentle newborn studio session", "active": True},
            {"id": 402, "name": "Family Session",  "duration": "1 hour",  "price": 180, "description": "Outdoor family portrait", "active": True},
        ],
        "portfolio": [
            "https://picsum.photos/seed/sofia1/400/300",
            "https://picsum.photos/seed/sofia2/400/300",
        ],
        "reviews": [
            {"reviewer": "Emily Smith", "rating": 5, "date": "January 05, 2025", "text": "Sofia was so patient and gentle with our newborn. Photos are absolutely beautiful!"},
        ],
    },
    {
        "id": 5, "user_id": 35,
        "name": "Liam Park", "first_name": "Liam", "last_name": "Park",
        "email": "liampark@snaphire.com",
        "avatar": "https://i.pravatar.cc/150?img=59",
        "cover": "https://picsum.photos/seed/liam/900/400",
        "bio": "Landscape and real estate photographer bringing spaces to life through stunning imagery and aerial drone shots.",
        "location": "Seattle, WA",
        "specialty": "Real Estate Photography",
        "price_per_hour": 220,
        "available": True,
        "verified": True,
        "response_time": "< 1 hour",
        "avg_rating": 4.9,
        "total_reviews": 103,
        "completed_sessions": 267,
        "joined": "November 2018",
        "specialties": ["Real Estate Photography", "Landscape Photography", "Aerial Photography"],
        "services": [
            {"id": 501, "name": "Real Estate Shoot", "duration": "2 hours", "price": 440, "description": "Interior and exterior property photos", "active": True},
            {"id": 502, "name": "Aerial Drone Shoot","duration": "1 hour",  "price": 220, "description": "FAA-licensed drone photography", "active": True},
            {"id": 503, "name": "Landscape Session", "duration": "3 hours", "price": 660, "description": "Golden hour landscape imagery", "active": True},
        ],
        "portfolio": [
            "https://picsum.photos/seed/liam1/400/300",
            "https://picsum.photos/seed/liam2/400/300",
            "https://picsum.photos/seed/liam3/400/300",
            "https://picsum.photos/seed/liam4/400/300",
        ],
        "reviews": [
            {"reviewer": "John Demo",  "rating": 5, "date": "April 08, 2025", "text": "Liam's real estate photos helped us sell our house in 3 days!"},
            {"reviewer": "Emily Smith","rating": 5, "date": "March 25, 2025", "text": "Drone shots are breathtaking. Couldn't be happier."},
        ],
    },
    {
        "id": 6, "user_id": 36,
        "name": "Aisha Diallo", "first_name": "Aisha", "last_name": "Diallo",
        "email": "aishadiallo@snaphire.com",
        "avatar": "https://i.pravatar.cc/150?img=41",
        "cover": "https://picsum.photos/seed/aisha/900/400",
        "bio": "Food and lifestyle photographer working with restaurants, cafes, and brands to make their products irresistible.",
        "location": "Miami, FL",
        "specialty": "Food Photography",
        "price_per_hour": 190,
        "available": True,
        "verified": False,
        "response_time": "Same day",
        "avg_rating": 4.5,
        "total_reviews": 38,
        "completed_sessions": 92,
        "joined": "February 2022",
        "specialties": ["Food Photography", "Lifestyle Photography"],
        "services": [
            {"id": 601, "name": "Restaurant Menu Shoot", "duration": "4 hours", "price": 760, "description": "Full menu photography session", "active": True},
            {"id": 602, "name": "Social Media Content",  "duration": "2 hours", "price": 380, "description": "Lifestyle + food content for Instagram", "active": True},
        ],
        "portfolio": [
            "https://picsum.photos/seed/aisha1/400/300",
            "https://picsum.photos/seed/aisha2/400/300",
            "https://picsum.photos/seed/aisha3/400/300",
        ],
        "reviews": [
            {"reviewer": "John Demo", "rating": 4, "date": "March 30, 2025", "text": "Great food shots for our restaurant launch campaign!"},
        ],
    },
]

SEED_BOOKINGS_CUSTOMER = [
    {
        "id": 1001,
        "booking_ref": "SH-2025-001",
        "photographer_id": 1,
        "photographer_name": "Alex Rivera",
        "service_id": 101,
        "service": "Wedding Full Day",
        "date": "2025-06-15",
        "time": "9:00 AM",
        "location": "Malibu Beach, CA",
        "notes": "Outdoor ceremony, golden hour shots requested.",
        "status": "upcoming",
        "total": 2500.0,
        "platform_fee": 250.0,
    },
    {
        "id": 1002,
        "booking_ref": "SH-2025-002",
        "photographer_id": 2,
        "photographer_name": "Maria Chen",
        "service_id": 203,
        "service": "Headshot Session",
        "date": "2025-03-10",
        "time": "2:00 PM",
        "location": "Downtown Studio, NY",
        "notes": "",
        "status": "completed",
        "total": 350.0,
        "platform_fee": 35.0,
    },
    {
        "id": 1003,
        "booking_ref": "SH-2025-003",
        "photographer_id": 5,
        "photographer_name": "Liam Park",
        "service_id": 501,
        "service": "Real Estate Shoot",
        "date": "2025-04-20",
        "time": "10:00 AM",
        "location": "123 Pine St, Seattle, WA",
        "notes": "Please capture the view from the balcony.",
        "status": "pending",
        "total": 440.0,
        "platform_fee": 44.0,
    },
]

SEED_BOOKINGS_PHOTOGRAPHER = [
    {
        "id": 2001,
        "booking_ref": "SH-2025-A01",
        "customer_id": 1,
        "customer_name": "John Demo",
        "customer_email": "john@snaphire.com",
        "photographer_id": 1,
        "service_id": 101,
        "service": "Wedding Full Day",
        "duration": "10 hours",
        "date": "2025-06-15",
        "time": "9:00 AM",
        "location": "Malibu Beach, CA",
        "notes": "Outdoor ceremony, golden hour.",
        "status": "upcoming",
        "total": 2500.0,
        "platform_fee": 250.0,
        "net_payout": 2250.0,
    },
    {
        "id": 2002,
        "booking_ref": "SH-2025-A02",
        "customer_id": 2,
        "customer_name": "Emily Smith",
        "customer_email": "emily@snaphire.com",
        "photographer_id": 1,
        "service_id": 103,
        "service": "Portrait Session",
        "duration": "1 hour",
        "date": "2025-04-01",
        "time": "3:00 PM",
        "location": "Griffith Park, LA",
        "notes": "",
        "status": "completed",
        "total": 250.0,
        "platform_fee": 25.0,
        "net_payout": 225.0,
    },
    {
        "id": 2003,
        "booking_ref": "SH-2025-A03",
        "customer_id": 1,
        "customer_name": "John Demo",
        "customer_email": "john@snaphire.com",
        "photographer_id": 1,
        "service_id": 102,
        "service": "Engagement Session",
        "duration": "2 hours",
        "date": "2025-05-10",
        "time": "5:00 PM",
        "location": "Santa Monica Pier, CA",
        "notes": "Sunset shoot.",
        "status": "pending",
        "total": 500.0,
        "platform_fee": 50.0,
        "net_payout": 450.0,
    },
]


# ── Session state bootstrap ───────────────────────────────────

def init_db():
    """Bootstrap the in-memory data store into session state once per session."""
    if "db" not in st.session_state:
        import copy
        st.session_state.db = {
            "photographers":          copy.deepcopy(SEED_PHOTOGRAPHERS),
            "bookings_customer":      copy.deepcopy(SEED_BOOKINGS_CUSTOMER),
            "bookings_photographer":  copy.deepcopy(SEED_BOOKINGS_PHOTOGRAPHER),
            "next_booking_id":        9000,
            "next_booking_ref":       50,
        }


# ── Query helpers ─────────────────────────────────────────────

def get_photographers():
    init_db()
    return st.session_state.db["photographers"]


def get_photographer(pid: int):
    for p in get_photographers():
        if p["id"] == pid:
            return p
    return None


def get_photographer_by_user_id(uid: int):
    for p in get_photographers():
        if p["user_id"] == uid:
            return p
    return None


def get_customer_bookings(customer_id: int):
    init_db()
    return [b for b in st.session_state.db["bookings_customer"]
            if b.get("customer_id", 1) == customer_id or customer_id == 1]


def get_photographer_bookings(photographer_id: int):
    init_db()
    return [b for b in st.session_state.db["bookings_photographer"]
            if b["photographer_id"] == photographer_id]


def add_booking_customer(booking: dict):
    init_db()
    db = st.session_state.db
    booking["id"] = db["next_booking_id"]
    booking["booking_ref"] = f"SH-2025-{db['next_booking_ref']:03d}"
    db["next_booking_id"]  += 1
    db["next_booking_ref"] += 1
    db["bookings_customer"].append(booking)
    return booking


def update_photographer(pid: int, updates: dict):
    init_db()
    for p in st.session_state.db["photographers"]:
        if p["id"] == pid:
            p.update(updates)
            return True
    return False


def add_service(pid: int, service: dict):
    init_db()
    for p in st.session_state.db["photographers"]:
        if p["id"] == pid:
            max_id = max((s["id"] for s in p["services"]), default=0)
            service["id"] = max_id + 1
            service["active"] = True
            p["services"].append(service)
            return True
    return False


def remove_service(pid: int, svc_id: int):
    init_db()
    for p in st.session_state.db["photographers"]:
        if p["id"] == pid:
            p["services"] = [s for s in p["services"] if s["id"] != svc_id]
            return True
    return False


def add_portfolio_photo(pid: int, url: str, caption: str = ""):
    init_db()
    for p in st.session_state.db["photographers"]:
        if p["id"] == pid:
            p["portfolio"].append(url)
            return True
    return False


def remove_portfolio_photo(pid: int, idx: int):
    init_db()
    for p in st.session_state.db["photographers"]:
        if p["id"] == pid and 0 <= idx < len(p["portfolio"]):
            p["portfolio"].pop(idx)
            return True
    return False


def update_booking_status(booking_ref: str, new_status: str):
    """Update status in photographer's bookings list."""
    init_db()
    for b in st.session_state.db["bookings_photographer"]:
        if b["booking_ref"] == booking_ref:
            b["status"] = new_status
            return True
    return False
