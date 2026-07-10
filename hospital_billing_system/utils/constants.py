"""
=========================================================
MediCore ERP - Centralized Constants
=========================================================
Single source of truth for enums, role/permission mappings,
and static reference data shared across models, services,
and the UI layer. Nothing in here talks to the database or
the UI - pure, importable constants only.
"""

from enum import StrEnum


# =========================================================
# Application Identity
# =========================================================

APP_NAME = "MediCore ERP"
APP_TAGLINE = "Smart Hospital Management & Billing System"


# =========================================================
# Roles & Permissions (RBAC)
# =========================================================


class Role(StrEnum):
    ADMINISTRATOR = "Administrator"
    RECEPTIONIST = "Receptionist"
    DOCTOR = "Doctor"
    PHARMACIST = "Pharmacist"
    ACCOUNTANT = "Accountant"


class Permission(StrEnum):
    MANAGE_USERS = "manage_users"
    MANAGE_PATIENTS = "manage_patients"
    MANAGE_DOCTORS = "manage_doctors"
    MANAGE_EMPLOYEES = "manage_employees"
    MANAGE_APPOINTMENTS = "manage_appointments"
    MANAGE_PHARMACY = "manage_pharmacy"
    MANAGE_LABORATORY = "manage_laboratory"
    MANAGE_BILLING = "manage_billing"
    MANAGE_ROOMS = "manage_rooms"
    MANAGE_SETTINGS = "manage_settings"
    VIEW_REPORTS = "view_reports"
    VIEW_DASHBOARD = "view_dashboard"


# Maps every role to the exact set of permissions it is granted.
# Administrator implicitly gets every permission that exists.
ROLE_PERMISSIONS: dict[Role, tuple[Permission, ...]] = {
    Role.ADMINISTRATOR: tuple(Permission),
    Role.RECEPTIONIST: (
        Permission.MANAGE_PATIENTS,
        Permission.MANAGE_APPOINTMENTS,
        Permission.MANAGE_ROOMS,
        Permission.VIEW_DASHBOARD,
    ),
    Role.DOCTOR: (
        Permission.MANAGE_APPOINTMENTS,
        Permission.MANAGE_LABORATORY,
        Permission.VIEW_DASHBOARD,
    ),
    Role.PHARMACIST: (
        Permission.MANAGE_PHARMACY,
        Permission.VIEW_DASHBOARD,
    ),
    Role.ACCOUNTANT: (
        Permission.MANAGE_BILLING,
        Permission.VIEW_REPORTS,
        Permission.VIEW_DASHBOARD,
    ),
}


# =========================================================
# Domain Status Enums
# =========================================================


class AppointmentStatus(StrEnum):
    SCHEDULED = "Scheduled"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
    NO_SHOW = "No-show"


class PaymentStatus(StrEnum):
    """Overall settlement status of a bill."""
    UNPAID = "Unpaid"
    PARTIALLY_PAID = "Partially Paid"
    PAID = "Paid"


class TransactionStatus(StrEnum):
    """Status of a single payment transaction against a bill."""
    SUCCESS = "Success"
    FAILED = "Failed"
    PENDING = "Pending"


class PaymentMethod(StrEnum):
    CASH = "Cash"
    UPI = "UPI"
    CARD = "Card"
    INSURANCE = "Insurance"


class RoomStatus(StrEnum):
    AVAILABLE = "Available"
    OCCUPIED = "Occupied"
    MAINTENANCE = "Maintenance"


class RoomType(StrEnum):
    GENERAL = "General"
    PRIVATE = "Private"
    ICU = "ICU"
    DELUXE = "Deluxe"


class LabStatus(StrEnum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"


class EmployeeStatus(StrEnum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"


class BillItemType(StrEnum):
    CONSULTATION = "Consultation"
    MEDICINE = "Medicine"
    LAB_TEST = "Lab Test"
    ROOM = "Room"
    OTHER = "Other"


class Gender(StrEnum):
    MALE = "Male"
    FEMALE = "Female"
    OTHER = "Other"


# =========================================================
# Static Reference Data
# =========================================================

BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")


# =========================================================
# Date / Time Formats
# =========================================================

DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DISPLAY_DATE_FORMAT = "%d %b %Y"
DISPLAY_DATETIME_FORMAT = "%d %b %Y, %I:%M %p"


# =========================================================
# Business Defaults
# =========================================================

CURRENCY_SYMBOL = "Rs. "
DEFAULT_TAX_PERCENT = 5.0
LOW_STOCK_THRESHOLD_DEFAULT = 20
EXPIRY_ALERT_DAYS = 30
