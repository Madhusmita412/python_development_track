from flask import Blueprint, jsonify, render_template, request

from services.pharmacy_service import PharmacyService
from utils.formatters import format_currency
from utils.validators import ValidationError
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("pharmacy", __name__)


@bp.route("/pharmacy")
@login_required
def pharmacy_page():
    return render_template("pharmacy.html", user=current_user(), active_page="pharmacy")


@bp.route("/api/pharmacy/stats")
@login_required
def api_pharmacy_stats():
    return jsonify(PharmacyService().dashboard_stats())


@bp.route("/api/pharmacy/suppliers", methods=["GET"])
@login_required
def api_list_suppliers():
    return jsonify({"suppliers": PharmacyService().list_suppliers()})


@bp.route("/api/pharmacy/suppliers", methods=["POST"])
@permission_required("manage_pharmacy")
def api_create_supplier():
    payload = request.get_json(silent=True) or {}
    try:
        supplier_id = PharmacyService().create_supplier(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": supplier_id})


@bp.route("/api/pharmacy/suppliers/<int:supplier_id>", methods=["DELETE"])
@permission_required("manage_pharmacy")
def api_delete_supplier(supplier_id):
    PharmacyService().delete_supplier(supplier_id)
    return jsonify({"status": "ok"})


@bp.route("/api/pharmacy/medicines", methods=["GET"])
@login_required
def api_list_medicines():
    search = request.args.get("search", "")
    medicines = PharmacyService().list_medicines(search)
    for med in medicines:
        med["price_display"] = format_currency(med["price"])
    return jsonify({"medicines": medicines})


@bp.route("/api/pharmacy/medicines", methods=["POST"])
@permission_required("manage_pharmacy")
def api_create_medicine():
    payload = request.get_json(silent=True) or {}
    try:
        medicine_id = PharmacyService().create_medicine(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": medicine_id})


@bp.route("/api/pharmacy/medicines/<int:medicine_id>", methods=["PUT"])
@permission_required("manage_pharmacy")
def api_update_medicine(medicine_id):
    payload = request.get_json(silent=True) or {}
    try:
        PharmacyService().update_medicine(medicine_id, payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"status": "ok"})


@bp.route("/api/pharmacy/medicines/<int:medicine_id>", methods=["DELETE"])
@permission_required("manage_pharmacy")
def api_delete_medicine(medicine_id):
    PharmacyService().delete_medicine(medicine_id)
    return jsonify({"status": "ok"})


@bp.route("/api/pharmacy/inventory", methods=["POST"])
@permission_required("manage_pharmacy")
def api_add_stock():
    payload = request.get_json(silent=True) or {}
    try:
        batch_id = PharmacyService().add_stock(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": batch_id})


@bp.route("/api/pharmacy/inventory/<int:batch_id>", methods=["DELETE"])
@permission_required("manage_pharmacy")
def api_delete_batch(batch_id):
    PharmacyService().delete_batch(batch_id)
    return jsonify({"status": "ok"})


@bp.route("/api/pharmacy/alerts")
@login_required
def api_pharmacy_alerts():
    service = PharmacyService()
    return jsonify(
        {
            "low_stock": service.low_stock_batches(),
            "expiring": service.expiring_batches(),
        }
    )
