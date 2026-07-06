"""
models/ambulance.py
Corresponds to 'Ambulance' in the class diagram.
"""

from models.db import get_connection


class Ambulance:
    def __init__(self, ambulance_id, location, availability, driver_id=None):
        self.ambulance_id = ambulance_id
        self.location = location
        self.availability = availability
        self.driver_id = driver_id

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute(
            """SELECT a.*, u.name AS driver_name FROM ambulances a
               LEFT JOIN users u ON a.driver_id = u.user_id"""
        ).fetchall()
        conn.close()
        return rows

    @staticmethod
    def get_available():
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM ambulances WHERE availability = 'available'"
        ).fetchall()
        conn.close()
        return rows

    def __repr__(self):
        return f"<Ambulance #{self.ambulance_id} {self.availability}>"
