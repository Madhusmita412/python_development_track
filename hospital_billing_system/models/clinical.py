"""
=========================================================
MediCore ERP - Clinical Models
=========================================================
Dataclasses over `appointments`, `rooms`, and `laboratory`.
Same JOIN-tolerant `from_row` pattern as the other models -
human-readable names (patient_name, doctor_name, ...) are
picked up when the query provides them, left None otherwise.
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class Appointment:
    id: int
    appointment_code: str
    patient_id: int
    doctor_id: int
    appointment_date: str
    appointment_time: str
    status: str
    reason: str | None
    created_at: str
    patient_name: str | None = None
    doctor_name: str | None = None

    @classmethod
    def from_row(cls, row: Any) -> "Appointment":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            appointment_code=row["appointment_code"],
            patient_id=row["patient_id"],
            doctor_id=row["doctor_id"],
            appointment_date=row["appointment_date"],
            appointment_time=row["appointment_time"],
            status=row["status"],
            reason=row["reason"],
            created_at=row["created_at"],
            patient_name=row["patient_name"] if "patient_name" in row_keys else None,
            doctor_name=row["doctor_name"] if "doctor_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "appointment_code": self.appointment_code,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "appointment_date": self.appointment_date,
            "appointment_time": self.appointment_time,
            "status": self.status,
            "reason": self.reason,
            "created_at": self.created_at,
            "patient_name": self.patient_name,
            "doctor_name": self.doctor_name,
        }


@dataclass
class Room:
    id: int
    room_number: str
    room_type: str
    floor: str | None
    daily_charge: float
    status: str
    current_patient_id: int | None
    current_patient_name: str | None = None

    @classmethod
    def from_row(cls, row: Any) -> "Room":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            room_number=row["room_number"],
            room_type=row["room_type"],
            floor=row["floor"],
            daily_charge=row["daily_charge"],
            status=row["status"],
            current_patient_id=row["current_patient_id"],
            current_patient_name=row["current_patient_name"] if "current_patient_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "room_number": self.room_number,
            "room_type": self.room_type,
            "floor": self.floor,
            "daily_charge": self.daily_charge,
            "status": self.status,
            "current_patient_id": self.current_patient_id,
            "current_patient_name": self.current_patient_name,
        }


@dataclass
class LabTest:
    id: int
    patient_id: int
    doctor_id: int
    test_name: str
    test_date: str
    result: str | None
    status: str
    report_path: str | None
    patient_name: str | None = None
    doctor_name: str | None = None

    @classmethod
    def from_row(cls, row: Any) -> "LabTest":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            patient_id=row["patient_id"],
            doctor_id=row["doctor_id"],
            test_name=row["test_name"],
            test_date=row["test_date"],
            result=row["result"],
            status=row["status"],
            report_path=row["report_path"],
            patient_name=row["patient_name"] if "patient_name" in row_keys else None,
            doctor_name=row["doctor_name"] if "doctor_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "test_name": self.test_name,
            "test_date": self.test_date,
            "result": self.result,
            "status": self.status,
            "report_path": self.report_path,
            "patient_name": self.patient_name,
            "doctor_name": self.doctor_name,
        }


if __name__ == "__main__":
    from database.connection import Database
    from utils.formatters import today_str

    db = Database()

    # Room - real seeded data
    room_row = db.fetch_one(
        """
        SELECT r.*, p.full_name AS current_patient_name
        FROM rooms r
        LEFT JOIN patients p ON p.id = r.current_patient_id
        WHERE r.status = 'Occupied'
        """
    )
    room = Room.from_row(room_row)
    assert room.status == "Occupied"
    assert room.current_patient_name is not None
    print("Room model OK:", room.to_dict())

    # Appointment - insert a throwaway row, verify, then clean up
    patient_id = db.fetch_one("SELECT id FROM patients LIMIT 1")["id"]
    doctor_id = db.fetch_one("SELECT id FROM doctors LIMIT 1")["id"]
    appt_id = db.execute(
        """
        INSERT INTO appointments (appointment_code, patient_id, doctor_id, appointment_date, appointment_time, reason)
        VALUES ('APT-SMOKETEST', ?, ?, ?, '10:00', 'Routine checkup')
        """,
        (patient_id, doctor_id, today_str()),
    )
    appt_row = db.fetch_one(
        """
        SELECT a.*, p.full_name AS patient_name, e.full_name AS doctor_name
        FROM appointments a
        JOIN patients p ON p.id = a.patient_id
        JOIN doctors d ON d.id = a.doctor_id
        JOIN employees e ON e.id = d.employee_id
        WHERE a.id = ?
        """,
        (appt_id,),
    )
    appointment = Appointment.from_row(appt_row)
    assert appointment.status == "Scheduled"
    assert appointment.patient_name is not None and appointment.doctor_name is not None
    print("Appointment model OK:", appointment.to_dict())
    db.execute("DELETE FROM appointments WHERE id = ?", (appt_id,))

    # LabTest - insert a throwaway row, verify, then clean up
    lab_id = db.execute(
        """
        INSERT INTO laboratory (patient_id, doctor_id, test_name, test_date)
        VALUES (?, ?, 'Complete Blood Count', ?)
        """,
        (patient_id, doctor_id, today_str()),
    )
    lab_row = db.fetch_one(
        """
        SELECT l.*, p.full_name AS patient_name, e.full_name AS doctor_name
        FROM laboratory l
        JOIN patients p ON p.id = l.patient_id
        JOIN doctors d ON d.id = l.doctor_id
        JOIN employees e ON e.id = d.employee_id
        WHERE l.id = ?
        """,
        (lab_id,),
    )
    lab_test = LabTest.from_row(lab_row)
    assert lab_test.status == "Pending"
    print("LabTest model OK:", lab_test.to_dict())
    db.execute("DELETE FROM laboratory WHERE id = ?", (lab_id,))

    print("All clinical model checks passed (temporary rows cleaned up).")
