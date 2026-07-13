# Hospital Billing System

MediCore ERP is a hospital management and billing system built with Python and SQLite. It ships in two forms that share the same `database/`, `models/`, `services/`, and `utils/` layers:

- **Desktop app** (`main.py`) — the original Tkinter UI.
- **Website** (`webapp/`) — a Flask website with the same functionality, plus fully working Appointments, Pharmacy, Reports, and Settings modules that were placeholders in the desktop app.

## Features

- Secure bcrypt login with seeded demo accounts and role-based access control
- Dashboard with patients, doctors, invoices, revenue, and low-stock alerts
- Patient registration and customer/patient record storage
- Doctor directory and doctor onboarding
- Invoice generation with consultation, lab, room, medicine, and custom charges
- Medicine stock deduction during billing
- Payment status tracking
- Invoice register with one-click PDF export, download, print, and email
- Email automation for invoice delivery
- Automatic email queueing to `exports/outbox` when SMTP is not configured
- Appointment scheduling with doctor double-booking prevention
- Pharmacy management: suppliers, medicines, stock batches, low-stock and expiry alerts
- Reports: revenue by day/department, top patients, medicine sales, payment status breakdown, CSV/PDF export
- Hospital settings (tax, currency, profile) and user account management

## Enterprise Fit

This project mirrors the workflow expectations of:

- ERP systems
- Business automation software
- Internal enterprise tools

It combines operational record management, invoice lifecycle handling, and automated communication in one desktop application.

## Invoice Email Automation Setup (Optional SMTP)

If SMTP variables are configured, invoice emails are sent directly. If not configured, `.eml` files are generated under `exports/outbox`.

- `MEDICORE_SMTP_HOST`
- `MEDICORE_SMTP_PORT` (default: `587`)
- `MEDICORE_SMTP_USERNAME`
- `MEDICORE_SMTP_PASSWORD`
- `MEDICORE_SMTP_USE_TLS` (`1` or `0`)
- `MEDICORE_SMTP_FROM`

## Run

### Website (Flask)

```bash
pip install -r requirements.txt
python -m flask --app webapp.app run
```

Then open http://127.0.0.1:5000. The app creates the database schema and seeds demo data automatically on first run, and reuses the same `database/hospital.db` as the desktop app.

### Desktop app (Tkinter)

```bash
python main.py
```

The app creates the database schema and seeds demo data automatically on first run.

## Demo Credentials

- `admin` / `admin123`
- `reception` / `reception123`
- `doctor` / `doctor123`
- `pharmacist` / `pharma123`
- `accountant` / `accountant123`
