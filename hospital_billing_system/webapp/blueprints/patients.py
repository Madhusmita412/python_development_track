from flask import Blueprint, jsonify, render_template, request

from services.patient_service import PatientService
from utils.constants import BLOOD_GROUPS, Gender
from utils.validators import ValidationError
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("patients", __name__)


@bp.route("/patients")
@login_required
def patients_page():
    return render_template(
        "patients.html",
        user=current_user(),
        active_page="patients",
        genders=[g.value for g in Gender],
        blood_groups=BLOOD_GROUPS,
    )


@bp.route("/api/patients", methods=["GET"])
@login_required
def api_list_patients():
    search = request.args.get("search", "")
    return jsonify({"patients": PatientService().list_patients(search)})


@bp.route("/api/patients", methods=["POST"])
@permission_required("manage_patients")
def api_create_patient():
    payload = request.get_json(silent=True) or {}
    try:
        patient_id = PatientService().create_patient(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": patient_id})


@bp.route("/api/patients/<int:patient_id>", methods=["PUT"])
@permission_required("manage_patients")
def api_update_patient(patient_id):
    payload = request.get_json(silent=True) or {}
    try:
        PatientService().update_patient(patient_id, payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"status": "ok"})


@bp.route("/api/patients/<int:patient_id>", methods=["DELETE"])
@permission_required("manage_patients")
def api_delete_patient(patient_id):
    PatientService().delete_patient(patient_id)
    return jsonify({"status": "ok"})
