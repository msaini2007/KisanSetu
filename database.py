import os
import sqlite3
import threading
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

DATABASE_PATH = os.getenv("KISANSETU_DB_PATH", "kisansetu.db")

_SCHEMA_READY = False
_SCHEMA_LOCK = threading.Lock()

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS farmers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    mobile TEXT NOT NULL,
    farmer_id TEXT,
    crop TEXT NOT NULL,
    quantity REAL NOT NULL,
    slot TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    bank_name TEXT,
    account_holder TEXT,
    account_number TEXT,
    ifsc_code TEXT,
    tracking_id TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS shipment_tracking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL UNIQUE REFERENCES farmers(token) ON DELETE CASCADE,
    tracking_id TEXT NOT NULL UNIQUE,
    stage TEXT NOT NULL DEFAULT 'At Procurement Centre',
    location_name TEXT NOT NULL DEFAULT 'Procurement Centre',
    latitude REAL,
    longitude REAL,
    accuracy REAL,
    last_updated TEXT,
    gps_active INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tracking_updates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL REFERENCES farmers(token) ON DELETE CASCADE,
    stage TEXT,
    location_name TEXT,
    latitude REAL,
    longitude REAL,
    accuracy REAL,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS farmer_effort (
    token TEXT PRIMARY KEY REFERENCES farmers(token) ON DELETE CASCADE,
    visit_count INTEGER NOT NULL DEFAULT 1,
    first_registered_at TEXT,
    first_quality_at TEXT,
    last_updated TEXT
);

CREATE TABLE IF NOT EXISTS lot_trace (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL REFERENCES farmers(token) ON DELETE CASCADE,
    step_key TEXT NOT NULL,
    step_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',
    detail TEXT,
    updated_at TEXT,
    UNIQUE(token, step_key)
);

