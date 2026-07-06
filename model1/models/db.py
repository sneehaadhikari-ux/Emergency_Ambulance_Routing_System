"""
models/db.py
SQLite connection helper, schema, and seed data for the
Emergency Ambulance Routing System.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ears.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT NOT NULL,
    email        TEXT NOT NULL UNIQUE,
    password     TEXT NOT NULL,
    role         TEXT NOT NULL CHECK(role IN ('driver','operator','hospital_staff','admin')),
    license_no   TEXT,
    status       TEXT DEFAULT 'offline'
);

CREATE TABLE IF NOT EXISTS hospitals (
    hospital_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    available_beds  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS ambulances (
    ambulance_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    location      TEXT NOT NULL,
    availability  TEXT NOT NULL DEFAULT 'available' CHECK(availability IN ('available','dispatched','maintenance')),
    driver_id     INTEGER REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS emergency_requests (
    request_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    location        TEXT NOT NULL,
    emergency_type  TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','assigned','in_transit','completed')),
    transported_to  INTEGER REFERENCES hospitals(hospital_id) ON DELETE SET NULL,
    assigned_to     INTEGER REFERENCES ambulances(ambulance_id) ON DELETE SET NULL,
    created_by      INTEGER REFERENCES users(user_id) ON DELETE SET NULL,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def init_db(seed=True):
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()

    if seed:
        cur = conn.execute("SELECT COUNT(*) AS c FROM users")
        if cur.fetchone()["c"] == 0:
            _seed_data(conn)

    conn.close()


def _seed_data(conn):
    users = [
        ("Alice Admin", "admin@ears.com", "admin123", "admin", None, None),
        ("Oscar Operator", "operator@ears.com", "op123", "operator", None, None),
        ("Danny Driver", "driver1@ears.com", "drv123", "driver", "LIC-1001", "available"),
        ("Diana Driver", "driver2@ears.com", "drv456", "driver", "LIC-1002", "available"),
        ("Helen Staff", "staff@ears.com", "staff123", "hospital_staff", None, None),
    ]
    conn.executemany(
        """INSERT INTO users (name, email, password, role, license_no, status)
           VALUES (?, ?, ?, ?, ?, ?)""",
        users,
    )

    hospitals = [
        ("City General Hospital", 12),
        ("St. Mary's Medical Center", 5),
    ]
    conn.executemany("INSERT INTO hospitals (name, available_beds) VALUES (?, ?)", hospitals)

    ambulances = [
        ("Downtown Depot", "available", 3),
        ("North Depot", "available", 4),
    ]
    conn.executemany(
        "INSERT INTO ambulances (location, availability, driver_id) VALUES (?, ?, ?)",
        ambulances,
    )

    conn.commit()
