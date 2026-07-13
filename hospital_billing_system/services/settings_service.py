from database.connection import Database
from utils.validators import ValidationError, is_non_negative_number, is_not_empty, require


class SettingsService:
    def __init__(self):
        self.db = Database()

    def get_settings(self) -> dict:
        row = self.db.fetch_one("SELECT * FROM hospital_settings WHERE id = 1")
        return dict(row) if row else {}

    def update_settings(self, data: dict) -> None:
        hospital_name = (data.get("hospital_name") or "").strip()
        tax_percent_default = data.get("tax_percent_default")
        require(is_not_empty(hospital_name), "Hospital name is required.")
        require(is_non_negative_number(tax_percent_default), "Default tax percent must be zero or more.")

        self.db.execute(
            """
            UPDATE hospital_settings
            SET hospital_name = ?, address = ?, phone = ?, email = ?,
                tax_percent_default = ?, currency = ?
            WHERE id = 1
            """,
            (
                hospital_name,
                (data.get("address") or "").strip() or None,
                (data.get("phone") or "").strip() or None,
                (data.get("email") or "").strip() or None,
                float(tax_percent_default),
                (data.get("currency") or "INR").strip() or "INR",
            ),
        )

    def list_users(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT u.id, u.username, u.full_name, u.email, u.is_active, u.last_login,
                   r.role_name
            FROM users u
            JOIN roles r ON r.id = u.role_id
            ORDER BY u.username
            """
        )
        return [dict(row) for row in rows]

    def list_roles(self) -> list[dict]:
        return [dict(row) for row in self.db.fetch_all("SELECT * FROM roles ORDER BY role_name")]

    def set_user_active(self, user_id: int, is_active: bool) -> None:
        self.db.execute("UPDATE users SET is_active = ? WHERE id = ?", (int(is_active), user_id))
