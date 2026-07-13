from database.connection import Database
from utils.constants import EXPIRY_ALERT_DAYS
from utils.formatters import today_str
from utils.validators import ValidationError, is_non_negative_number, is_not_empty, require


class PharmacyService:
    def __init__(self):
        self.db = Database()

    # ---------------------------------------------------
    # Suppliers
    # ---------------------------------------------------

    def list_suppliers(self) -> list[dict]:
        return [dict(row) for row in self.db.fetch_all("SELECT * FROM suppliers ORDER BY name")]

    def create_supplier(self, data: dict) -> int:
        name = (data.get("name") or "").strip()
        require(is_not_empty(name), "Supplier name is required.")
        return self.db.execute(
            "INSERT INTO suppliers (name, contact_person, phone, email, address) VALUES (?, ?, ?, ?, ?)",
            (
                name,
                (data.get("contact_person") or "").strip() or None,
                (data.get("phone") or "").strip() or None,
                (data.get("email") or "").strip() or None,
                (data.get("address") or "").strip() or None,
            ),
        )

    def delete_supplier(self, supplier_id: int) -> None:
        self.db.execute("DELETE FROM suppliers WHERE id = ?", (supplier_id,))

    # ---------------------------------------------------
    # Medicines
    # ---------------------------------------------------

    def list_medicines(self, search: str = "") -> list[dict]:
        params: tuple = ()
        where = ""
        if search.strip():
            where = "WHERE m.name LIKE ? OR m.medicine_code LIKE ? OR m.category LIKE ?"
            term = f"%{search.strip()}%"
            params = (term, term, term)
        rows = self.db.fetch_all(
            f"""
            SELECT m.*, s.name AS supplier_name, COALESCE(SUM(i.quantity), 0) AS stock,
                   MIN(i.expiry_date) AS earliest_expiry
            FROM medicines m
            LEFT JOIN suppliers s ON s.id = m.supplier_id
            LEFT JOIN inventory i ON i.medicine_id = m.id
            {where}
            GROUP BY m.id
            ORDER BY m.name
            """,
            params,
        )
        return [dict(row) for row in rows]

    def get_medicine(self, medicine_id: int) -> dict | None:
        row = self.db.fetch_one(
            """
            SELECT m.*, s.name AS supplier_name
            FROM medicines m
            LEFT JOIN suppliers s ON s.id = m.supplier_id
            WHERE m.id = ?
            """,
            (medicine_id,),
        )
        return dict(row) if row else None

    def create_medicine(self, data: dict) -> int:
        name = (data.get("name") or "").strip()
        require(is_not_empty(name), "Medicine name is required.")
        price = data.get("price")
        require(is_non_negative_number(price), "Price must be zero or more.")

        medicine_code = self._next_medicine_code()
        return self.db.execute(
            """
            INSERT INTO medicines (medicine_code, name, category, unit, price, supplier_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                medicine_code,
                name,
                (data.get("category") or "").strip() or None,
                (data.get("unit") or "tablet").strip() or "tablet",
                float(price),
                data.get("supplier_id") or None,
            ),
        )

    def update_medicine(self, medicine_id: int, data: dict) -> None:
        name = (data.get("name") or "").strip()
        require(is_not_empty(name), "Medicine name is required.")
        price = data.get("price")
        require(is_non_negative_number(price), "Price must be zero or more.")
        self.db.execute(
            """
            UPDATE medicines
            SET name = ?, category = ?, unit = ?, price = ?, supplier_id = ?
            WHERE id = ?
            """,
            (
                name,
                (data.get("category") or "").strip() or None,
                (data.get("unit") or "tablet").strip() or "tablet",
                float(price),
                data.get("supplier_id") or None,
                medicine_id,
            ),
        )

    def delete_medicine(self, medicine_id: int) -> None:
        self.db.execute("DELETE FROM medicines WHERE id = ?", (medicine_id,))

    # ---------------------------------------------------
    # Inventory
    # ---------------------------------------------------

    def list_inventory(self, medicine_id: int | None = None) -> list[dict]:
        params: tuple = ()
        where = ""
        if medicine_id is not None:
            where = "WHERE i.medicine_id = ?"
            params = (medicine_id,)
        rows = self.db.fetch_all(
            f"""
            SELECT i.*, m.name AS medicine_name, m.medicine_code
            FROM inventory i
            JOIN medicines m ON m.id = i.medicine_id
            {where}
            ORDER BY i.expiry_date IS NULL, i.expiry_date
            """,
            params,
        )
        return [dict(row) for row in rows]

    def add_stock(self, data: dict) -> int:
        medicine_id = data.get("medicine_id")
        quantity = data.get("quantity")
        require(medicine_id is not None, "Choose a medicine.")
        require(is_non_negative_number(quantity) and float(quantity) > 0, "Quantity must be greater than zero.")
        return self.db.execute(
            """
            INSERT INTO inventory (medicine_id, batch_number, quantity, reorder_level, expiry_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                medicine_id,
                (data.get("batch_number") or "").strip() or None,
                int(quantity),
                int(data.get("reorder_level") or 20),
                (data.get("expiry_date") or "").strip() or None,
            ),
        )

    def delete_batch(self, batch_id: int) -> None:
        self.db.execute("DELETE FROM inventory WHERE id = ?", (batch_id,))

    def low_stock_batches(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT i.*, m.name AS medicine_name, m.medicine_code
            FROM inventory i
            JOIN medicines m ON m.id = i.medicine_id
            WHERE i.quantity < i.reorder_level
            ORDER BY i.quantity ASC
            """
        )
        return [dict(row) for row in rows]

    def expiring_batches(self, within_days: int = EXPIRY_ALERT_DAYS) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT i.*, m.name AS medicine_name, m.medicine_code,
                   CAST(julianday(i.expiry_date) - julianday(?) AS INTEGER) AS days_left
            FROM inventory i
            JOIN medicines m ON m.id = i.medicine_id
            WHERE i.expiry_date IS NOT NULL
              AND julianday(i.expiry_date) - julianday(?) <= ?
            ORDER BY i.expiry_date ASC
            """,
            (today_str(), today_str(), within_days),
        )
        return [dict(row) for row in rows]

    def dashboard_stats(self) -> dict:
        row = self.db.fetch_one(
            """
            SELECT
                (SELECT COUNT(*) FROM medicines) AS total_medicines,
                (SELECT COUNT(*) FROM inventory i WHERE i.quantity < i.reorder_level) AS low_stock_count,
                (SELECT COALESCE(SUM(i.quantity), 0) FROM inventory i) AS total_units
            """
        )
        stats = dict(row) if row else {"total_medicines": 0, "low_stock_count": 0, "total_units": 0}
        stats["expiring_count"] = len(self.expiring_batches())
        return stats

    def _next_medicine_code(self) -> str:
        row = self.db.fetch_one("SELECT medicine_code FROM medicines ORDER BY id DESC LIMIT 1")
        next_number = 1
        if row and row["medicine_code"].startswith("MED-"):
            next_number = int(row["medicine_code"].split("-")[-1]) + 1
        return f"MED-{next_number:03d}"
