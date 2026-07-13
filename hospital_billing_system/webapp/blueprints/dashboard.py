from flask import Blueprint, jsonify, render_template

from services.appointment_service import AppointmentService
from services.billing_service import BillingService
from services.pharmacy_service import PharmacyService
from utils.formatters import format_currency
from webapp.auth import current_user, login_required

bp = Blueprint("dashboard", __name__)


@bp.route("/dashboard")
@login_required
def dashboard_page():
    return render_template("dashboard.html", user=current_user(), active_page="dashboard")


@bp.route("/api/dashboard/stats")
@login_required
def api_dashboard_stats():
    billing = BillingService()
    pharmacy = PharmacyService()
    appointments = AppointmentService()

    stats = billing.dashboard_stats()
    pharmacy_stats = pharmacy.dashboard_stats()
    upcoming = appointments.upcoming_count()

    recent_bills = [
        {
            "invoice_number": b["invoice_number"],
            "patient_name": b["patient_name"],
            "grand_total": format_currency(b["grand_total"]),
            "payment_status": b["payment_status"],
        }
        for b in billing.list_bills()[:8]
    ]

    return jsonify(
        {
            "patients": stats["patients"],
            "doctors": stats["doctors"],
            "revenue": format_currency(stats["revenue"]),
            "bills": stats["bills"],
            "low_stock": pharmacy_stats["low_stock_count"],
            "upcoming_appointments": upcoming,
            "recent_bills": recent_bills,
        }
    )
