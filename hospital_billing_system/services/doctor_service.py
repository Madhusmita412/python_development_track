import json

from database.connection import Database
from models.hr import Doctor
from utils.validators import is_non_negative_number, is_valid_person_name, require


class DoctorService:
    def __init__(self):
        self.db = Database()

    def list_doctors(self, search: str = "") -> list[dict]:
        params: tuple = ()
        where = ""
        if search.strip():
            where = "WHERE e.full_name LIKE ? OR d.name LIKE ? OR doc.specialization LIKE ?"
            term = f"%{search.strip()}%"
            params = (term, term, term)
        rows = self.db.fetch_all(
            f"""
            SELECT doc.*, e.full_name, e.phone, e.email, d.name AS department_name
            FROM doctors doc
            JOIN employees e ON e.id = doc.employee_id
            LEFT JOIN departments d ON d.id = doc.department_id
            {where}
            ORDER BY e.full_name
            """,
            params,
        )
        return [Doctor.from_row(row).to_dict() for row in rows]

    def list_departments(self) -> list[dict]:
        return [dict(row) for row in self.db.fetch_all("SELECT * FROM departments ORDER BY name")]

    def create_doctor(self, data: dict) -> int:
        full_name = (data.get("full_name") or "").strip()
        require(is_valid_person_name(full_name), "Enter a valid doctor name.")
        require(is_non_negative_number(data.get("consultation_fee")), "Consultation fee must be zero or more.")
        require(is_non_negative_number(data.get("experience_years")), "Experience must be zero or more.")

        availability = json.dumps({"days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "hours": data.get("hours") or "09:00-17:00"})
        with self.db.transaction() as conn:
            employee = conn.execute(
                """
                INSERT INTO employees
                    (full_name, designation, department_id, phone, email, salary, status)
                VALUES (?, 'Doctor', ?, ?, ?, ?, 'Active')
                """,
                (
                    full_name,
                    data.get("department_id"),
                    (data.get("phone") or "").strip() or None,
                    (data.get("email") or "").strip() or None,
                    float(data.get("consultation_fee") or 0) * 100,
                ),
            )
            doctor = conn.execute(
                """
                INSERT INTO doctors
                    (employee_id, department_id, specialization, qualification,
                     experience_years, consultation_fee, availability)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    employee.lastrowid,
                    data.get("department_id"),
                    (data.get("specialization") or "").strip() or None,
                    (data.get("qualification") or "").strip() or None,
                    int(data.get("experience_years") or 0),
                    float(data.get("consultation_fee") or 0),
                    availability,
                ),
            )
            return doctor.lastrowid
