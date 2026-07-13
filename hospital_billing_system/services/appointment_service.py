from database.connection import Database
from utils.constants import AppointmentStatus
from utils.formatters import today_str
from utils.validators import ValidationError, is_valid_date, require


class AppointmentService:
    def __init__(self):
        self.db = Database()

    def list_appointments(self, search: str = "", date_filter: str | None = None, doctor_id: int | None = None) -> list[dict]:
        clauses = []
        params: list = []
        if search.strip():
            clauses.append("(p.full_name LIKE ? OR e.full_name LIKE ? OR a.appointment_code LIKE ?)")
            term = f"%{search.strip()}%"
            params.extend([term, term, term])
        if date_filter:
            clauses.append("a.appointment_date = ?")
            params.append(date_filter)
        if doctor_id:
            clauses.append("a.doctor_id = ?")
            params.append(doctor_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self.db.fetch_all(
            f"""
            SELECT a.*, p.full_name AS patient_name, e.full_name AS doctor_name
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            JOIN employees e ON e.id = d.employee_id
            {where}
            ORDER BY a.appointment_date DESC, a.appointment_time DESC, a.id DESC
            """,
            tuple(params),
        )
        return [dict(row) for row in rows]

    def get_appointment(self, appointment_id: int) -> dict | None:
        row = self.db.fetch_one(
            """
            SELECT a.*, p.full_name AS patient_name, e.full_name AS doctor_name
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            JOIN employees e ON e.id = d.employee_id
            WHERE a.id = ?
            """,
            (appointment_id,),
        )
        return dict(row) if row else None

    def create_appointment(self, data: dict) -> int:
        patient_id = data.get("patient_id")
        doctor_id = data.get("doctor_id")
        appointment_date = (data.get("appointment_date") or "").strip()
        appointment_time = (data.get("appointment_time") or "").strip()
        reason = (data.get("reason") or "").strip() or None

        require(patient_id is not None, "Choose a patient.")
        require(doctor_id is not None, "Choose a doctor.")
        require(is_valid_date(appointment_date), "Enter a valid appointment date (YYYY-MM-DD).")
        require(bool(appointment_time), "Enter an appointment time.")

        clash = self.db.fetch_one(
            """
            SELECT id FROM appointments
            WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ?
              AND status = 'Scheduled'
            """,
            (doctor_id, appointment_date, appointment_time),
        )
        require(clash is None, "This doctor already has an appointment at that date and time.")

        appointment_code = self._next_appointment_code()
        return self.db.execute(
            """
            INSERT INTO appointments
                (appointment_code, patient_id, doctor_id, appointment_date, appointment_time, reason)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (appointment_code, patient_id, doctor_id, appointment_date, appointment_time, reason),
        )

    def update_status(self, appointment_id: int, status: str) -> None:
        require(status in {item.value for item in AppointmentStatus}, "Invalid appointment status.")
        self.db.execute("UPDATE appointments SET status = ? WHERE id = ?", (status, appointment_id))

    def delete_appointment(self, appointment_id: int) -> None:
        self.db.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))

    def upcoming_count(self) -> int:
        row = self.db.fetch_one(
            "SELECT COUNT(*) AS c FROM appointments WHERE appointment_date >= ? AND status = 'Scheduled'",
            (today_str(),),
        )
        return row["c"] if row else 0

    def _next_appointment_code(self) -> str:
        row = self.db.fetch_one("SELECT appointment_code FROM appointments ORDER BY id DESC LIMIT 1")
        next_number = 1
        if row and row["appointment_code"].startswith("APT-"):
            next_number = int(row["appointment_code"].split("-")[-1]) + 1
        return f"APT-{next_number:06d}"
