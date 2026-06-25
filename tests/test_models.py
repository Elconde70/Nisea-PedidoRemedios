import re
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import (
    AuditEvent,
    Doctor,
    Medication,
    MedicationPresentation,
    MedicationRequest,
    MedicationRequestItem,
    OutboxMessage,
    Patient,
)


def persist_base_entities(db):
    patient = Patient(full_name="Paciente Ejemplo", administrative_data={"dni": "ficticio"})
    doctor = Doctor(title=" Dra. ", full_name=" Medica Ejemplo ", email=" DOCTORA@example.COM ")
    medication = Medication(display_name=" Losartan ")
    presentation = MedicationPresentation(
        medication=medication,
        type=" Comprimidos ",
        dose_value=Decimal("50"),
        dose_unit="Miligramos",
        default_boxes=2,
        is_default=True,
    )
    db.session.add_all([patient, doctor, medication, presentation])
    db.session.commit()
    return patient, doctor, medication, presentation


def test_create_and_retrieve_entities_with_normalization(db):
    patient, doctor, medication, presentation = persist_base_entities(db)

    assert db.session.get(Patient, patient.id).full_name == "Paciente Ejemplo"
    assert doctor.email == "doctora@example.com"
    assert doctor.full_name == "Medica Ejemplo"
    assert medication.display_name == "Losartan"
    assert medication.normalized_name == "losartan"
    assert presentation.type == "Comprimidos"
    assert presentation.dose_unit == "mg"
    assert presentation.default_boxes == 2


def test_unique_doctor_email_and_medication_name(db):
    persist_base_entities(db)

    db.session.add(Doctor(title="Dra.", full_name="Duplicada", email="doctora@EXAMPLE.com"))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()

    db.session.add(Medication(display_name="Losartán"))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_unique_exact_medication_presentation(db):
    _, _, medication, _ = persist_base_entities(db)

    db.session.add(
        MedicationPresentation(
            medication=medication,
            type="Comprimidos",
            dose_value=Decimal("50"),
            dose_unit="mg",
            default_boxes=2,
        )
    )
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_request_relations_public_code_hash_outbox_and_audit(db):
    patient, doctor, medication, presentation = persist_base_entities(db)
    medication_name = medication.display_name
    presentation_type = presentation.type
    dose_value = presentation.dose_value
    dose_unit = presentation.dose_unit
    default_boxes = presentation.default_boxes

    request = MedicationRequest(
        patient=patient,
        doctor=doctor,
        subject=" Solicitud de receta ",
        generated_html="<p>Pedido</p>",
    )
    request.items.append(
        MedicationRequestItem(
            medication=medication,
            presentation=presentation,
            medication_name=medication_name,
            presentation_type=presentation_type,
            dose_value=dose_value,
            dose_unit=dose_unit,
            boxes=default_boxes,
        )
    )
    request.outbox_messages.append(
        OutboxMessage(
            recipient=" MEDICO@example.COM ",
            subject=" Receta ",
            html_body="<p>Pedido</p>",
        )
    )
    db.session.add(
        AuditEvent(
            user="tester",
            action="create",
            entity="MedicationRequest",
            detail={"source": "test"},
        )
    )
    db.session.add(request)
    db.session.commit()

    saved = MedicationRequest.query.one()
    assert re.match(r"REQ-\d{8}-[0-9A-F]{6}", saved.public_code)
    assert len(saved.idempotency_hash) == 64
    assert saved.subject == "Solicitud de receta"
    assert saved.patient.full_name == "Paciente Ejemplo"
    assert saved.doctor.email == "doctora@example.com"
    assert saved.items[0].presentation_id == presentation.id
    assert saved.outbox_messages[0].recipient == "medico@example.com"
    assert AuditEvent.query.one().detail == {"source": "test"}


def test_request_must_have_at_least_one_item(db):
    patient, doctor, _, _ = persist_base_entities(db)
    db.session.add(MedicationRequest(patient=patient, doctor=doctor, subject="Sin items"))

    with pytest.raises(ValueError, match="at least one item"):
        db.session.commit()


def test_historical_item_copy_does_not_change_when_presentation_changes(db):
    patient, doctor, medication, presentation = persist_base_entities(db)
    request = MedicationRequest(patient=patient, doctor=doctor, subject="Solicitud")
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
    db.session.add(request)
    db.session.commit()

    presentation.type = "Capsulas"
    presentation.dose_value = Decimal("100")
    presentation.default_boxes = 1
    medication.display_name = "Losartan actualizado"
    db.session.commit()

    item = MedicationRequestItem.query.one()
    assert item.medication_name == "Losartan"
    assert item.presentation_type == "Comprimidos"
    assert item.dose_value == Decimal("50.000")
    assert item.dose_unit == "mg"
    assert item.boxes == 2


def test_duplicate_idempotency_hash_is_rejected(db):
    patient, doctor, medication, presentation = persist_base_entities(db)

    for subject in ("Solicitud 1", "Solicitud 2"):
        request = MedicationRequest(patient=patient, doctor=doctor, subject=subject)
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
        db.session.add(request)
        if subject == "Solicitud 1":
            db.session.commit()

    with pytest.raises(IntegrityError):
        db.session.commit()
