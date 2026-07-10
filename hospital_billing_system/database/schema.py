

from database.connection import Database


class Schema:
    def __init__(self):
        self.db = Database()
        self.create_tables()
        self.create_indexes()
        self.seed_required_rows()

    
    # Tables
    

    def create_tables(self) -> None:
        self._create_roles()
        self._create_departments()
        self._create_employees()
        self._create_doctors()
        self._create_users()
        self._create_patients()
        self._create_rooms()
        self._create_appointments()
        self._create_suppliers()
        self._create_medicines()
        self._create_inventory()
        self._create_laboratory()
        self._create_bills()
        self._create_bill_items()
        self._create_payments()
        self._create_hospital_settings()

    def _create_roles(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS roles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_name TEXT NOT NULL UNIQUE,
                description TEXT,
                permissions TEXT NOT NULL DEFAULT '[]'
            )
        """)

    def _create_departments(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                head_doctor_id INTEGER,
                FOREIGN KEY (head_doctor_id) REFERENCES doctors(id) ON DELETE SET NULL
            )
        """)

    def _create_employees(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                designation TEXT,
                department_id INTEGER,
                phone TEXT,
                email TEXT,
                address TEXT,
                date_of_joining TEXT,
                salary REAL NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'Active',
                photo_path TEXT,
                FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
            )
        """)

    def _create_doctors(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL UNIQUE,
                department_id INTEGER,
                specialization TEXT,
                qualification TEXT,
                experience_years INTEGER NOT NULL DEFAULT 0,
                consultation_fee REAL NOT NULL DEFAULT 0,
                availability TEXT NOT NULL DEFAULT '{}',
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
                FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
            )
        """)

    def _create_users(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                role_id INTEGER NOT NULL,
                employee_id INTEGER,
                is_active INTEGER NOT NULL DEFAULT 1,
                last_login TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (role_id) REFERENCES roles(id),
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE SET NULL
            )
        """)

    def _create_patients(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_code TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                blood_group TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                insurance_provider TEXT,
                insurance_number TEXT,
                medical_history TEXT,
                photo_path TEXT,
                registered_on TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)

    def _create_rooms(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT NOT NULL UNIQUE,
                room_type TEXT NOT NULL DEFAULT 'General',
                floor TEXT,
                daily_charge REAL NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'Available',
                current_patient_id INTEGER,
                FOREIGN KEY (current_patient_id) REFERENCES patients(id) ON DELETE SET NULL
            )
        """)

    def _create_appointments(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_code TEXT NOT NULL UNIQUE,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                reason TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
                FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
            )
        """)

    def _create_suppliers(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                address TEXT
            )
        """)

    def _create_medicines(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                category TEXT,
                unit TEXT NOT NULL DEFAULT 'tablet',
                price REAL NOT NULL DEFAULT 0,
                supplier_id INTEGER,
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
            )
        """)

    def _create_inventory(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER NOT NULL,
                batch_number TEXT,
                quantity INTEGER NOT NULL DEFAULT 0,
                reorder_level INTEGER NOT NULL DEFAULT 20,
                expiry_date TEXT,
                received_date TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE
            )
        """)

    def _create_laboratory(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS laboratory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                test_name TEXT NOT NULL,
                test_date TEXT NOT NULL,
                result TEXT,
                status TEXT NOT NULL DEFAULT 'Pending',
                report_path TEXT,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
                FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
            )
        """)

    def _create_bills(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT NOT NULL UNIQUE,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER,
                appointment_id INTEGER,
                bill_date TEXT NOT NULL DEFAULT (datetime('now')),
                consultation_charge REAL NOT NULL DEFAULT 0,
                medicine_charge REAL NOT NULL DEFAULT 0,
                lab_charge REAL NOT NULL DEFAULT 0,
                room_charge REAL NOT NULL DEFAULT 0,
                subtotal REAL NOT NULL DEFAULT 0,
                tax_percent REAL NOT NULL DEFAULT 0,
                tax_amount REAL NOT NULL DEFAULT 0,
                discount_percent REAL NOT NULL DEFAULT 0,
                discount_amount REAL NOT NULL DEFAULT 0,
                grand_total REAL NOT NULL DEFAULT 0,
                payment_status TEXT NOT NULL DEFAULT 'Unpaid',
                created_by INTEGER,
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE SET NULL,
                FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE SET NULL,
                FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
            )
        """)

    def _create_bill_items(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS bill_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id INTEGER NOT NULL,
                item_type TEXT NOT NULL,
                description TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                unit_price REAL NOT NULL DEFAULT 0,
                total_price REAL NOT NULL DEFAULT 0,
                FOREIGN KEY (bill_id) REFERENCES bills(id) ON DELETE CASCADE
            )
        """)

    def _create_payments(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bill_id INTEGER NOT NULL,
                payment_date TEXT NOT NULL DEFAULT (datetime('now')),
                amount REAL NOT NULL,
                method TEXT NOT NULL,
                reference_number TEXT,
                status TEXT NOT NULL DEFAULT 'Success',
                FOREIGN KEY (bill_id) REFERENCES bills(id) ON DELETE CASCADE
            )
        """)

    def _create_hospital_settings(self) -> None:
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS hospital_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                hospital_name TEXT NOT NULL DEFAULT 'MediCore Hospital',
                address TEXT,
                phone TEXT,
                email TEXT,
                logo_path TEXT,
                tax_percent_default REAL NOT NULL DEFAULT 5.0,
                currency TEXT NOT NULL DEFAULT 'INR'
            )
        """)

    
    # Indexes
    

    def create_indexes(self) -> None:
        index_statements = (
            "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)",
            "CREATE INDEX IF NOT EXISTS idx_employees_department ON employees(department_id)",
            "CREATE INDEX IF NOT EXISTS idx_doctors_department ON doctors(department_id)",
            "CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(full_name)",
            "CREATE INDEX IF NOT EXISTS idx_patients_phone ON patients(phone)",
            "CREATE INDEX IF NOT EXISTS idx_appt_date ON appointments(appointment_date)",
            "CREATE INDEX IF NOT EXISTS idx_appt_patient ON appointments(patient_id)",
            "CREATE INDEX IF NOT EXISTS idx_appt_doctor ON appointments(doctor_id)",
            "CREATE INDEX IF NOT EXISTS idx_medicines_name ON medicines(name)",
            "CREATE INDEX IF NOT EXISTS idx_inventory_medicine ON inventory(medicine_id)",
            "CREATE INDEX IF NOT EXISTS idx_inventory_expiry ON inventory(expiry_date)",
            "CREATE INDEX IF NOT EXISTS idx_lab_patient ON laboratory(patient_id)",
            "CREATE INDEX IF NOT EXISTS idx_lab_status ON laboratory(status)",
            "CREATE INDEX IF NOT EXISTS idx_bills_patient ON bills(patient_id)",
            "CREATE INDEX IF NOT EXISTS idx_bills_date ON bills(bill_date)",
            "CREATE INDEX IF NOT EXISTS idx_bills_status ON bills(payment_status)",
            "CREATE INDEX IF NOT EXISTS idx_bill_items_bill ON bill_items(bill_id)",
            "CREATE INDEX IF NOT EXISTS idx_payments_bill ON payments(bill_id)",
        )
        for statement in index_statements:
            self.db.execute(statement)

    
    # Rows required for the app to function (not demo data)
    

    def seed_required_rows(self) -> None:
        """`hospital_settings` is a single-row config table the Settings
        screen always UPDATEs, never INSERTs - make sure the row exists.
        Demo users/patients/doctors are handled separately by seed.py.
        """
        self.db.execute("INSERT OR IGNORE INTO hospital_settings (id) VALUES (1)")


if __name__ == "__main__":
    Schema()
    print("Schema created successfully: 16 tables + indexes.")
