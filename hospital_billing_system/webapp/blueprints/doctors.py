from flask import Blueprint, jsonify, render_template, request

from services.doctor_service import DoctorService
from utils.validators import ValidationError
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("doctors", __name__)


@bp.route("/doctors")
@login_required
def doctors_page():
    departments = DoctorService().list_departments()
    return render_template("doctors.html", user=current_user(), active_page="doctors", departments=departments)


@bp.route("/api/doctors", methods=["GET"])
@login_required
def api_list_doctors():
    search = request.args.get("search", "")
    return jsonify({"doctors": DoctorService().list_doctors(search)})


@bp.route("/api/doctors", methods=["POST"])
@permission_required("manage_doctors")
def api_create_doctor():
    payload = request.get_json(silent=True) or {}
    try:
        doctor_id = DoctorService().create_doctor(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": doctor_id})
