"""
models/hospital.py
Corresponds to 'Hospital' in the class diagram.
"""

from models.db import get_connection


class Hospital:
    def __init__(self, hospital_id, name, available_beds):
        self.hospital_id = hospital_id
        self.name = name
        self.available_beds = available_beds

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM hospitals").fetchall()
        conn.close()
        return rows

    def __repr__(self):
        return f"<Hospital #{self.hospital_id} {self.name} beds={self.available_beds}>"
