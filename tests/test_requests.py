from decimal import Decimal

from app.extensions import db as database
from app.models import Doctor, Medication, MedicationPresentation, MedicationRequest, Patient


def seed_request_data():
    patient = Patient(full_name="Paciente Ejemplo", administrative_data={})
    doctor = Doctor(title="Dra.", full_name="Medica Ejemplo", email="medica@example.com")
    medication = Medication(display_name="Losartan")
    other = Medication(display_name="Atenolol")
    database.session.add_all([patient, doctor, medication, other])
    database.session.flush()
    presentation = MedicationPresentation(
        medication=medication,
        type="Comprimidos",
        dose_value=Decimal("50"),
        dose_unit="mg",
        default_boxes=2,
    )
    other_presentation = MedicationPresentation(
        medication=other,
        type="Comprimidos",
        dose_value=Decimal("25"),
        dose_unit="mg",
        default_boxes=1,
    )
    database.session.add_all([presentation, other_presentation])
    database.session.commit()
    return patient, doctor, medication, presentation, other, other_presentation


def item_payload(medication, presentation, boxes=None):
    return {
        "medication_id": medication.id,
        "presentation_id": presentation.id,
        "presentation_type": presentation.type,
        "dose_value": str(presentation.dose_value),
        "dose_unit": presentation.dose_unit,
        "boxes": presentation.default_boxes if boxes is None else boxes,
    }


def test_create_pending_request_with_one_medication(client, db):
    _, doctor, medication, presentation, _, _ = seed_request_data()

    response = client.post(
        "/api/requests",
        json={"doctor_id": doctor.id, "items": [item_payload(medication, presentation)]},
    )

    payload = response.get_json()
    saved = MedicationRequest.query.one()
    assert response.status_code == 201
    assert payload["request"]["status"] == "PENDING"
    assert len(payload["request"]["items"]) == 1
    assert saved.generated_html is None
    assert saved.outbox_messages == []
    assert saved.items[0].medication_name == "Losartan"
    assert saved.items[0].presentation_type == "Comprimidos"
    assert saved.items[0].dose_unit == "mg"
    assert saved.items[0].boxes == 2


def test_create_pending_request_with_multiple_medications(client, db):
    _, doctor, medication, presentation, other, other_presentation = seed_request_data()

    response = client.post(
        "/api/requests",
        json={
            "doctor_id": doctor.id,
            "items": [item_payload(medication, presentation), item_payload(other, other_presentation)],
        },
    )

    assert response.status_code == 201
    assert len(MedicationRequest.query.one().items) == 2


def test_create_request_with_new_presentation(client, db):
    _, doctor, medication, _, _, _ = seed_request_data()

    response = client.post(
        "/api/requests",
        json={
            "doctor_id": doctor.id,
            "items": [
                {
                    "medication_id": medication.id,
                    "presentation_type": "Jarabe",
                    "dose_value": "12.5",
                    "dose_unit": "mg",
                    "boxes": 1,
                }
            ],
        },
    )

    saved = MedicationRequest.query.one()
    assert response.status_code == 201
    assert saved.items[0].presentation_type == "Jarabe"
    assert saved.items[0].dose_value == Decimal("12.500")
    assert MedicationPresentation.query.filter_by(type="Jarabe").one().default_boxes == 1


def test_edited_existing_presentation_requires_save_as_new(client, db):
    _, doctor, medication, presentation, _, _ = seed_request_data()

    response = client.post(
        "/api/requests",
        json={
            "doctor_id": doctor.id,
            "items": [
                {
                    **item_payload(medication, presentation),
                    "dose_value": "100",
                    "boxes": 1,
                }
            ],
        },
    )

    assert response.status_code == 400
    assert "Guardala como nueva" in response.get_json()["error"]
    assert MedicationRequest.query.count() == 0


def test_edited_existing_presentation_can_be_saved_as_new(client, db):
    _, doctor, medication, presentation, _, _ = seed_request_data()

    response = client.post(
        "/api/requests",
        json={
            "doctor_id": doctor.id,
            "items": [
                {
                    **item_payload(medication, presentation),
                    "dose_value": "100",
                    "boxes": 1,
                    "save_as_new_presentation": True,
                }
            ],
        },
    )

    saved = MedicationRequest.query.one()
    assert response.status_code == 201
    assert saved.items[0].dose_value == Decimal("100.000")
    assert saved.items[0].presentation_id != presentation.id
    assert MedicationPresentation.query.count() == 3


def test_request_rejects_missing_fields(client, db):
    _, doctor, medication, _, _, _ = seed_request_data()

    response = client.post(
        "/api/requests",
        json={"doctor_id": doctor.id, "items": [{"medication_id": medication.id, "boxes": 1}]},
    )

    assert response.status_code == 400
    assert MedicationRequest.query.count() == 0


def test_request_rejects_invalid_boxes(client, db):
    _, doctor, medication, presentation, _, _ = seed_request_data()
    payload = item_payload(medication, presentation, boxes=0)

    response = client.post("/api/requests", json={"doctor_id": doctor.id, "items": [payload]})

    assert response.status_code == 400
    assert "cajas" in response.get_json()["error"]


def test_request_rejects_duplicate_items_unless_confirmed(client, db):
    _, doctor, medication, presentation, _, _ = seed_request_data()
    payload = item_payload(medication, presentation)

    rejected = client.post("/api/requests", json={"doctor_id": doctor.id, "items": [payload, payload]})
    accepted = client.post(
        "/api/requests",
        json={"doctor_id": doctor.id, "allow_duplicates": True, "items": [payload, payload]},
    )

    assert rejected.status_code == 400
    assert accepted.status_code == 201
    assert len(MedicationRequest.query.one().items) == 2


def test_request_idempotency_prevents_double_click(client, db):
    _, doctor, medication, presentation, _, _ = seed_request_data()
    payload = {"doctor_id": doctor.id, "items": [item_payload(medication, presentation)]}

    first = client.post("/api/requests", json=payload)
    second = client.post("/api/requests", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert MedicationRequest.query.count() == 1


def test_new_request_page_is_card_based(client, db):
    _, _, _, _, _, _ = seed_request_data()

    response = client.get("/solicitudes/nueva")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Guardar solicitud pendiente" in html
    assert "data-request-item-template" in html
    assert "Agregar medicamento" in html
    assert "Confirmar duplicados" in html
