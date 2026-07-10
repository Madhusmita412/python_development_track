"""
=========================================================
MediCore ERP - Pharmacy Models
=========================================================
Dataclasses over `suppliers`, `medicines`, and `inventory`.
InventoryBatch carries the two alert predicates (low stock,
expiring soon) as properties, so pharmacy_service and the UI
both read the same definition instead of re-deriving it.
"""

from dataclasses import dataclass
from typing import Any

from utils.constants import EXPIRY_ALERT_DAYS
from utils.formatters import days_until


@dataclass
class Supplier:
    id: int
    name: str
    contact_person: str | None
    phone: str | None
    email: str | None
    address: str | None

    @classmethod
    def from_row(cls, row: Any) -> "Supplier":
        return cls(
            id=row["id"],
            name=row["name"],
            contact_person=row["contact_person"],
            phone=row["phone"],
            email=row["email"],
            address=row["address"],
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "contact_person": self.contact_person,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
        }


@dataclass
class Medicine:
    id: int
    medicine_code: str
    name: str
    category: str | None
    unit: str
    price: float
    supplier_id: int | None
    supplier_name: str | None = None  # populated when the query JOINs suppliers

    @classmethod
    def from_row(cls, row: Any) -> "Medicine":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            medicine_code=row["medicine_code"],
            name=row["name"],
            category=row["category"],
            unit=row["unit"],
            price=row["price"],
            supplier_id=row["supplier_id"],
            supplier_name=row["supplier_name"] if "supplier_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "medicine_code": self.medicine_code,
            "name": self.name,
            "category": self.category,
            "unit": self.unit,
            "price": self.price,
            "supplier_id": self.supplier_id,
            "supplier_name": self.supplier_name,
        }


@dataclass
class InventoryBatch:
    id: int
    medicine_id: int
    batch_number: str | None
    quantity: int
    reorder_level: int
    expiry_date: str | None
    received_date: str
    medicine_name: str | None = None  # populated when the query JOINs medicines

    @classmethod
    def from_row(cls, row: Any) -> "InventoryBatch":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            medicine_id=row["medicine_id"],
            batch_number=row["batch_number"],
            quantity=row["quantity"],
            reorder_level=row["reorder_level"],
            expiry_date=row["expiry_date"],
            received_date=row["received_date"],
            medicine_name=row["medicine_name"] if "medicine_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "medicine_id": self.medicine_id,
            "batch_number": self.batch_number,
            "quantity": self.quantity,
            "reorder_level": self.reorder_level,
            "expiry_date": self.expiry_date,
            "received_date": self.received_date,
            "medicine_name": self.medicine_name,
            "is_low_stock": self.is_low_stock,
            "is_expiring_soon": self.is_expiring_soon,
        }

    @property
    def is_low_stock(self) -> bool:
        return self.quantity < self.reorder_level

    @property
    def is_expiring_soon(self) -> bool:
        if not self.expiry_date:
            return False
        return days_until(self.expiry_date) <= EXPIRY_ALERT_DAYS


if __name__ == "__main__":
    from database.connection import Database

    db = Database()

    supplier_row = db.fetch_one("SELECT * FROM suppliers WHERE name = ?", ("PharmaCare Distributors",))
    supplier = Supplier.from_row(supplier_row)
    assert supplier.contact_person == "Neha Joshi"
    print("Supplier model OK:", supplier.to_dict())

    medicine_row = db.fetch_one(
        """
        SELECT m.*, s.name AS supplier_name
        FROM medicines m
        JOIN suppliers s ON s.id = m.supplier_id
        WHERE m.medicine_code = ?
        """,
        ("MED-003",),
    )
    medicine = Medicine.from_row(medicine_row)
    assert medicine.name == "Cetirizine 10mg"
    print("Medicine model OK:", medicine.to_dict())

    low_stock_row = db.fetch_one(
        """
        SELECT i.*, m.name AS medicine_name
        FROM inventory i
        JOIN medicines m ON m.id = i.medicine_id
        WHERE m.medicine_code = ?
        """,
        ("MED-003",),
    )
    low_stock_batch = InventoryBatch.from_row(low_stock_row)
    assert low_stock_batch.is_low_stock is True
    print("Low-stock InventoryBatch OK:", low_stock_batch.to_dict())

    expiring_row = db.fetch_one(
        """
        SELECT i.*, m.name AS medicine_name
        FROM inventory i
        JOIN medicines m ON m.id = i.medicine_id
        WHERE m.medicine_code = ?
        """,
        ("MED-005",),
    )
    expiring_batch = InventoryBatch.from_row(expiring_row)
    assert expiring_batch.is_expiring_soon is True
    print("Expiring-soon InventoryBatch OK:", expiring_batch.to_dict())
