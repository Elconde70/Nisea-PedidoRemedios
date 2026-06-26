import html
import smtplib
from datetime import datetime
from email.message import EmailMessage

from flask import current_app

from app.extensions import db
from app.models import MedicationRequest, OutboxMessage
from app.services.medication_catalog import format_decimal


class EmailOutboxError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


class EmailDeliveryError(RuntimeError):
    pass


class EmailService:
    def send(self, recipient, subject, html_body):
        raise NotImplementedError


class FakeEmailService(EmailService):
    sent_messages = []

    def send(self, recipient, subject, html_body):
        self.sent_messages.append(
            {
                "recipient": recipient,
                "subject": subject,
                "html_body": html_body,
            }
        )


class SmtpEmailService(EmailService):
    def send(self, recipient, subject, html_body):
        sender = current_app.config.get("MAIL_DEFAULT_SENDER")
        host = current_app.config.get("SMTP_HOST")
        port = int(current_app.config.get("SMTP_PORT") or 587)
        username = current_app.config.get("SMTP_USERNAME")
        password = current_app.config.get("SMTP_PASSWORD")
        use_tls = bool(current_app.config.get("SMTP_USE_TLS"))

        if not sender or not host:
            raise EmailDeliveryError("SMTP no esta configurado.")

        message = EmailMessage()
        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content("Este correo requiere un cliente compatible con HTML.")
        message.add_alternative(html_body, subtype="html")

        try:
            with smtplib.SMTP(host, port, timeout=20) as smtp:
                if use_tls:
                    smtp.starttls()
                if username:
                    smtp.login(username, password or "")
                smtp.send_message(message)
        except OSError as error:
            raise EmailDeliveryError("No se pudo conectar con el servidor SMTP.") from error
        except smtplib.SMTPException as error:
            raise EmailDeliveryError("El servidor SMTP rechazo el envio.") from error


def get_email_service():
    provider = str(current_app.config.get("EMAIL_PROVIDER") or "fake").lower()
    if provider == "smtp":
        return SmtpEmailService()
    return FakeEmailService()


def get_request_or_error(request_id):
    medication_request = db.session.get(MedicationRequest, request_id)
    if not medication_request:
        raise EmailOutboxError("Solicitud no encontrada.", 404)
    return medication_request


def get_outbox_or_error(outbox_id):
    outbox_message = db.session.get(OutboxMessage, outbox_id)
    if not outbox_message:
        raise EmailOutboxError("Mensaje de bandeja no encontrado.", 404)
    return outbox_message


def build_email_subject(medication_request, subject=None):
    custom_subject = (subject or "").strip()
    if custom_subject:
        return custom_subject[:240]
    return f"Solicitud de medicamentos - {medication_request.patient.full_name}"


def doctor_salutation(doctor):
    title = (doctor.title or "").strip().lower()
    if title.startswith("dra"):
        return "Dra."
    if title.startswith("dr"):
        return "Dr."
    return "Dr./Dra."


def patient_admin_rows(patient):
    data = patient.administrative_data or {}
    rows = []
    for key in sorted(data):
        value = data.get(key)
        if value in (None, ""):
            continue
        rows.append(
            "<li><strong>{key}:</strong> {value}</li>".format(
                key=html.escape(str(key).replace("_", " ").title()),
                value=html.escape(str(value)),
            )
        )
    return "".join(rows)


def build_email_html(medication_request, note=None):
    patient_name = html.escape(medication_request.patient.full_name)
    doctor_name = html.escape(medication_request.doctor.full_name)
    salutation = doctor_salutation(medication_request.doctor)
    public_code = html.escape(medication_request.public_code)
    safe_note = html.escape((note or "").strip()).replace("\n", "<br>")

    items = []
    for item in medication_request.items:
        items.append(
            (
                "<li>"
                "<strong>{medication}</strong>: {presentation}, {dose} {unit}, {boxes} caja(s)"
                "</li>"
            ).format(
                medication=html.escape(item.medication_name),
                presentation=html.escape(item.presentation_type),
                dose=html.escape(format_decimal(item.dose_value)),
                unit=html.escape(item.dose_unit),
                boxes=html.escape(str(item.boxes)),
            )
        )

    note_block = ""
    if safe_note:
        note_block = f"<p><strong>Observacion:</strong><br>{safe_note}</p>"

    admin_rows = patient_admin_rows(medication_request.patient)
    admin_block = ""
    if admin_rows:
        admin_block = f"<p><strong>Datos del paciente:</strong></p><ul>{admin_rows}</ul>"

    return (
        "<p>{salutation} {doctor_name}:</p>"
        "<p>Solicito la receta de los siguientes medicamentos para {patient_name}.</p>"
        "<ul>{items}</ul>"
        "{admin_block}"
        "{note_block}"
        "<p>Solicitud interna: {public_code}</p>"
        "<p>Muchas gracias.</p>"
    ).format(
        salutation=salutation,
        doctor_name=doctor_name,
        patient_name=patient_name,
        items="".join(items),
        admin_block=admin_block,
        note_block=note_block,
        public_code=public_code,
    )


