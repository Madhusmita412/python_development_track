"""
=========================================================
MediCore ERP - Database Seeding
=========================================================
Bootstraps the roles every login depends on, one demo user per
role for the login screen's "Demo Credentials" panel, and just
enough demo clinical/pharmacy/room data that the dashboard and
every list screen has something real to show on first run -
including a deliberately low-stock medicine and a
near-expiry medicine so the Pharmacy alerts have something to
flag immediately.

Run directly (`python -m database.seed`) after `database.schema`
has created the tables. Safe to run more than once - it checks
whether `roles` already has rows and skips entirely if so.
"""

import json
from datetime import date, timedelta

from database.connection import Database
from utils.constants import ROLE_PERMISSIONS, Role
from utils.security import hash_password


class Seeder:
    _DEPARTMENTS = (
        ("General Medicine", "Primary care and internal medicine"),
        ("Cardiology", "Heart and cardiovascular care"),
        ("Orthopedics", "Bones, joints, and musculoskeletal care"),
        ("Pediatrics", "Child and adolescent healthcare"),
    )

    _DOCTORS = (
        # full_name, department, specialization, qualification, experience_years, consultation_fee
        ("Dr. Ananya Sharma", "General Medicine", "General Physician", "MBBS, MD", 10, 500),
        ("Dr. Rohan Mehta", "Cardiology", "Cardiologist", "MBBS, DM (Cardiology)", 15, 900),
        ("Dr. Kavita Iyer", "Orthopedics", "Orthopedic Surgeon", "MBBS, MS (Ortho)", 8, 700),
        ("Dr. Vikram Nair", "Pediatrics", "Pediatrician", "MBBS, MD (Pediatrics)", 12, 600),
    )

    _PATIENTS = (
        # full_name, age, gender, blood_group, phone
        ("Rahul Verma", 34, "Male", "B+", "9000000001"),
        ("Priya Nair", 28, "Female", "O+", "9000000002"),
        ("Arjun Singh", 52, "Male", "A+", "9000000003"),
        ("Sneha Kulkarni", 45, "Female", "AB+", "9000000004"),
        ("Mohammed Faisal", 61, "Male", "O-", "9000000005"),
        ("Divya Reddy", 19, "Female", "B-", "9000000006"),
    )

    _ROOMS = (
        # room_number, room_type, floor, daily_charge, status
        ("101", "General", "1", 1500, "Available"),
        ("102", "General", "1", 1500, "Occupied"),
        ("201", "Private", "2", 3500, "Available"),
        ("202", "Private", "2", 3500, "Available"),
        ("301", "ICU", "3", 8000, "Available"),
        ("401", "Deluxe", "4", 6000, "Available"),
    )

    _SUPPLIERS = (
        ("MedSupply India Pvt Ltd", "Suresh Kumar", "9123456780"),
        ("PharmaCare Distributors", "Neha Joshi", "9123456781"),
    )

    _MEDICINES = (
        # code, name, category, unit, price, quantity, reorder_level, days_to_expiry
        ("MED-001", "Paracetamol 500mg", "Analgesic", "tablet", 2.50, 500, 100, 400),
        ("MED-002", "Amoxicillin 250mg", "Antibiotic", "capsule", 6.00, 300, 100, 300),
        ("MED-003", "Cetirizine 10mg", "Antihistamine", "tablet", 3.00, 15, 20, 250),   # below reorder level
        ("MED-004", "Metformin 500mg", "Antidiabetic", "tablet", 4.50, 250, 60, 500),
        ("MED-005", "Atorvastatin 20mg", "Statin", "tablet", 8.00, 200, 50, 20),        # expiring soon
        ("MED-006", "Omeprazole 20mg", "Antacid", "capsule", 5.50, 350, 80, 600),
    )

    def __init__(self):
        self.db = Database()

    def run(self) -> None:
        if self.db.fetch_one("SELECT id FROM roles LIMIT 1"):
            print("Database already seeded - skipping.")
            return

        self._seed_roles()
        self._seed_departments()
        first_doctor_employee_id = self._seed_employees_and_doctors()
        self._seed_users(first_doctor_employee_id)
        self._seed_patients()
        self._seed_rooms()
        supplier_ids = self._seed_suppliers()
        self._seed_medicines_and_inventory(supplier_ids)
        print("Database seeded: roles, demo users, doctors, patients, rooms, and pharmacy stock.")

    # ---------------------------------------------------
    # Roles
    # ---------------------------------------------------

    def _seed_roles(self) -> None:
        for role in Role:
            permissions_json = json.dumps([perm.value for perm in ROLE_PERMISSIONS[role]])
            self.db.execute(
                "INSERT INTO roles (role_name, description, permissions) VALUES (?, ?, ?)",
                (role.value, f"{role.value} - standard access", permissions_json),
            )

    def _role_id(self, role: Role) -> int:
        return self.db.fetch_one("SELECT id FROM roles WHERE role_name = ?", (role.value,))["id"]

    # ---------------------------------------------------
    # Departments
    # ---------------------------------------------------

    def _seed_departments(self) -> None:
        for name, description in self._DEPARTMENTS:
            self.db.execute(
                "INSERT INTO departments (name, description) VALUES (?, ?)",
                (name, description),
            )

    def _department_id(self, name: str) -> int:
        return self.db.fetch_one("SELECT id FROM departments WHERE name = ?", (name,))["id"]

    # ---------------------------------------------------
    # Employees & Doctors
    # ---------------------------------------------------

    def _seed_employees_and_doctors(self) -> int:
        """Returns the employee_id of the first demo doctor so the
        'doctor' demo login can be linked to a real doctor record."""
        first_employee_id = None

        for index, (full_name, department_name, specialization, qualification, experience, fee) in enumerate(
            self._DOCTORS
        ):
            department_id = self._department_id(department_name)
            phone = f"98765{10000 + index * 111}"
            joined_on = date.today().replace(year=date.today().year - experience)

            employee_id = self.db.execute(
                """
                INSERT INTO employees
                    (full_name, designation, department_id, phone, email, date_of_joining, salary, status)
                VALUES (?, 'Doctor', ?, ?, ?, ?, ?, 'Active')
                """,
                (full_name, department_id, phone, _slug_email(full_name), joined_on.isoformat(), fee * 100),
            )
            self.db.execute(
                """
                INSERT INTO doctors
                    (employee_id, department_id, specialization, qualification,
                     experience_years, consultation_fee, availability)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    employee_id,
                    department_id,
                    specialization,
                    qualification,
                    experience,
                    fee,
                    json.dumps({"days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "hours": "09:00-17:00"}),
                ),
            )
            doctor_id = self.db.fetch_one("SELECT id FROM doctors WHERE employee_id = ?", (employee_id,))["id"]
            self.db.execute(
                "UPDATE departments SET head_doctor_id = ? WHERE id = ? AND head_doctor_id IS NULL",
                (doctor_id, department_id),
            )

            if first_employee_id is None:
                first_employee_id = employee_id

        return first_employee_id

    # ---------------------------------------------------
    # Users (login accounts - one per role, for the Demo Credentials panel)
    # ---------------------------------------------------

    def _seed_users(self, doctor_employee_id: int) -> None:
        demo_accounts = (
            # username, password, full_name, role, employee_id
            ("admin", "admin123", "System Administrator", Role.ADMINISTRATOR, None),
            ("reception", "reception123", "Reception Desk", Role.RECEPTIONIST, None),
            ("doctor", "doctor123", "Dr. Ananya Sharma", Role.DOCTOR, doctor_employee_id),
            ("pharmacist", "pharma123", "Pharmacy Desk", Role.PHARMACIST, None),
            ("accountant", "accountant123", "Accounts Desk", Role.ACCOUNTANT, None),
        )
        for username, password, full_name, role, employee_id in demo_accounts:
            self.db.execute(
                """
                INSERT INTO users (username, password_hash, full_name, email, role_id, employee_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (username, hash_password(password), full_name, _slug_email(full_name), self._role_id(role), employee_id),
            )

    # ---------------------------------------------------
    # Patients
    # ---------------------------------------------------

    def _seed_patients(self) -> None:
        for index, (full_name, age, gender, blood_group, phone) in enumerate(self._PATIENTS, start=1):
            self.db.execute(
                """
                INSERT INTO patients
                    (patient_code, full_name, age, gender, blood_group, phone, email, address)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (f"PAT-{index:06d}", full_name, age, gender, blood_group, phone, _slug_email(full_name), "Address on file"),
            )

    # ---------------------------------------------------
    # Rooms
    # ---------------------------------------------------

    def _seed_rooms(self) -> None:
        occupant = self.db.fetch_one("SELECT id FROM patients ORDER BY id LIMIT 1")
        for room_number, room_type, floor, daily_charge, status in self._ROOMS:
            current_patient_id = occupant["id"] if status == "Occupied" and occupant else None
            self.db.execute(
                """
                INSERT INTO rooms (room_number, room_type, floor, daily_charge, status, current_patient_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (room_number, room_type, floor, daily_charge, status, current_patient_id),
            )

    # ---------------------------------------------------
    # Suppliers, Medicines & Inventory
    # ---------------------------------------------------

    def _seed_suppliers(self) -> dict[str, int]:
        ids = {}
        for name, contact_person, phone in self._SUPPLIERS:
            supplier_id = self.db.execute(
                "INSERT INTO suppliers (name, contact_person, phone, email) VALUES (?, ?, ?, ?)",
                (name, contact_person, phone, _slug_email(name)),
            )
            ids[name] = supplier_id
        return ids

    def _seed_medicines_and_inventory(self, supplier_ids: dict[str, int]) -> None:
        supplier_cycle = list(supplier_ids.values())
        for index, (code, name, category, unit, price, quantity, reorder_level, days_to_expiry) in enumerate(
            self._MEDICINES
        ):
            supplier_id = supplier_cycle[index % len(supplier_cycle)]
            medicine_id = self.db.execute(
                "INSERT INTO medicines (medicine_code, name, category, unit, price, supplier_id) VALUES (?, ?, ?, ?, ?, ?)",
                (code, name, category, unit, price, supplier_id),
            )
            expiry_date = (date.today() + timedelta(days=days_to_expiry)).isoformat()
            self.db.execute(
                """
                INSERT INTO inventory (medicine_id, batch_number, quantity, reorder_level, expiry_date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (medicine_id, f"BATCH-{code}", quantity, reorder_level, expiry_date),
            )


def _slug_email(full_name: str) -> str:
    """Deterministic demo email from a display name, e.g.
    'Dr. Ananya Sharma' -> 'ananya.sharma@medicore.test'."""
    slug = full_name.lower().replace("dr.", "").strip()
    slug = "".join(ch if ch.isalnum() else "." for ch in slug)
    while ".." in slug:
        slug = slug.replace("..", ".")
    return f"{slug.strip('.')}@medicore.test"


if __name__ == "__main__":
    Seeder().run()
