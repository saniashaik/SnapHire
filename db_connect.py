"""
SnapHire — Database connection layer.
Matches the FarmDirect connection pattern exactly:
  - Config class from config.py
  - get_connection() for raw connections
  - execute_query()  for reads and writes
  - execute_transaction() for multi-statement atomic operations
"""

import mysql.connector
from mysql.connector import Error
from config import Config

PLATFORM_FEE_PERCENT = 10


# ── Connection ────────────────────────────────────────────────

def get_connection():
    """Return a new MySQL connection using Config settings."""
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
        port=Config.MYSQL_PORT,
        autocommit=False,
        charset='utf8mb4',
    )


def execute_query(query, params=None, fetch=False, fetch_one=False, commit=False):
    """
    Run a parameterised SQL query.

    - fetch=True      → return list of row dicts
    - fetch_one=True  → return single row dict (or None)
    - commit=True     → commit and return lastrowid
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if commit:
            conn.commit()
            return cursor.lastrowid
        if fetch_one:
            return cursor.fetchone()
        if fetch:
            return cursor.fetchall()
        return None
    except Error as e:
        if commit:
            conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


def execute_transaction(operations):
    """
    Execute multiple (query, params) pairs in a single transaction.
    Returns list of lastrowids for each statement.
    operations: list of (query, params) tuples
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    results = []
    try:
        for query, params in operations:
            cursor.execute(query, params or ())
            results.append(cursor.lastrowid)
        conn.commit()
        return results
    except Error as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


# ── Compatibility aliases (used by pages) ─────────────────────

def init_db():
    """No-op — kept for API compatibility."""
    pass


def query_one(sql, params=()):
    return execute_query(sql, params, fetch_one=True)


def query_all(sql, params=()):
    return execute_query(sql, params, fetch=True)


def execute(sql, params=()):
    return execute_query(sql, params, commit=True)


# ── Photographer helpers ──────────────────────────────────────

def get_photographers(available_only=False):
    where = "WHERE u.is_active = 1" + (" AND pp.is_available = 1" if available_only else "")
    rows = execute_query(f"""
        SELECT  pp.id,
                pp.user_id,
                CONCAT(u.first_name,' ',u.last_name)                     AS name,
                u.first_name, u.last_name, u.email,
                COALESCE(u.avatar_url,'https://i.pravatar.cc/150?img=3')  AS avatar,
                COALESCE(pp.cover_url,'https://picsum.photos/seed/cover/900/400') AS cover,
                COALESCE(pp.bio,'')                                       AS bio,
                COALESCE(pp.location,'')                                  AS location,
                COALESCE(pp.primary_specialty,'')                         AS specialty,
                pp.price_per_hour,
                pp.is_available  AS available,
                pp.is_verified   AS verified,
                COALESCE(pp.response_time,'')                             AS response_time,
                pp.avg_rating,
                pp.total_reviews,
                pp.completed_sessions,
                DATE_FORMAT(u.created_at,'%%M %%d, %%Y')                  AS joined
        FROM photographer_profiles pp
        JOIN users u ON u.id = pp.user_id
        {where}
        ORDER BY pp.avg_rating DESC, pp.total_reviews DESC
    """, fetch=True)

    if not rows:
        return []

    # Fetch all related data in 4 bulk queries instead of 4 queries per photographer
    ids = [p["id"] for p in rows]
    placeholders = ",".join(["%s"] * len(ids))

    all_services = execute_query(f"""
        SELECT id, photographer_id, name, COALESCE(description,'') AS description,
               duration, price, is_active AS active, sort_order
        FROM services
        WHERE photographer_id IN ({placeholders}) AND is_active = 1
        ORDER BY photographer_id, sort_order, created_at
    """, tuple(ids), fetch=True) or []

    all_photos = execute_query(f"""
        SELECT photographer_id, image_url
        FROM portfolio_photos
        WHERE photographer_id IN ({placeholders})
        ORDER BY photographer_id, sort_order
    """, tuple(ids), fetch=True) or []

    all_specialties = execute_query(f"""
        SELECT ps.photographer_id, sp.label
        FROM photographer_specialties ps
        JOIN specialties sp ON sp.id = ps.specialty_id
        WHERE ps.photographer_id IN ({placeholders})
        ORDER BY ps.photographer_id, ps.is_primary DESC, sp.label
    """, tuple(ids), fetch=True) or []

    all_reviews = execute_query(f"""
        SELECT r.photographer_id,
               CONCAT(u.first_name,' ',u.last_name) AS reviewer,
               r.rating,
               DATE_FORMAT(r.created_at,'%%M %%d, %%Y') AS date,
               r.body AS text
        FROM reviews r
        JOIN users u ON u.id = r.customer_id
        WHERE r.photographer_id IN ({placeholders}) AND r.is_visible = 1
        ORDER BY r.photographer_id, r.created_at DESC
    """, tuple(ids), fetch=True) or []

    # Group related data by photographer_id
    from collections import defaultdict
    svc_map     = defaultdict(list)
    photo_map   = defaultdict(list)
    spec_map    = defaultdict(list)
    review_map  = defaultdict(list)

    for s in all_services:
        svc_map[s["photographer_id"]].append(s)
    for ph in all_photos:
        photo_map[ph["photographer_id"]].append(ph["image_url"])
    for sp in all_specialties:
        spec_map[sp["photographer_id"]].append(sp["label"])
    for rv in all_reviews:
        pid = rv["photographer_id"]
        if len(review_map[pid]) < 8:
            review_map[pid].append({k: rv[k] for k in ("reviewer", "rating", "date", "text")})

    for p in rows:
        p["services"]    = svc_map[p["id"]]
        p["portfolio"]   = photo_map[p["id"]]
        p["specialties"] = spec_map[p["id"]]
        p["reviews"]     = review_map[p["id"]]

    return rows


