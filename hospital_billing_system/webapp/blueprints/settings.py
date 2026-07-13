from flask import Blueprint, jsonify, render_template, request

from services.settings_service import SettingsService
from utils.validators import ValidationError
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("settings", __name__)


@bp.route("/settings")
@login_required
def settings_page():
    return render_template("settings.html", user=current_user(), active_page="settings")


@bp.route("/api/settings", methods=["GET"])
@login_required
def api_get_settings():
    return jsonify(SettingsService().get_settings())


@bp.route("/api/settings", methods=["POST"])
@permission_required("manage_settings")
def api_update_settings():
    payload = request.get_json(silent=True) or {}
    try:
        SettingsService().update_settings(payload)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"status": "ok"})


@bp.route("/api/settings/users", methods=["GET"])
@permission_required("manage_users")
def api_list_users():
    return jsonify({"users": SettingsService().list_users(), "roles": SettingsService().list_roles()})


@bp.route("/api/settings/users/<int:user_id>/active", methods=["POST"])
@permission_required("manage_users")
def api_set_user_active(user_id):
    payload = request.get_json(silent=True) or {}
    SettingsService().set_user_active(user_id, bool(payload.get("is_active")))
    return jsonify({"status": "ok"})
