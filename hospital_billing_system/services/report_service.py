import csv
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from database.connection import Database
from utils.validators import ValidationError


class ReportService:
    def __init__(self):
        self.db = Database()
        self.root_dir = Path(__file__).resolve().parent.parent

    def revenue_by_day(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT date(bill_date) AS day, COUNT(*) AS bills, COALESCE(SUM(grand_total), 0) AS revenue
            FROM bills
            GROUP BY date(bill_date)
            ORDER BY day DESC
            LIMIT 30
            """
        )
        return [dict(row) for row in rows]

    def revenue_by_department(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT COALESCE(dep.name, 'Unassigned') AS department, COUNT(*) AS bills,
                   COALESCE(SUM(b.grand_total), 0) AS revenue
            FROM bills b
            LEFT JOIN doctors doc ON doc.id = b.doctor_id
            LEFT JOIN departments dep ON dep.id = doc.department_id
            GROUP BY department
            ORDER BY revenue DESC
            """
        )
        return [dict(row) for row in rows]

    def top_patients_by_revenue(self, limit: int = 10) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT p.full_name AS patient, COUNT(*) AS bills, COALESCE(SUM(b.grand_total), 0) AS revenue
            FROM bills b
            JOIN patients p ON p.id = b.patient_id
            GROUP BY p.id
            ORDER BY revenue DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in rows]

    def medicine_sales(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT bi.description AS medicine, SUM(bi.quantity) AS units_sold,
                   COALESCE(SUM(bi.total_price), 0) AS revenue
            FROM bill_items bi
            WHERE bi.item_type = 'Medicine'
            GROUP BY bi.description
            ORDER BY revenue DESC
            """
        )
        return [dict(row) for row in rows]

    def payment_status_breakdown(self) -> list[dict]:
        rows = self.db.fetch_all(
            """
            SELECT payment_status, COUNT(*) AS bills, COALESCE(SUM(grand_total), 0) AS total
            FROM bills
            GROUP BY payment_status
            """
        )
        return [dict(row) for row in rows]

    def export_bills_csv(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        rows = self.db.fetch_all(
            """
            SELECT b.invoice_number, b.bill_date, p.full_name AS patient, b.grand_total, b.payment_status
            FROM bills b
            JOIN patients p ON p.id = b.patient_id
            ORDER BY b.bill_date DESC
            """
        )
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["Invoice", "Date", "Patient", "Grand Total", "Payment Status"])
            for row in rows:
                writer.writerow([row["invoice_number"], row["bill_date"], row["patient"], row["grand_total"], row["payment_status"]])
        return target

    def get_invoice_details(self, bill_id: int) -> dict:
        bill = self.db.fetch_one(
            """
            SELECT b.*, p.full_name AS patient_name, p.email AS patient_email, p.phone AS patient_phone,
                   e.full_name AS doctor_name, hs.hospital_name, hs.address AS hospital_address,
                   hs.phone AS hospital_phone, hs.email AS hospital_email
            FROM bills b
            JOIN patients p ON p.id = b.patient_id
            LEFT JOIN doctors d ON d.id = b.doctor_id
            LEFT JOIN employees e ON e.id = d.employee_id
            LEFT JOIN hospital_settings hs ON hs.id = 1
            WHERE b.id = ?
            """,
            (bill_id,),
        )
        if not bill:
            raise ValidationError("Invoice not found.")

        items = self.db.fetch_all(
            """
            SELECT description, item_type, quantity, unit_price, total_price
            FROM bill_items
            WHERE bill_id = ?
            ORDER BY id
            """,
            (bill_id,),
        )
        payments = self.db.fetch_all(
            """
            SELECT payment_date, amount, method, status
            FROM payments
            WHERE bill_id = ?
            ORDER BY id
            """,
            (bill_id,),
        )
        paid_total = sum(float(row["amount"] or 0) for row in payments)
        bill_data = dict(bill)
        bill_data["items"] = [dict(row) for row in items]
        bill_data["payments"] = [dict(row) for row in payments]
        bill_data["paid_total"] = paid_total
        bill_data["balance_due"] = max(float(bill_data["grand_total"] or 0) - paid_total, 0)
        return bill_data

    def export_invoice_pdf(self, bill_id: int, path: str | Path | None = None) -> Path:
        invoice = self.get_invoice_details(bill_id)
        if path is None:
            target = self.root_dir / "exports" / "invoices" / f"{invoice['invoice_number']}.pdf"
        else:
            target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)

        doc = canvas.Canvas(str(target), pagesize=A4)
        width, height = A4
        left = 40
        y = height - 48

        doc.setFont("Helvetica-Bold", 16)
        doc.drawString(left, y, invoice.get("hospital_name") or "MediCore Hospital")
        y -= 20
        doc.setFont("Helvetica", 10)
        doc.drawString(left, y, invoice.get("hospital_address") or "Address not configured")
        y -= 14
        contact = f"Phone: {invoice.get('hospital_phone') or '-'}    Email: {invoice.get('hospital_email') or '-'}"
        doc.drawString(left, y, contact)

        y -= 30
        doc.setFont("Helvetica-Bold", 13)
        doc.drawString(left, y, "TAX INVOICE")
        y -= 20
        doc.setFont("Helvetica", 10)
        doc.drawString(left, y, f"Invoice No: {invoice['invoice_number']}")
        doc.drawRightString(width - left, y, f"Date: {invoice['bill_date']}")
        y -= 14
        doc.drawString(left, y, f"Patient: {invoice['patient_name']}")
        doc.drawRightString(width - left, y, f"Doctor: {invoice.get('doctor_name') or '-'}")
        y -= 14
        doc.drawString(left, y, f"Patient Contact: {invoice.get('patient_phone') or '-'}")

        y -= 26
        doc.setFont("Helvetica-Bold", 10)
        doc.drawString(left, y, "Description")
        doc.drawRightString(width - 260, y, "Qty")
        doc.drawRightString(width - 170, y, "Unit")
        doc.drawRightString(width - 80, y, "Total")
        y -= 8
        doc.line(left, y, width - left, y)
        y -= 15

        doc.setFont("Helvetica", 10)
        for item in invoice["items"]:
            if y < 120:
                doc.showPage()
                y = height - 60
                doc.setFont("Helvetica", 10)
            doc.drawString(left, y, item["description"][:48])
            doc.drawRightString(width - 260, y, str(item["quantity"]))
            doc.drawRightString(width - 170, y, f"{float(item['unit_price']):.2f}")
            doc.drawRightString(width - 80, y, f"{float(item['total_price']):.2f}")
            y -= 14

        y -= 10
        summary_rows = (
            ("Subtotal", invoice["subtotal"]),
            (f"Tax ({float(invoice['tax_percent']):.2f}%)", invoice["tax_amount"]),
            (f"Discount ({float(invoice['discount_percent']):.2f}%)", invoice["discount_amount"]),
            ("Grand Total", invoice["grand_total"]),
            ("Amount Paid", invoice["paid_total"]),
            ("Balance Due", invoice["balance_due"]),
        )
        for label, value in summary_rows:
            doc.setFont("Helvetica-Bold" if label in ("Grand Total", "Balance Due") else "Helvetica", 10)
            doc.drawRightString(width - 170, y, label)
            doc.drawRightString(width - 80, y, f"{float(value or 0):.2f}")
            y -= 14

        doc.setFont("Helvetica", 9)
        doc.drawString(left, 72, "Generated by MediCore ERP. This is a computer-generated invoice.")
        doc.save()
        return target

    def export_all_invoices_pdf(self, target_dir: str | Path | None = None) -> dict:
        if target_dir is None:
            destination = self.root_dir / "exports" / "invoices"
        else:
            destination = Path(target_dir)
        destination.mkdir(parents=True, exist_ok=True)

        rows = self.db.fetch_all("SELECT id, invoice_number FROM bills ORDER BY bill_date DESC, id DESC")
        exported: list[str] = []
        failed: list[dict] = []
        for row in rows:
            try:
                path = self.export_invoice_pdf(int(row["id"]), destination / f"{row['invoice_number']}.pdf")
                exported.append(str(path))
            except Exception as exc:
                failed.append({"bill_id": int(row["id"]), "invoice_number": row["invoice_number"], "error": str(exc)})

        return {
            "total": len(rows),
            "exported_count": len(exported),
            "failed_count": len(failed),
            "exported": exported,
            "failed": failed,
            "destination": str(destination),
        }

    def email_invoice(self, bill_id: int, to_email: str | None = None, pdf_path: str | Path | None = None) -> dict:
        invoice = self.get_invoice_details(bill_id)
        recipient = (to_email or invoice.get("patient_email") or "").strip()
        if not recipient:
            raise ValidationError("Recipient email is not available for this patient.")

        attachment = self.export_invoice_pdf(bill_id, pdf_path)
        config = self._smtp_config()

        msg = EmailMessage()
        msg["Subject"] = f"Invoice {invoice['invoice_number']} from {invoice.get('hospital_name') or 'MediCore Hospital'}"
        msg["From"] = config["from_email"]
        msg["To"] = recipient
        msg.set_content(
            "\n".join(
                (
                    f"Hello {invoice['patient_name']},",
                    "",
                    "Please find your invoice attached.",
                    f"Invoice Number: {invoice['invoice_number']}",
                    f"Grand Total: {float(invoice['grand_total']):.2f}",
                    f"Balance Due: {float(invoice['balance_due']):.2f}",
                    "",
                    "Regards,",
                    invoice.get("hospital_name") or "MediCore Hospital",
                )
            )
        )
        msg.add_attachment(attachment.read_bytes(), maintype="application", subtype="pdf", filename=attachment.name)

        if config["host"]:
            self._send_email(msg, config)
            return {"status": "sent", "recipient": recipient, "invoice_number": invoice["invoice_number"], "attachment": str(attachment)}

        outbox = self.root_dir / "exports" / "outbox"
        outbox.mkdir(parents=True, exist_ok=True)
        queued_path = outbox / f"{invoice['invoice_number']}_{recipient.replace('@', '_at_')}.eml"
        queued_path.write_bytes(msg.as_bytes())
        return {
            "status": "queued",
            "reason": "SMTP not configured. Email saved to outbox.",
            "recipient": recipient,
            "invoice_number": invoice["invoice_number"],
            "attachment": str(attachment),
            "queued_file": str(queued_path),
        }

    def batch_email_invoices(self, only_unpaid: bool = False, limit: int | None = None) -> dict:
        if only_unpaid:
            rows = self.db.fetch_all(
                """
                SELECT id
                FROM bills
                WHERE payment_status != 'Paid'
                ORDER BY bill_date DESC, id DESC
                """
            )
        else:
            rows = self.db.fetch_all("SELECT id FROM bills ORDER BY bill_date DESC, id DESC")

        bill_ids = [int(row["id"]) for row in rows]
        if limit is not None and limit > 0:
            bill_ids = bill_ids[:limit]

        sent: list[dict] = []
        queued: list[dict] = []
        failed: list[dict] = []

        for bill_id in bill_ids:
            try:
                result = self.email_invoice(bill_id)
                if result["status"] == "sent":
                    sent.append(result)
                else:
                    queued.append(result)
            except Exception as exc:
                failed.append({"bill_id": bill_id, "error": str(exc)})

        return {
            "total": len(bill_ids),
            "sent_count": len(sent),
            "queued_count": len(queued),
            "failed_count": len(failed),
            "sent": sent,
            "queued": queued,
            "failed": failed,
        }

    @staticmethod
    def _send_email(msg: EmailMessage, config: dict) -> None:
        if config["use_tls"]:
            server = smtplib.SMTP(config["host"], config["port"], timeout=15)
            try:
                server.starttls()
                if config["username"] and config["password"]:
                    server.login(config["username"], config["password"])
                server.send_message(msg)
            finally:
                server.quit()
            return

        server = smtplib.SMTP_SSL(config["host"], config["port"], timeout=15)
        try:
            if config["username"] and config["password"]:
                server.login(config["username"], config["password"])
            server.send_message(msg)
        finally:
            server.quit()

    def _smtp_config(self) -> dict:
        hospital = self.db.fetch_one("SELECT email, hospital_name FROM hospital_settings WHERE id = 1")
        default_from = (hospital["email"] if hospital else None) or "no-reply@medicore.local"
        host = os.getenv("MEDICORE_SMTP_HOST", "").strip()
        port = int(os.getenv("MEDICORE_SMTP_PORT", "587"))
        username = os.getenv("MEDICORE_SMTP_USERNAME", "").strip()
        password = os.getenv("MEDICORE_SMTP_PASSWORD", "")
        use_tls = os.getenv("MEDICORE_SMTP_USE_TLS", "1").strip().lower() not in {"0", "false", "no"}
        from_email = os.getenv("MEDICORE_SMTP_FROM", default_from).strip() or default_from
        return {
            "host": host,
            "port": port,
            "username": username,
            "password": password,
            "use_tls": use_tls,
            "from_email": from_email,
        }