def get_photographer(pid):
    for p in get_photographers():
        if p["id"] == pid:
            return p
    return None


def get_photographer_by_user_id(uid):
    for p in get_photographers():
        if p["user_id"] == uid:
            return p
    return None


def get_services(photographer_id):
    return execute_query("""
        SELECT id, name, COALESCE(description,'') AS description,
               duration, price, is_active AS active, sort_order
        FROM services
        WHERE photographer_id = %s AND is_active = 1
        ORDER BY sort_order, created_at
    """, (photographer_id,), fetch=True) or []


# ── Customer booking helpers ──────────────────────────────────

def get_customer_bookings(customer_id):
    return execute_query("""
        SELECT  b.id, b.booking_ref,
                b.photographer_id,
                CONCAT(u2.first_name,' ',u2.last_name) AS photographer_name,
                s.name                                 AS service,
                DATE_FORMAT(b.booked_date,'%Y-%m-%d') AS date,
                TIME_FORMAT(b.booked_time,'%h:%i %p')  AS time,
                b.location, b.notes, b.status,
                b.total_amount  AS total,
                b.platform_fee
        FROM bookings b
        JOIN services s               ON s.id  = b.service_id
        JOIN photographer_profiles pp ON pp.id = b.photographer_id
        JOIN users u2                 ON u2.id = pp.user_id
        WHERE b.customer_id = %s
        ORDER BY b.booked_date DESC
    """, (customer_id,), fetch=True) or []


def add_booking_customer(booking):
    import uuid as _uuid
    import datetime
    ref = f"SH-{datetime.date.today().year}-{str(_uuid.uuid4())[:8].upper()}"
    booking_id = execute_query("""
        INSERT INTO bookings
            (booking_ref, customer_id, photographer_id, service_id,
             booked_date, booked_time, location, notes, status,
             total_amount, platform_fee, net_payout)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'pending',%s,%s,%s)
    """, (
        ref,
        booking["customer_id"],
        booking["photographer_id"],
        booking["service_id"],
        booking["date"],
        _to_time(booking["time"]),
        booking["location"],
        booking.get("notes") or None,
        booking["total"],
        booking["platform_fee"],
        round(booking["total"] - booking["platform_fee"], 2),
    ), commit=True)

    execute_query(
        "INSERT INTO payments (booking_id, amount, status) VALUES (%s,%s,'pending')",
        (booking_id, booking["total"]), commit=True
    )
    booking["id"]          = booking_id
    booking["booking_ref"] = ref
    return booking