def preview_request_email(request_id, subject=None, note=None):
    medication_request = get_request_or_error(request_id)
    return {
        "request": medication_request,
        "recipient": medication_request.doctor.email,
        "subject": build_email_subject(medication_request, subject),
        "html_body": build_email_html(medication_request, note),
    }


def latest_outbox_for_request(medication_request):
    return (
        OutboxMessage.query.filter_by(request_id=medication_request.id)
        .order_by(OutboxMessage.created_at.desc(), OutboxMessage.id.desc())
        .first()
    )


def enqueue_request_email(request_id, subject=None, note=None):
    medication_request = get_request_or_error(request_id)
    existing = latest_outbox_for_request(medication_request)
    if existing:
        if existing.status != "SENT":
            preview = preview_request_email(request_id, subject=subject, note=note)
            medication_request.subject = preview["subject"]
            medication_request.generated_html = preview["html_body"]
            medication_request.status = "QUEUED"
            existing.recipient = preview["recipient"]
            existing.subject = preview["subject"]
            existing.html_body = preview["html_body"]
            existing.status = "PENDING"
            existing.last_error = None
            db.session.commit()
        return existing, False

    preview = preview_request_email(request_id, subject=subject, note=note)
    medication_request.subject = preview["subject"]
    medication_request.generated_html = preview["html_body"]
    medication_request.status = "QUEUED"

    outbox_message = OutboxMessage(
        request=medication_request,
        recipient=preview["recipient"],
        subject=preview["subject"],
        html_body=preview["html_body"],
        status="PENDING",
        attempts=0,
    )
    db.session.add(outbox_message)
    db.session.commit()
    return outbox_message, True


def send_outbox_message(outbox_message, email_service=None):
    if outbox_message.status == "SENT":
        return outbox_message

    outbox_message.status = "PROCESSING"
    outbox_message.attempts += 1
    outbox_message.last_error = None
    outbox_message.request.status = "QUEUED"
    db.session.commit()

    service = email_service or get_email_service()
    try:
        service.send(outbox_message.recipient, outbox_message.subject, outbox_message.html_body)
    except Exception as error:
        outbox_message.status = "ERROR"
        outbox_message.last_error = str(error)[:500] or "Error de envio."
        outbox_message.request.status = "EMAIL_ERROR"
        db.session.commit()
        return outbox_message

    outbox_message.status = "SENT"
    outbox_message.sent_at = datetime.utcnow()
    outbox_message.last_error = None
    outbox_message.request.status = "SENT"
    outbox_message.request.generated_html = outbox_message.html_body
    outbox_message.request.subject = outbox_message.subject
    db.session.commit()
    return outbox_message


def confirm_and_send_request_email(request_id, subject=None, note=None, email_service=None):
    outbox_message, _ = enqueue_request_email(request_id, subject=subject, note=note)
    return send_outbox_message(outbox_message, email_service=email_service)


def retry_outbox_message(outbox_id, email_service=None):
    outbox_message = get_outbox_or_error(outbox_id)
    if outbox_message.status not in {"ERROR", "PENDING", "PROCESSING"}:
        raise EmailOutboxError("Este mensaje no esta pendiente de reintento.")
    return send_outbox_message(outbox_message, email_service=email_service)


def outbox_to_dict(outbox_message):
    return {
        "id": outbox_message.id,
        "request_id": outbox_message.request_id,
        "request_public_code": outbox_message.request.public_code,
        "recipient": outbox_message.recipient,
        "subject": outbox_message.subject,
        "status": outbox_message.status,
        "attempts": outbox_message.attempts,
        "last_error": outbox_message.last_error,
        "sent_at": outbox_message.sent_at.isoformat() if outbox_message.sent_at else None,
    }
