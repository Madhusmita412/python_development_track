import json

from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for

from services.auth import AuthService
from utils.validators import ValidationError

bp = Blueprint("auth", __name__)


def _permissions_for_role(role_name: str) -> list[str]:
    auth = AuthService()
    for role in auth.list_roles():
        if role["role_name"] == role_name:
            return json.loads(role["permissions"]) if role["permissions"] else []
    return []


@bp.route("/login", methods=["GET"])
def login_page():
    if session.get("user"):
        return redirect(url_for("dashboard.dashboard_page"))
    return render_template("login.html")


@bp.route("/api/login", methods=["POST"])
def api_login():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username", "")
    password = payload.get("password", "")

    try:
        user = AuthService().login(username, password)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400

    user["permissions"] = _permissions_for_role(user["role_name"])
    session["user"] = user
    return jsonify({"user": user})


@bp.route("/api/logout", methods=["POST"])
def api_logout():
    session.pop("user", None)
    return jsonify({"status": "ok"})


@bp.route("/logout")
def logout_page():
    session.pop("user", None)
    return redirect(url_for("auth.login_page"))
