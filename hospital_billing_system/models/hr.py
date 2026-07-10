"""
=========================================================
MediCore ERP - HR Models
=========================================================
Dataclasses over `departments`, `employees`, and `doctors`.
Each `from_row` tolerates either a plain `SELECT * FROM <table>`
row or a row from a query that JOINs in a human-readable name
(e.g. department_name, head_doctor_name) - the extra field is
picked up when present and left None otherwise, so services can
choose the cheaper query when the extra name isn't needed.
"""

import json
from dataclasses import dataclass
from typing import Any


@dataclass
class Department:
    id: int
    name: str
    description: str | None
    head_doctor_id: int | None
    head_doctor_name: str | None = None  # populated when the query JOINs employees

    @classmethod
    def from_row(cls, row: Any) -> "Department":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            head_doctor_id=row["head_doctor_id"],
            head_doctor_name=row["head_doctor_name"] if "head_doctor_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "head_doctor_id": self.head_doctor_id,
            "head_doctor_name": self.head_doctor_name,
        }


@dataclass
class Employee:
    id: int
    full_name: str
    designation: str | None
    department_id: int | None
    phone: str | None
    email: str | None
    address: str | None
    date_of_joining: str | None
    salary: float
    status: str
    photo_path: str | None
    department_name: str | None = None  # populated when the query JOINs departments

    @classmethod
    def from_row(cls, row: Any) -> "Employee":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            full_name=row["full_name"],
            designation=row["designation"],
            department_id=row["department_id"],
            phone=row["phone"],
            email=row["email"],
            address=row["address"],
            date_of_joining=row["date_of_joining"],
            salary=row["salary"],
            status=row["status"],
            photo_path=row["photo_path"],
            department_name=row["department_name"] if "department_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "designation": self.designation,
            "department_id": self.department_id,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "date_of_joining": self.date_of_joining,
            "salary": self.salary,
            "status": self.status,
            "photo_path": self.photo_path,
            "department_name": self.department_name,
        }


@dataclass
class Doctor:
    id: int
    employee_id: int
    department_id: int | None
    specialization: str | None
    qualification: str | None
    experience_years: int
    consultation_fee: float
    availability: dict
    full_name: str | None = None  # populated when the query JOINs employees
    phone: str | None = None
    email: str | None = None
    department_name: str | None = None  # populated when the query JOINs departments

    @classmethod
    def from_row(cls, row: Any) -> "Doctor":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            employee_id=row["employee_id"],
            department_id=row["department_id"],
            specialization=row["specialization"],
            qualification=row["qualification"],
            experience_years=row["experience_years"],
            consultation_fee=row["consultation_fee"],
            availability=json.loads(row["availability"]) if row["availability"] else {},
            full_name=row["full_name"] if "full_name" in row_keys else None,
            phone=row["phone"] if "phone" in row_keys else None,
            email=row["email"] if "email" in row_keys else None,
            department_name=row["department_name"] if "department_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "department_id": self.department_id,
            "specialization": self.specialization,
            "qualification": self.qualification,
            "experience_years": self.experience_years,
            "consultation_fee": self.consultation_fee,
            "availability": self.availability,
            "full_name": self.full_name,
            "phone": self.phone,
            "email": self.email,
            "department_name": self.department_name,
        }


if __name__ == "__main__":
    from database.connection import Database

    db = Database()

    dept_row = db.fetch_one(
        """
        SELECT d.*, e.full_name AS head_doctor_name
        FROM departments d
        LEFT JOIN doctors doc ON doc.id = d.head_doctor_id
        LEFT JOIN employees e ON e.id = doc.employee_id
        WHERE d.name = ?
        """,
        ("Cardiology",),
    )
    department = Department.from_row(dept_row)
    assert department.name == "Cardiology"
    assert department.head_doctor_name == "Dr. Rohan Mehta"
    print("Department model OK:", department.to_dict())

    employee_row = db.fetch_one(
        """
        SELECT e.*, d.name AS department_name
        FROM employees e
        JOIN departments d ON d.id = e.department_id
        WHERE e.full_name = ?
        """,
        ("Dr. Ananya Sharma",),
    )
    employee = Employee.from_row(employee_row)
    assert employee.department_name == "General Medicine"
    print("Employee model OK:", employee.to_dict())

    doctor_row = db.fetch_one(
        """
        SELECT doc.*, e.full_name, e.phone, e.email, d.name AS department_name
        FROM doctors doc
        JOIN employees e ON e.id = doc.employee_id
        JOIN departments d ON d.id = doc.department_id
        WHERE e.full_name = ?
        """,
        ("Dr. Kavita Iyer",),
    )
    doctor = Doctor.from_row(doctor_row)
    assert doctor.specialization == "Orthopedic Surgeon"
    assert doctor.availability["hours"] == "09:00-17:00"
    print("Doctor model OK:", doctor.to_dict())
