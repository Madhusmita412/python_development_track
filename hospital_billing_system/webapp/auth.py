from functools import wraps

from flask import jsonify, redirect, request, session, url_for


def current_user() -> dict | None:
    return session.get("user")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required."}), 401
            return redirect(url_for("auth.login_page"))
        return view(*args, **kwargs)

    return wrapped


def permission_required(*permissions: str):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if user is None:
                if request.path.startswith("/api/"):
                    return jsonify({"error": "Authentication required."}), 401
                return redirect(url_for("auth.login_page"))
            user_permissions = set(user.get("permissions") or [])
            if not user_permissions.intersection(permissions):
                if request.path.startswith("/api/"):
                    return jsonify({"error": "You do not have permission to do that."}), 403
                return redirect(url_for("dashboard.dashboard_page"))
            return view(*args, **kwargs)

        return wrapped

    return decorator
