from pathlib import Path

from flask import Blueprint, jsonify, render_template, send_file

from services.report_service import ReportService
from webapp.auth import current_user, login_required, permission_required

bp = Blueprint("reports", __name__)


@bp.route("/reports")
@login_required
def reports_page():
    return render_template("reports.html", user=current_user(), active_page="reports")


@bp.route("/api/reports/summary")
@login_required
def api_reports_summary():
    service = ReportService()
    return jsonify(
        {
            "revenue_by_day": service.revenue_by_day(),
            "revenue_by_department": service.revenue_by_department(),
            "top_patients": service.top_patients_by_revenue(),
            "medicine_sales": service.medicine_sales(),
            "payment_status": service.payment_status_breakdown(),
        }
    )


@bp.route("/api/reports/export/bills.csv")
@permission_required("view_reports")
def api_export_bills_csv():
    root = Path(__file__).resolve().parent.parent.parent
    target = root / "exports" / "bills_report.csv"
    ReportService().export_bills_csv(target)
    return send_file(target, as_attachment=True, download_name="bills_report.csv")


@bp.route("/api/reports/export/invoices.zip")
@permission_required("view_reports")
def api_export_all_invoices():
    result = ReportService().export_all_invoices_pdf()
    return jsonify(result)
