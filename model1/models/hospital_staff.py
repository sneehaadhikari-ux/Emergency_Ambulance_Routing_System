"""
models/hospital_staff.py
Corresponds to 'Hospital_Staff' in the class diagram.
"""

from models.db import get_connection
from models.user import User


class HospitalStaff(User):
    def __init__(self, user_id, name, email, password):
        super().__init__(user_id, name, email, password, "hospital_staff")

    def update_hospital_capacity(self, hospital_id, available_beds):
        """Use case: Update Hospital Capacity."""
        conn = get_connection()
        conn.execute(
            "UPDATE hospitals SET available_beds = ? WHERE hospital_id = ?",
            (available_beds, hospital_id),
        )
        conn.commit()
        conn.close()
