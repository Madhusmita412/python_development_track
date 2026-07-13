from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from flask import Flask

from database.schema import Schema
from database.seed import Seeder


def create_app() -> Flask:
    Schema()
    Seeder().run()

    app = Flask(__name__)
    app.secret_key = os.environ.get("MEDICORE_SECRET_KEY", "dev-secret-key-change-me")

    from webapp.blueprints.auth import bp as auth_bp
    from webapp.blueprints.dashboard import bp as dashboard_bp
    from webapp.blueprints.patients import bp as patients_bp
    from webapp.blueprints.doctors import bp as doctors_bp
    from webapp.blueprints.billing import bp as billing_bp
    from webapp.blueprints.appointments import bp as appointments_bp
    from webapp.blueprints.pharmacy import bp as pharmacy_bp
    from webapp.blueprints.reports import bp as reports_bp
    from webapp.blueprints.settings import bp as settings_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(doctors_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(pharmacy_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)

    from flask import redirect, url_for

    @app.route("/")
    def index():
        return redirect(url_for("dashboard.dashboard_page"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
