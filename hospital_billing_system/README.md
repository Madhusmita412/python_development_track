# Hospital Billing System

MediCore ERP is a desktop hospital management and billing system built with Python, Tkinter, and SQLite.

## Features

- Secure bcrypt login with seeded demo accounts
- Dashboard with patients, doctors, invoices, revenue, and low-stock alerts
- Patient registration and customer/patient record storage
- Doctor directory and doctor onboarding
- Invoice generation with consultation, lab, room, medicine, and custom charges
- Medicine stock deduction during billing
- Payment status tracking
- Invoice register with one-click PDF export
- Email automation for invoice delivery
- Automatic email queueing to `exports/outbox` when SMTP is not configured
- CSV-ready report service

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
