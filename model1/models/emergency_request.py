"""
models/emergency_request.py
Corresponds to 'Emergency_request' in the class diagram.
"""

from models.db import get_connection


class EmergencyRequest:
    def __init__(self, request_id, location, emergency_type, status,
                 transported_to=None, assigned_to=None, created_by=None):
        self.request_id = request_id
        self.location = location
        self.emergency_type = emergency_type
        self.status = status
        self.transported_to = transported_to
        self.assigned_to = assigned_to
        self.created_by = created_by

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute(
            """SELECT r.*, a.ambulance_id AS amb_id, h.name AS hospital_name
               FROM emergency_requests r
               LEFT JOIN ambulances a ON r.assigned_to = a.ambulance_id
               LEFT JOIN hospitals h ON r.transported_to = h.hospital_id
               ORDER BY r.created_at DESC"""
        ).fetchall()
        conn.close()
        return rows

    @staticmethod
    def set_transported_to(request_id, hospital_id):
        conn = get_connection()
        conn.execute(
            "UPDATE emergency_requests SET transported_to = ?, status = 'in_transit' WHERE request_id = ?",
            (hospital_id, request_id),
        )
        conn.commit()
        conn.close()

    def __repr__(self):
        return f"<Request #{self.request_id} {self.emergency_type} status={self.status}>"
