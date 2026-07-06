"""
models/user.py
Base class for every account type in the system.
"""

from models.db import get_connection


class User:
    def __init__(self, user_id, name, email, password, role):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password = password
        self.role = role

    @staticmethod
    def login(email, password):
        """Use case: Login. Returns the correct subclass instance, or None."""
        # Imported here (not at module top) to avoid circular imports between
        # user.py and the subclass files, which each import User from here.
        from models.drivers import Driver
        from models.operator import Operator
        from models.hospital_staff import HospitalStaff
        from models.administrator import Administrator

        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?", (email, password)
        ).fetchone()
        conn.close()

        if row is None:
            return None

        role = row["role"]
        if role == "driver":
            return Driver(row["user_id"], row["name"], row["email"], row["password"],
                           row["license_no"], row["status"])
        elif role == "operator":
            return Operator(row["user_id"], row["name"], row["email"], row["password"])
        elif role == "hospital_staff":
            return HospitalStaff(row["user_id"], row["name"], row["email"], row["password"])
        elif role == "admin":
            return Administrator(row["user_id"], row["name"], row["email"], row["password"])
        return None

    @staticmethod
    def get_by_id(user_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        conn.close()
        if row is None:
            return None
        return User.login(row["email"], row["password"])

    def logout(self):
        """Use case: Logout."""
        return f"{self.name} ({self.role}) has logged out."

    def __repr__(self):
        return f"<{self.__class__.__name__} id={self.user_id} name={self.name}>"
