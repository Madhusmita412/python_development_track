from database.connection import Database
from models.patient import Patient
from utils.constants import BLOOD_GROUPS
from utils.validators import (
    ValidationError,
    is_not_empty,
    is_valid_age,
    is_valid_email,
    is_valid_person_name,
    is_valid_phone,
    require,
)


class PatientService:
    def __init__(self):
        self.db = Database()

    def list_patients(self, search: str = "") -> list[dict]:
        params: tuple = ()
        where = ""
        if search.strip():
            where = "WHERE full_name LIKE ? OR patient_code LIKE ? OR phone LIKE ?"
            term = f"%{search.strip()}%"
            params = (term, term, term)
        rows = self.db.fetch_all(f"SELECT * FROM patients {where} ORDER BY registered_on DESC, id DESC", params)
        return [Patient.from_row(row).to_dict() for row in rows]

    def get_patient(self, patient_id: int) -> dict | None:
        row = self.db.fetch_one("SELECT * FROM patients WHERE id = ?", (patient_id,))
        return Patient.from_row(row).to_dict() if row else None

    def create_patient(self, data: dict) -> int:
        cleaned = self._validate(data)
        patient_code = self._next_patient_code()
        return self.db.execute(
            """
            INSERT INTO patients
                (patient_code, full_name, age, gender, blood_group, phone, email, address,
                 insurance_provider, insurance_number, medical_history)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                patient_code,
                cleaned["full_name"],
                cleaned["age"],
                cleaned["gender"],
                cleaned["blood_group"],
                cleaned["phone"],
                cleaned["email"],
                cleaned["address"],
                cleaned["insurance_provider"],
                cleaned["insurance_number"],
                cleaned["medical_history"],
            ),
        )

    def update_patient(self, patient_id: int, data: dict) -> None:
        cleaned = self._validate(data)
        self.db.execute(
            """
            UPDATE patients
            SET full_name = ?, age = ?, gender = ?, blood_group = ?, phone = ?, email = ?,
                address = ?, insurance_provider = ?, insurance_number = ?, medical_history = ?
            WHERE id = ?
            """,
            (
                cleaned["full_name"],
                cleaned["age"],
                cleaned["gender"],
                cleaned["blood_group"],
                cleaned["phone"],
                cleaned["email"],
                cleaned["address"],
                cleaned["insurance_provider"],
                cleaned["insurance_number"],
                cleaned["medical_history"],
                patient_id,
            ),
        )

    def delete_patient(self, patient_id: int) -> None:
        self.db.execute("DELETE FROM patients WHERE id = ?", (patient_id,))

    def _next_patient_code(self) -> str:
        row = self.db.fetch_one("SELECT patient_code FROM patients ORDER BY id DESC LIMIT 1")
        next_number = 1
        if row and row["patient_code"].startswith("PAT-"):
            next_number = int(row["patient_code"].split("-")[-1]) + 1
        return f"PAT-{next_number:06d}"

    def _validate(self, data: dict) -> dict:
        full_name = (data.get("full_name") or "").strip()
        phone = (data.get("phone") or "").strip()
        email = (data.get("email") or "").strip() or None
        age = data.get("age")
        blood_group = (data.get("blood_group") or "").strip() or None

        require(is_valid_person_name(full_name), "Enter a valid patient name.")
        require(age in (None, "") or is_valid_age(age), "Age must be between 0 and 150.")
        require(not phone or is_valid_phone(phone), "Enter a valid phone number.")
        require(email is None or is_valid_email(email), "Enter a valid email address.")
        require(blood_group is None or blood_group in BLOOD_GROUPS, "Choose a valid blood group.")

        try:
            age_value = int(age) if age not in (None, "") else None
        except ValueError as exc:
            raise ValidationError("Age must be a number.") from exc

        return {
            "full_name": full_name,
            "age": age_value,
            "gender": (data.get("gender") or "").strip() or None,
            "blood_group": blood_group,
            "phone": phone or None,
            "email": email,
            "address": (data.get("address") or "").strip() or None,
            "insurance_provider": (data.get("insurance_provider") or "").strip() or None,
            "insurance_number": (data.get("insurance_number") or "").strip() or None,
            "medical_history": (data.get("medical_history") or "").strip() or None,
        }