def _to_time(t_str):
    from datetime import datetime as _dt
    for fmt in ("%I:%M %p", "%H:%M"):
        try:
            return _dt.strptime(t_str, fmt).strftime("%H:%M:%S")
        except ValueError:
            pass
    return "10:00:00"


# ── Photographer booking helpers ──────────────────────────────

def get_photographer_bookings(photographer_id):
    return execute_query("""
        SELECT  b.id, b.booking_ref,
                b.customer_id,
                CONCAT(cu.first_name,' ',cu.last_name) AS customer_name,
                cu.email                               AS customer_email,
                b.photographer_id,
                s.name                                 AS service,
                s.duration,
                DATE_FORMAT(b.booked_date,'%Y-%m-%d') AS date,
                TIME_FORMAT(b.booked_time,'%h:%i %p')  AS time,
                b.location, b.notes, b.status,
                b.total_amount  AS total,
                b.platform_fee,
                b.net_payout
        FROM bookings b
        JOIN services s ON s.id  = b.service_id
        JOIN users cu   ON cu.id = b.customer_id
        WHERE b.photographer_id = %s
        ORDER BY b.booked_date DESC
    """, (photographer_id,), fetch=True) or []


def update_booking_status(booking_ref, new_status):
    execute_query(
        "UPDATE bookings SET status=%s WHERE booking_ref=%s",
        (new_status, booking_ref), commit=True
    )
    return True


def confirm_payment(booking_id, method):
    import uuid as _uuid
    ref = f"SIM-{str(_uuid.uuid4())[:8].upper()}"
    execute_query(
        """UPDATE payments
           SET method=%s, gateway_ref=%s, status='succeeded', paid_at=NOW()
           WHERE booking_id=%s""",
        (method, ref, booking_id), commit=True
    )
    execute_query(
        "UPDATE bookings SET status='upcoming' WHERE id=%s",
        (booking_id,), commit=True
    )
    return ref


# ── Photographer profile update helpers ───────────────────────

def update_photographer(pid, updates):
    execute_query("""
        UPDATE photographer_profiles
        SET bio=%s, location=%s, primary_specialty=%s,
            price_per_hour=%s, is_available=%s, response_time=%s
        WHERE id=%s
    """, (
        updates.get("bio") or None,
        updates.get("location") or None,
        updates.get("specialty"),
        float(updates.get("price_per_hour", 0)),
        1 if updates.get("available") else 0,
        updates.get("response_time") or None,
        pid,
    ), commit=True)
    execute_query(
        "UPDATE users SET first_name=%s, last_name=%s WHERE id=(SELECT user_id FROM photographer_profiles WHERE id=%s)",
        (updates.get("first_name", ""), updates.get("last_name", ""), pid), commit=True
    )
    return True


def add_service(pid, service):
    execute_query("""
        INSERT INTO services (photographer_id, name, description, duration, price, is_active, sort_order)
        VALUES (%s,%s,%s,%s,%s,1,0)
    """, (pid, service["name"], service.get("description") or None,
          service["duration"], float(service["price"])), commit=True)
    return True


def remove_service(pid, svc_id):
    execute_query(
        "UPDATE services SET is_active=0 WHERE id=%s AND photographer_id=%s",
        (svc_id, pid), commit=True
    )
    return True


def add_portfolio_photo(pid, url, caption=""):
    execute_query(
        "INSERT INTO portfolio_photos (photographer_id, image_url, caption) VALUES (%s,%s,%s)",
        (pid, url, caption or None), commit=True
    )
    return True


def remove_portfolio_photo(pid, idx):
    photos = execute_query(
        "SELECT id FROM portfolio_photos WHERE photographer_id=%s ORDER BY sort_order, uploaded_at",
        (pid,), fetch=True
    ) or []
    if 0 <= idx < len(photos):
        execute_query(
            "DELETE FROM portfolio_photos WHERE id=%s",
            (photos[idx]["id"],), commit=True
        )
        return True
    return False
