from decimal import Decimal

from app.extensions import db as database
from app.models import (
    Doctor,
    Medication,
    MedicationPresentation,
    MedicationRequest,
    MedicationRequestItem,
    OutboxMessage,
    Patient,
)
from app.services.email_outbox import (
    EmailDeliveryError,
    FakeEmailService,
    SmtpEmailService,
    build_email_html,
    confirm_and_send_request_email,
    retry_outbox_message,
)


class FailingEmailService:
    def send(self, recipient, subject, html_body):
        raise EmailDeliveryError("fallo simulado")


def seed_saved_request(title="Dra.", patient_name="Paciente Ejemplo"):
    patient = Patient(full_name=patient_name, administrative_data={"dni": "123 ficticio"})
    doctor = Doctor(title=title, full_name="Medica Ejemplo", email="medica@example.com")
    medication = Medication(display_name="Losartan")
    database.session.add_all([patient, doctor, medication])
    database.session.flush()
    presentation = MedicationPresentation(
        medication=medication,
        type="Comprimidos",
        dose_value=Decimal("50"),
        dose_unit="mg",
        default_boxes=2,
    )
    request = MedicationRequest(
        patient=patient,
        doctor=doctor,
        status="PENDING",
        subject="Solicitud",
    )
    request.items.append(
        MedicationRequestItem(
            medication=medication,
            presentation=presentation,
            medication_name="Losartan",
            presentation_type="Comprimidos",
            dose_value=Decimal("50"),
            dose_unit="mg",
            boxes=2,
        )
    )
    database.session.add_all([presentation, request])
    database.session.commit()
    return request


def test_email_generation_uses_doctor_salutation_patient_and_items(db):
    request = seed_saved_request(title="Dra.")

    body = build_email_html(request)

    assert "Dra. Medica Ejemplo" in body
    assert "Paciente Ejemplo" in body
    assert "Losartan" in body
    assert "50 mg" in body
    assert "2 caja(s)" in body


def test_email_generation_supports_dr_salutation(db):
    request = seed_saved_request(title="Dr.")

    assert "Dr. Medica Ejemplo" in build_email_html(request)


def test_email_generation_escapes_patient_and_note(db):
    request = seed_saved_request(patient_name="<script>alert(1)</script>")

    outbox = confirm_and_send_request_email(
        request.id,
        note="<script>alert(2)</script>",
        email_service=FakeEmailService(),
    )

    assert outbox.status == "SENT"
    assert "<script" not in outbox.html_body.lower()
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in outbox.html_body
    assert "&lt;script&gt;alert(2)&lt;/script&gt;" in outbox.html_body


def test_confirm_send_uses_fake_provider_and_updates_request(db):
    FakeEmailService.sent_messages.clear()
    request = seed_saved_request()

    outbox = confirm_and_send_request_email(request.id, email_service=FakeEmailService())

    assert outbox.status == "SENT"
    assert outbox.attempts == 1
    assert outbox.sent_at is not None
    assert request.status == "SENT"
    assert request.generated_html
    assert len(FakeEmailService.sent_messages) == 1


def test_smtp_provider_can_be_simulated(app, db, monkeypatch):
    sent = []

    class FakeSmtp:
        def __init__(self, host, port, timeout):
            self.host = host
            self.port = port
            self.timeout = timeout

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def starttls(self):
            sent.append("tls")

        def login(self, username, password):
            sent.append((username, password))

        def send_message(self, message):
            sent.append(message["To"])

    monkeypatch.setattr("app.services.email_outbox.smtplib.SMTP", FakeSmtp)
    app.config.update(
        MAIL_DEFAULT_SENDER="app@example.com",
        SMTP_HOST="smtp.example.com",
        SMTP_PORT=2525,
        SMTP_USERNAME="user",
        SMTP_PASSWORD="pass",
        SMTP_USE_TLS=True,
    )
    request = seed_saved_request()

    outbox = confirm_and_send_request_email(request.id, email_service=SmtpEmailService())

    assert outbox.status == "SENT"
    assert sent == ["tls", ("user", "pass"), "medica@example.com"]


def test_failed_send_keeps_outbox_for_retry(db):
    request = seed_saved_request()

    outbox = confirm_and_send_request_email(request.id, email_service=FailingEmailService())

    assert outbox.status == "ERROR"
    assert outbox.attempts == 1
    assert outbox.last_error == "fallo simulado"
    assert request.status == "EMAIL_ERROR"
    assert OutboxMessage.query.count() == 1


def test_retry_reuses_same_outbox_message(db):
    request = seed_saved_request()
    failed = confirm_and_send_request_email(request.id, email_service=FailingEmailService())

    retried = retry_outbox_message(failed.id, email_service=FakeEmailService())

    assert retried.id == failed.id
    assert retried.status == "SENT"
    assert retried.attempts == 2
    assert OutboxMessage.query.count() == 1
    assert request.status == "SENT"


def test_confirm_does_not_duplicate_outbox_for_same_request(db):
    request = seed_saved_request()

    first = confirm_and_send_request_email(request.id, email_service=FakeEmailService())
    second = confirm_and_send_request_email(request.id, email_service=FakeEmailService())

    assert first.id == second.id
    assert OutboxMessage.query.count() == 1
    assert second.attempts == 1


def test_confirm_after_error_updates_same_outbox_message(db):
    request = seed_saved_request()
    failed = confirm_and_send_request_email(request.id, email_service=FailingEmailService())

    sent = confirm_and_send_request_email(
        request.id,
        subject="Asunto actualizado",
        note="Nueva observacion",
        email_service=FakeEmailService(),
    )

    assert sent.id == failed.id
    assert sent.status == "SENT"
    assert sent.subject == "Asunto actualizado"
    assert "Nueva observacion" in sent.html_body
    assert sent.attempts == 2
    assert OutboxMessage.query.count() == 1


def test_email_preview_and_outbox_pages_render(client, db):
    request = seed_saved_request()
    confirm_and_send_request_email(request.id, email_service=FakeEmailService())

    preview = client.get(f"/solicitudes/{request.id}/correo")
    outbox = client.get("/bandeja-salida")

    assert preview.status_code == 200
    assert "Revisar correo antes de enviar" in preview.get_data(as_text=True)
    assert "Confirmar envio" in preview.get_data(as_text=True)
    assert outbox.status_code == 200
    assert "Envios y reintentos" in outbox.get_data(as_text=True)
    assert request.public_code in outbox.get_data(as_text=True)


def test_email_api_send_and_retry_routes(client, db):
    request = seed_saved_request()

    sent = client.post(
        f"/api/requests/{request.id}/email/send",
        json={"subject": "Receta", "note": "Gracias"},
    )
    retry = client.post(f"/api/outbox/{OutboxMessage.query.one().id}/retry", json={})

    assert sent.status_code == 200
    assert sent.get_json()["outbox"]["status"] == "SENT"
    assert retry.status_code == 400
    assert "pendiente" in retry.get_json()["error"]