CREATE TABLE IF NOT EXISTS rejection_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL REFERENCES farmers(token) ON DELETE CASCADE,
    reason TEXT NOT NULL,
    guidance TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_state (
    state_key TEXT PRIMARY KEY,
    current_queue_token INTEGER NOT NULL DEFAULT 97,
    next_token_number INTEGER NOT NULL DEFAULT 101,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_farmers_created_at ON farmers(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_farmers_mobile ON farmers(mobile);
CREATE INDEX IF NOT EXISTS idx_tracking_updates_token ON tracking_updates(token, id DESC);
CREATE INDEX IF NOT EXISTS idx_lot_trace_token ON lot_trace(token, id);
CREATE INDEX IF NOT EXISTS idx_rejections_token ON rejection_records(token, id DESC);

INSERT OR IGNORE INTO app_state
    (state_key, current_queue_token, next_token_number, updated_at)
VALUES ('global', 97, 101, CURRENT_TIMESTAMP);
"""


class CursorAdapter:
    def __init__(self, cursor):
        self._cursor = cursor

    def execute(self, sql, params=None):
        if "SELECT current_database(), current_timestamp" in sql:
            sql = "SELECT 'KisanSetu SQLite', CURRENT_TIMESTAMP"
        self._cursor.execute(sql, params or ())
        return self

    def executemany(self, sql, params_seq):
        self._cursor.executemany(sql, params_seq)
        return self

    def fetchone(self):
        row = self._cursor.fetchone()
        return tuple(row) if row is not None else None

    def fetchall(self):
        return [tuple(row) for row in self._cursor.fetchall()]

    def fetchmany(self, size=None):
        rows = self._cursor.fetchmany(size) if size is not None else self._cursor.fetchmany()
        return [tuple(row) for row in rows]

    def __iter__(self):
        return iter(self.fetchall())

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def __getattr__(self, name):
        return getattr(self._cursor, name)


class DatabaseConnection:
    def __init__(self, raw):
        self._raw = raw
        self.backend = "sqlite"

    def execute(self, sql, params=None):
        if "SELECT current_database(), current_timestamp" in sql:
            sql = "SELECT 'KisanSetu SQLite', CURRENT_TIMESTAMP"
        return CursorAdapter(self._raw.execute(sql, params or ()))

    def cursor(self, *args, **kwargs):
        return CursorAdapter(self._raw.cursor(*args, **kwargs))

    def commit(self):
        return self._raw.commit()

    def rollback(self):
        return self._raw.rollback()

    def close(self):
        return self._raw.close()

    def __getattr__(self, name):
        return getattr(self._raw, name)


def db():
    global _SCHEMA_READY
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    if not _SCHEMA_READY:
        with _SCHEMA_LOCK:
            if not _SCHEMA_READY:
                conn.executescript(SCHEMA_SQL)
                conn.commit()
                _SCHEMA_READY = True
    seed_demo_data(conn)
    return DatabaseConnection(conn)


def seed_demo_data(conn):
    """Create realistic, clearly labeled demo records for first-run usability."""
    if conn.execute("SELECT 1 FROM farmers LIMIT 1").fetchone():
        return

    demo_farmers = [
        ("P101", "Ramesh Kumar", "9876543210", "FAR-101", "Wheat", 18.5,
         "10:00 AM - 11:00 AM", "Booking Confirmed", "Demo State Bank",
         "Ramesh Kumar", "123456789012", "SBIN0001234", "KG-P101"),
        ("P102", "Sunita Devi", "9876543211", "FAR-102", "Rice", 12.0,
         "11:00 AM - 12:00 PM", "Quality Checked", "Demo Cooperative Bank",
         "Sunita Devi", "123456789013", "SBIN0001235", "KG-P102"),
        ("P103", "Aman Singh", "9876543212", "FAR-103", "Maize", 21.25,
         "01:00 PM - 02:00 PM", "Rejected", "Demo State Bank",
         "Aman Singh", "123456789014", "SBIN0001236", "KG-P103"),
    ]

    now = datetime.now().isoformat()
    for farmer in demo_farmers:
        token = farmer[0]
        conn.execute(
            """INSERT OR IGNORE INTO farmers
               (token,name,mobile,farmer_id,crop,quantity,slot,status,created_at,
                bank_name,account_holder,account_number,ifsc_code,tracking_id)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (*farmer[:8], now, *farmer[8:]),
        )
        stage = "Quality Check" if token == "P102" else (
            "At Procurement Centre" if token == "P101" else "Quality Check"
        )
        conn.execute(
            """INSERT OR IGNORE INTO shipment_tracking
               (token,tracking_id,stage,location_name,last_updated,gps_active)
               VALUES (?,?,?,?,?,0)""",
            (token, f"KG-{token}", stage, "Procurement Centre", now),
        )
        conn.execute(
            """INSERT OR IGNORE INTO farmer_effort
               (token,visit_count,first_registered_at,first_quality_at,last_updated)
               VALUES (?,?,?,?,?)""",
            (token, 1, now, now if token != "P101" else None, now),
        )
        lot_rows = [
            (token, "farmer", "Farmer Registration", "Completed", "Digital registration created", now),
            (token, "quality", "Quality Check",
             "Rejected" if token == "P103" else ("Completed" if token == "P102" else "Pending"),
             "Moisture level outside acceptable range" if token == "P103" else "Quality check recorded",
             now),
            (token, "procurement", "Procurement", "Pending", "Awaiting procurement", now),
            (token, "payment", "Payment", "Pending", "Awaiting payment", now),
        ]
        conn.executemany(
            """INSERT OR IGNORE INTO lot_trace
               (token,step_key,step_name,status,detail,updated_at)
               VALUES (?,?,?,?,?,?)""",
            lot_rows,
        )
        conn.execute(
            """INSERT OR IGNORE INTO tracking_updates
               (token,stage,location_name,updated_at)
               VALUES (?,?,?,?)""",
            (token, stage, "Procurement Centre", now),
        )

    conn.execute(
        """INSERT OR IGNORE INTO rejection_records
           (token,reason,guidance,created_at)
           VALUES ('P103','Excess moisture in the grain','Dry the lot and bring a correctly dried sample for re-inspection.',?)""",
        (now,),
    )
    conn.execute(
        "UPDATE app_state SET next_token_number=104, updated_at=? WHERE state_key='global'",
        (now,),
    )
    conn.commit()


def allocate_token_number(conn):
    with conn.cursor() as cur:
        cur.execute(
            """UPDATE app_state
               SET next_token_number = MAX(
                   next_token_number,
                   COALESCE((SELECT MAX(CAST(SUBSTR(token, 2) AS INTEGER)) + 1
                             FROM farmers WHERE SUBSTR(token, 1, 1) = 'P'), 101)
               ),
               updated_at = ?
               WHERE state_key = 'global'""",
            (datetime.now().isoformat(),),
        )
        cur.execute(
            """UPDATE app_state
               SET next_token_number = next_token_number + 1,
                   updated_at = ?
               WHERE state_key = 'global'""",
            (datetime.now().isoformat(),),
        )
        cur.execute("SELECT next_token_number - 1 FROM app_state WHERE state_key='global'")
        row = cur.fetchone()
    if not row:
        raise RuntimeError("KisanSetu app state is not initialized.")
    conn.commit()
    return int(row[0])


def get_current_queue_token(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT current_queue_token FROM app_state WHERE state_key='global'")
        row = cur.fetchone()
    return int(row[0]) if row else 97


def advance_queue_token(conn):
    with conn.cursor() as cur:
        cur.execute(
            """UPDATE app_state
               SET current_queue_token = MIN(999, current_queue_token + 1),
                   updated_at = ?
               WHERE state_key = 'global'""",
            (datetime.now().isoformat(),),
        )
        cur.execute("SELECT current_queue_token FROM app_state WHERE state_key='global'")
        row = cur.fetchone()
    if not row:
        raise RuntimeError("KisanSetu app state is not initialized.")
    conn.commit()
    return int(row[0])
