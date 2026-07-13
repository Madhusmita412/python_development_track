from flask import Blueprint, jsonify, render_template, request, send_file

from services.billing_service import BillingService
from services.doctor_service import DoctorService
from services.patient_service import PatientService
from services.report_service import ReportService
from utils.constants import BillItemType, PaymentMethod
from utils.formatters import format_currency
from utils.validators import ValidationError
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("billing", __name__)


@bp.route("/billing")
@login_required
def billing_page():
    return render_template("billing.html", user=current_user(), active_page="billing")


@bp.route("/api/billing/form-data")
@login_required
def api_billing_form_data():
    patients = PatientService().list_patients()
    doctors = DoctorService().list_doctors()
    medicines = BillingService().list_medicines()
    return jsonify(
        {
            "patients": [{"id": p["id"], "label": p["full_name"]} for p in patients],
            "doctors": [{"id": d["id"], "label": d["full_name"]} for d in doctors],
            "medicines": [
                {
                    "id": m["id"],
                    "label": f"{m['name']} ({int(m['stock'])} in stock, {format_currency(m['price'])})",
                    "price": m["price"],
                    "stock": m["stock"],
                }
                for m in medicines
            ],
        }
    )


@bp.route("/api/billing/bills", methods=["GET"])
@login_required
def api_list_bills():
    search = request.args.get("search", "")
    bills = BillingService().list_bills(search)
    return jsonify(
        {
            "bills": [
                {
                    "id": b["id"],
                    "invoice_number": b["invoice_number"],
                    "patient_name": b["patient_name"],
                    "doctor_name": b["doctor_name"] or "",
                    "grand_total": format_currency(b["grand_total"]),
                    "payment_status": b["payment_status"],
                }
                for b in bills
            ]
        }
    )


@bp.route("/api/billing/bills", methods=["POST"])
@permission_required("manage_billing")
def api_create_bill():
    payload = request.get_json(silent=True) or {}
    items = payload.get("items") or []

    normalized_items = []
    for item in items:
        normalized_items.append(
            {
                "item_type": item.get("item_type"),
                "description": item.get("description"),
                "quantity": item.get("quantity"),
                "unit_price": item.get("unit_price"),
                "medicine_id": item.get("medicine_id"),
            }
        )

    user = current_user()
    try:
        bill_id = BillingService().create_bill(
            payload.get("patient_id"),
            payload.get("doctor_id") or None,
            normalized_items,
            float(payload.get("tax_percent") or 0),
            float(payload.get("discount_percent") or 0),
            float(payload.get("amount_paid") or 0),
            payload.get("payment_method") or PaymentMethod.CASH.value,
            user["id"] if user else None,
        )
    except (ValidationError, ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": bill_id})


@bp.route("/api/billing/bills/<int:bill_id>/pdf", methods=["GET"])
@login_required
def api_bill_pdf(bill_id):
    try:
        pdf_path = ReportService().export_invoice_pdf(bill_id)
    except (ValidationError, ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
    download = request.args.get("download") == "1"
    return send_file(pdf_path, as_attachment=download, download_name=pdf_path.name)


@bp.route("/api/billing/bills/<int:bill_id>/email", methods=["POST"])
@permission_required("manage_billing")
def api_bill_email(bill_id):
    payload = request.get_json(silent=True) or {}
    recipient = (payload.get("email") or "").strip() or None
    try:
        result = ReportService().email_invoice(bill_id, recipient)
    except (ValidationError, ValueError, TypeError, OSError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(result)
