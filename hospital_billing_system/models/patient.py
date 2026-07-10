"""
=========================================================
MediCore ERP - Patient Model
=========================================================
Dataclass over the `patients` table.
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class Patient:
    id: int
    patient_code: str
    full_name: str
    age: int | None
    gender: str | None
    blood_group: str | None
    phone: str | None
    email: str | None
    address: str | None
    insurance_provider: str | None
    insurance_number: str | None
    medical_history: str | None
    photo_path: str | None
    registered_on: str

    @classmethod
    def from_row(cls, row: Any) -> "Patient":
        return cls(
            id=row["id"],
            patient_code=row["patient_code"],
            full_name=row["full_name"],
            age=row["age"],
            gender=row["gender"],
            blood_group=row["blood_group"],
            phone=row["phone"],
            email=row["email"],
            address=row["address"],
            insurance_provider=row["insurance_provider"],
            insurance_number=row["insurance_number"],
            medical_history=row["medical_history"],
            photo_path=row["photo_path"],
            registered_on=row["registered_on"],
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "patient_code": self.patient_code,
            "full_name": self.full_name,
            "age": self.age,
            "gender": self.gender,
            "blood_group": self.blood_group,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "insurance_provider": self.insurance_provider,
            "insurance_number": self.insurance_number,
            "medical_history": self.medical_history,
            "photo_path": self.photo_path,
            "registered_on": self.registered_on,
        }


if __name__ == "__main__":
    from database.connection import Database

    db = Database()
    row = db.fetch_one("SELECT * FROM patients WHERE full_name = ?", ("Priya Nair",))
    patient = Patient.from_row(row)
    assert patient.patient_code == "PAT-000002"
    assert patient.blood_group == "O+"
    print("Patient model OK:", patient.to_dict())
