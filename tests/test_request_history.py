from decimal import Decimal

from app.extensions import db as database
from app.models import AuditEvent, Doctor, Medication, MedicationPresentation, MedicationRequest, MedicationRequestItem, Patient
from app.services.request_history import derive_request_item_status, filtered_requests


def seed_history_request(index=1, doctor=None, item_statuses=None, medication_prefix="Medicamento"):
    patient = Patient(full_name=f"Paciente {index}", administrative_data={})
    doctor = doctor or Doctor(title="Dra.", full_name=f"Medica {index}", email=f"medica{index}@example.com")
    database.session.add_all([patient, doctor])
    database.session.flush()

    request = MedicationRequest(
        patient=patient,
        doctor=doctor,
        status="SENT",
        subject=f"Solicitud {index}",
        idempotency_hash=f"hash-history-{index}",
    )
    for position, status in enumerate(item_statuses or ["REQUESTED"], start=1):
        medication = Medication(display_name=f"{medication_prefix} {index}-{position}")
        presentation = MedicationPresentation(
            medication=medication,
            type="Comprimidos",
            dose_value=Decimal("50"),
            dose_unit="mg",
            default_boxes=position,
        )
        request.items.append(
            MedicationRequestItem(
                medication=medication,
                presentation=presentation,
                medication_name=medication.display_name,
                presentation_type=presentation.type,
                dose_value=presentation.dose_value,
                dose_unit=presentation.dose_unit,
                boxes=position,
                status=status,
            )
        )
        database.session.add_all([medication, presentation])
    database.session.add(request)
    database.session.commit()
    return request


def test_history_empty_list_renders(client, db):
    response = client.get("/historial")

    assert response.status_code == 200
    assert "No hay solicitudes para mostrar" in response.get_data(as_text=True)


def test_history_list_is_paginated(client, db):
    for index in range(12):
        seed_history_request(index=index + 1)

    response = client.get("/historial")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Pagina 1 de 2" in html
    assert html.count("Detalle") >= 10


def test_history_filters_by_medication_doctor_status_and_date(client, db):
    doctor = Doctor(title="Dr.", full_name="Filtro Medico", email="filtro@example.com")
    matching = seed_history_request(index=20, doctor=doctor, item_statuses=["RECEIVED"], medication_prefix="Atorvastatina")
    seed_history_request(index=21, item_statuses=["REQUESTED"], medication_prefix="Losartan")

    response = client.get(
        f"/historial?q=Atorvastatina&doctor_id={doctor.id}&item_status=RECEIVED&date_from={matching.created_at:%Y-%m-%d}&date_to={matching.created_at:%Y-%m-%d}"
    )
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert matching.public_code in html
    assert "Losartan" not in html


def test_request_detail_renders_items_and_outbox_action(client, db):
    request = seed_history_request(index=30, item_statuses=["REQUESTED", "PRESCRIBED"])

    response = client.get(f"/solicitudes/{request.id}")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert request.public_code in html
    assert "Estado del medicamento" in html
    assert "Mixto" in html
    assert "Ver correo" in html


def test_update_item_status_changes_only_selected_item_and_creates_audit(client, db):
    request = seed_history_request(index=40, item_statuses=["REQUESTED", "REQUESTED"])
    first, second = request.items

    response = client.put(f"/api/request-items/{first.id}/status", json={"status": "RECEIVED"})

    assert response.status_code == 200
    assert response.get_json()["audit_created"] is True
    assert first.status == "RECEIVED"
    assert second.status == "REQUESTED"
    audit = AuditEvent.query.one()
    assert audit.action == "update_item_status"
    assert audit.detail["previous_status"] == "REQUESTED"
    assert audit.detail["new_status"] == "RECEIVED"


def test_general_status_is_derived_from_three_distinct_item_states(db):
    request = seed_history_request(index=50, item_statuses=["REQUESTED", "PRESCRIBED", "RECEIVED"])

    assert derive_request_item_status(request) == "MIXED"


def test_update_item_status_rejects_invalid_and_missing_items(client, db):
    request = seed_history_request(index=60)

    invalid = client.put(f"/api/request-items/{request.items[0].id}/status", json={"status": "INVALID"})
    missing = client.put("/api/request-items/9999/status", json={"status": "RECEIVED"})

    assert invalid.status_code == 400
    assert missing.status_code == 404


def test_filtered_requests_service_returns_expected_summary(db):
    request = seed_history_request(index=70, item_statuses=["CANCELLED"])

    pagination, entries = filtered_requests({"item_status": "CANCELLED"}, page=1, per_page=10)

    assert pagination.total == 1
    assert entries[0]["public_code"] == request.public_code
    assert entries[0]["item_status_label"] == "Cancelado"


def test_history_responsive_contract(client, db):
    seed_history_request(index=80)

    response = client.get("/historial")
    html = response.get_data(as_text=True)

    assert "md:hidden" in html
    assert "hidden overflow-x-auto" in html
    assert "Ver detalle" in html
