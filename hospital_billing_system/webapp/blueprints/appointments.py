from flask import Blueprint, jsonify, render_template, request

from services.appointment_service import AppointmentService
from services.doctor_service import DoctorService
from services.patient_service import PatientService
from utils.constants import AppointmentStatus
from utils.validators import ValidationError
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("appointments", __name__)


@bp.route("/appointments")
@login_required
def appointments_page():
    return render_template(
        "appointments.html",
        user=current_user(),
        active_page="appointments",
        statuses=[s.value for s in AppointmentStatus],
    )


@bp.route("/api/appointments/form-data")
@login_required
def api_appointments_form_data():
    patients = PatientService().list_patients()
    doctors = DoctorService().list_doctors()
    return jsonify(
        {
            "patients": [{"id": p["id"], "label": p["full_name"]} for p in patients],
            "doctors": [{"id": d["id"], "label": d["full_name"]} for d in doctors],
        }
    )


@bp.route("/api/appointments", methods=["GET"])
@login_required
def api_list_appointments():
    search = request.args.get("search", "")
    date_filter = request.args.get("date") or None
    return jsonify({"appointments": AppointmentService().list_appointments(search, date_filter)})


@bp.route("/api/appointments", methods=["POST"])
@permission_required("manage_appointments")
def api_create_appointment():
    payload = request.get_json(silent=True) or {}
    try:
        appointment_id = AppointmentService().create_appointment(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"id": appointment_id})


@bp.route("/api/appointments/<int:appointment_id>/status", methods=["POST"])
@permission_required("manage_appointments")
def api_update_appointment_status(appointment_id):
    payload = request.get_json(silent=True) or {}
    try:
        AppointmentService().update_status(appointment_id, payload.get("status", ""))
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"status": "ok"})


@bp.route("/api/appointments/<int:appointment_id>", methods=["DELETE"])
@permission_required("manage_appointments")
def api_delete_appointment(appointment_id):
    AppointmentService().delete_appointment(appointment_id)
    return jsonify({"status": "ok"})
