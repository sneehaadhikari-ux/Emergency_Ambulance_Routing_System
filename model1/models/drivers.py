"""
models/drivers.py
Corresponds to 'Driver' in the class diagram.
"""

from models.db import get_connection
from models.user import User


class Driver(User):
    def __init__(self, user_id, name, email, password, license_no, status):
        super().__init__(user_id, name, email, password, "driver")
        self.license_no = license_no
        self.status = status

    def update_status(self, new_status):
        """Use case: Update Status."""
        if new_status not in ("available", "busy", "offline"):
            raise ValueError("status must be 'available', 'busy', or 'offline'")
        conn = get_connection()
        conn.execute("UPDATE users SET status = ? WHERE user_id = ?", (new_status, self.user_id))
        conn.commit()
        conn.close()
        self.status = new_status

    def view_route(self):
        """Use case: View Route. Returns (ambulance_row, request_row)."""
        conn = get_connection()
        ambulance = conn.execute(
            "SELECT * FROM ambulances WHERE driver_id = ?", (self.user_id,)
        ).fetchone()

        request = None
        if ambulance is not None:
            request = conn.execute(
                """SELECT * FROM emergency_requests
                   WHERE assigned_to = ? AND status IN ('assigned', 'in_transit')
                   ORDER BY created_at DESC LIMIT 1""",
                (ambulance["ambulance_id"],),
            ).fetchone()
        conn.close()
        return ambulance, request
