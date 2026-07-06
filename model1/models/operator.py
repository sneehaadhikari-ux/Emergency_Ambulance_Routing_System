"""
models/operator.py
Corresponds to 'Operator' in the class diagram.
"""

from models.db import get_connection
from models.user import User


class Operator(User):
    def __init__(self, user_id, name, email, password):
        super().__init__(user_id, name, email, password, "operator")

    def manage_emergency_request(self, location, emergency_type):
        """Use case: Manage Emergency Request (create a new request)."""
        conn = get_connection()
        cur = conn.execute(
            """INSERT INTO emergency_requests (location, emergency_type, created_by)
               VALUES (?, ?, ?)""",
            (location, emergency_type, self.user_id),
        )
        conn.commit()
        request_id = cur.lastrowid
        conn.close()
        return request_id

    def assign_ambulance(self, request_id, ambulance_id):
        """Use case: Assign Ambulance."""
        conn = get_connection()
        ambulance = conn.execute(
            "SELECT * FROM ambulances WHERE ambulance_id = ?", (ambulance_id,)
        ).fetchone()
        if ambulance is None or ambulance["availability"] != "available":
            conn.close()
            return False, "That ambulance is not available for assignment."

        conn.execute(
            "UPDATE emergency_requests SET assigned_to = ?, status = 'assigned' WHERE request_id = ?",
            (ambulance_id, request_id),
        )
        conn.execute(
            "UPDATE ambulances SET availability = 'dispatched' WHERE ambulance_id = ?",
            (ambulance_id,),
        )
        conn.commit()
        conn.close()
        return True, f"Ambulance #{ambulance_id} assigned to request #{request_id}."

    def monitor_ambulance(self):
        """Use case: Monitor Ambulance."""
        conn = get_connection()
        rows = conn.execute(
            """SELECT a.ambulance_id, a.location, a.availability, u.name AS driver_name
               FROM ambulances a LEFT JOIN users u ON a.driver_id = u.user_id"""
        ).fetchall()
        conn.close()
        return rows
