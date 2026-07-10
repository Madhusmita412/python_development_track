from datetime import date

from database.connection import Database
from utils.constants import BillItemType, DEFAULT_TAX_PERCENT, PaymentMethod, PaymentStatus
from utils.validators import ValidationError, is_non_negative_number, require


class BillingService:
    def __init__(self):
        self.db = Database()

    def list_bills(self, search: str = "") -> list[dict]:
        params: tuple = ()
        where = ""
        if search.strip():
            where = "WHERE b.invoice_number LIKE ? OR p.full_name LIKE ?"
            term = f"%{search.strip()}%"
            params = (term, term)
        rows = self.db.fetch_all(
            f"""
            SELECT b.*, p.full_name AS patient_name, e.full_name AS doctor_name
            FROM bills b
            JOIN patients p ON p.id = b.patient_id
            LEFT JOIN doctors d ON d.id = b.doctor_id
            LEFT JOIN employees e ON e.id = d.employee_id
            {where}
            ORDER BY b.bill_date DESC, b.id DESC
            """,
            params,
        )
        return [dict(row) for row in rows]

    def list_medicines(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT m.*, COALESCE(SUM(i.quantity), 0) AS stock
            FROM medicines m
            LEFT JOIN inventory i ON i.medicine_id = m.id
            GROUP BY m.id
            ORDER BY m.name
            """
        )
        return [dict(row) for row in rows]

    def get_bill_items(self, bill_id: int) -> list[dict]:
        return [dict(row) for row in self.db.fetch_all("SELECT * FROM bill_items WHERE bill_id = ? ORDER BY id", (bill_id,))]

    def create_bill(
        self,
        patient_id: int,
        doctor_id: int | None,
        items: list[dict],
        tax_percent: float = DEFAULT_TAX_PERCENT,
        discount_percent: float = 0,
        amount_paid: float = 0,
        payment_method: str = PaymentMethod.CASH.value,
        created_by: int | None = None,
    ) -> int:
        require(patient_id is not None, "Choose a patient.")
        require(items, "Add at least one bill item.")
        require(is_non_negative_number(tax_percent), "Tax must be zero or more.")
        require(is_non_negative_number(discount_percent), "Discount must be zero or more.")
        require(is_non_negative_number(amount_paid), "Amount paid must be zero or more.")

        normalized = [self._normalize_item(item) for item in items]
        subtotal = sum(item["total_price"] for item in normalized)
        tax_amount = subtotal * float(tax_percent) / 100
        discount_amount = subtotal * float(discount_percent) / 100
        grand_total = max(subtotal + tax_amount - discount_amount, 0)
        payment_status = self._payment_status(float(amount_paid), grand_total)
        invoice_number = self._next_invoice_number()

        with self.db.transaction() as conn:
            bill_cursor = conn.execute(
                """
                INSERT INTO bills
                    (invoice_number, patient_id, doctor_id, consultation_charge, medicine_charge,
                     lab_charge, room_charge, subtotal, tax_percent, tax_amount, discount_percent,
                     discount_amount, grand_total, payment_status, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    invoice_number,
                    patient_id,
                    doctor_id,
                    self._charge_total(normalized, BillItemType.CONSULTATION.value),
                    self._charge_total(normalized, BillItemType.MEDICINE.value),
                    self._charge_total(normalized, BillItemType.LAB_TEST.value),
                    self._charge_total(normalized, BillItemType.ROOM.value),
                    subtotal,
                    float(tax_percent),
                    tax_amount,
                    float(discount_percent),
                    discount_amount,
                    grand_total,
                    payment_status,
                    created_by,
                ),
            )
            bill_id = bill_cursor.lastrowid
            for item in normalized:
                conn.execute(
                    """
                    INSERT INTO bill_items (bill_id, item_type, description, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (bill_id, item["item_type"], item["description"], item["quantity"], item["unit_price"], item["total_price"]),
                )
                if item["item_type"] == BillItemType.MEDICINE.value and item.get("medicine_id"):
                    self._decrement_stock(conn, item["medicine_id"], item["quantity"])
            if amount_paid:
                conn.execute(
                    """
                    INSERT INTO payments (bill_id, amount, method, reference_number, status)
                    VALUES (?, ?, ?, ?, 'Success')
                    """,
                    (bill_id, float(amount_paid), payment_method, f"PAY-{invoice_number}"),
                )
            return bill_id

    def record_payment(self, bill_id: int, amount: float, method: str = PaymentMethod.CASH.value) -> None:
        require(is_non_negative_number(amount) and float(amount) > 0, "Payment amount must be greater than zero.")
        with self.db.transaction() as conn:
            conn.execute(
                "INSERT INTO payments (bill_id, amount, method, status) VALUES (?, ?, ?, 'Success')",
                (bill_id, float(amount), method),
            )
            bill = conn.execute("SELECT grand_total FROM bills WHERE id = ?", (bill_id,)).fetchone()
            paid = conn.execute("SELECT COALESCE(SUM(amount), 0) AS total FROM payments WHERE bill_id = ?", (bill_id,)).fetchone()
            conn.execute(
                "UPDATE bills SET payment_status = ? WHERE id = ?",
                (self._payment_status(paid["total"], bill["grand_total"]), bill_id),
            )

    def dashboard_stats(self) -> dict:
        row = self.db.fetch_one(
            """
            SELECT
                (SELECT COUNT(*) FROM patients) AS patients,
                (SELECT COUNT(*) FROM doctors) AS doctors,
                (SELECT COUNT(*) FROM bills) AS bills,
                (SELECT COALESCE(SUM(grand_total), 0) FROM bills) AS revenue,
                (SELECT COUNT(*) FROM inventory i WHERE i.quantity < i.reorder_level) AS low_stock
            """
        )
        return dict(row)

    def _normalize_item(self, item: dict) -> dict:
        quantity = int(item.get("quantity") or 1)
        unit_price = float(item.get("unit_price") or 0)
        require(quantity > 0, "Item quantity must be greater than zero.")
        require(unit_price >= 0, "Item price must be zero or more.")
        description = (item.get("description") or "").strip()
        require(bool(description), "Every bill item needs a description.")
        return {
            "item_type": item.get("item_type") or BillItemType.OTHER.value,
            "description": description,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_price": quantity * unit_price,
            "medicine_id": item.get("medicine_id"),
        }

    def _decrement_stock(self, conn, medicine_id: int, quantity: int) -> None:
        rows = conn.execute(
            "SELECT id, quantity FROM inventory WHERE medicine_id = ? AND quantity > 0 ORDER BY expiry_date, id",
            (medicine_id,),
        ).fetchall()
        remaining = quantity
        for row in rows:
            used = min(row["quantity"], remaining)
            conn.execute("UPDATE inventory SET quantity = quantity - ? WHERE id = ?", (used, row["id"]))
            remaining -= used
            if remaining == 0:
                return
        raise ValidationError("Insufficient medicine stock.")

    def _next_invoice_number(self) -> str:
        prefix = f"INV-{date.today():%Y%m%d}-"
        row = self.db.fetch_one(
            "SELECT invoice_number FROM bills WHERE invoice_number LIKE ? ORDER BY id DESC LIMIT 1",
            (f"{prefix}%",),
        )
        next_number = int(row["invoice_number"].split("-")[-1]) + 1 if row else 1
        return f"{prefix}{next_number:04d}"

    @staticmethod
    def _charge_total(items: list[dict], item_type: str) -> float:
        return sum(item["total_price"] for item in items if item["item_type"] == item_type)

    @staticmethod
    def _payment_status(amount_paid: float, grand_total: float) -> str:
        if amount_paid <= 0:
            return PaymentStatus.UNPAID.value
        if amount_paid < grand_total:
            return PaymentStatus.PARTIALLY_PAID.value
        return PaymentStatus.PAID.value
