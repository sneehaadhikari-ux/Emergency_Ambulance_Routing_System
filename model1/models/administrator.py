"""
models/administrator.py
Corresponds to 'Administrator' in the class diagram.
"""

from models.db import get_connection
from models.user import User


class Administrator(User):
    def __init__(self, user_id, name, email, password):
        super().__init__(user_id, name, email, password, "admin")

    def manage_users(self, action, **kwargs):
        """
        Use case: Manage Users.
        action: 'list' | 'add' | 'remove'
        """
        conn = get_connection()

        if action == "list":
            rows = conn.execute("SELECT user_id, name, email, role FROM users").fetchall()
            conn.close()
            return rows

        elif action == "add":
            conn.execute(
                """INSERT INTO users (name, email, password, role, license_no, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    kwargs["name"],
                    kwargs["email"],
                    kwargs["password"],
                    kwargs["role"],
                    kwargs.get("license_no"),
                    "offline" if kwargs["role"] == "driver" else None,
                ),
            )
            conn.commit()
            conn.close()

        elif action == "remove":
            conn.execute("DELETE FROM users WHERE user_id = ?", (kwargs["user_id"],))
            conn.commit()
            conn.close()

        else:
            conn.close()
            raise ValueError("action must be 'list', 'add', or 'remove'")
