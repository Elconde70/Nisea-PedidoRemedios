from decimal import Decimal

from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Doctor, Medication, MedicationPresentation, MedicationRequest, MedicationRequestItem
from app.models.request import build_idempotency_hash
from app.services.medication_catalog import CatalogError, create_presentation, format_decimal, parse_boxes, parse_dose
from app.services.patient_doctors import DirectoryError, get_active_patient


class RequestError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


def get_active_doctor_or_error(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor or not doctor.active:
        raise RequestError("Selecciona un medico activo.")
    return doctor


def get_active_medication_or_error(medication_id):
    medication = db.session.get(Medication, medication_id)
    if not medication or not medication.active:
        raise RequestError("Selecciona un medicamento valido.")
    return medication


def get_presentation_or_error(presentation_id, medication_id):
    presentation = db.session.get(MedicationPresentation, presentation_id)
    if not presentation or not presentation.active or presentation.medication_id != medication_id:
        raise RequestError("La presentacion no corresponde al medicamento seleccionado.")
    return presentation


def decimal_equals(left, right):
    return Decimal(left).quantize(Decimal("0.001")) == Decimal(right).quantize(Decimal("0.001"))


def presentation_matches_payload(presentation, item_payload):
    return (
        presentation.type == str(item_payload.get("presentation_type") or item_payload.get("type") or "").strip()
        and decimal_equals(presentation.dose_value, parse_dose(item_payload.get("dose_value")))
        and presentation.dose_unit == str(item_payload.get("dose_unit") or "").strip().lower()
        and presentation.default_boxes == parse_boxes(item_payload.get("boxes") or item_payload.get("default_boxes"))
    )


def build_request_item(item_payload):
    medication = get_active_medication_or_error(item_payload.get("medication_id"))
    presentation = None
    presentation_id = item_payload.get("presentation_id")
    boxes = parse_boxes(item_payload.get("boxes"))

    if presentation_id:
        presentation = get_presentation_or_error(presentation_id, medication.id)
        edited_values = {
            "type": item_payload.get("presentation_type") or presentation.type,
            "dose_value": item_payload.get("dose_value") or presentation.dose_value,
            "dose_unit": item_payload.get("dose_unit") or presentation.dose_unit,
            "default_boxes": boxes,
        }
        if not presentation_matches_payload(presentation, {**edited_values, "boxes": boxes}):
            if not item_payload.get("save_as_new_presentation"):
                raise RequestError("La presentacion fue modificada. Guardala como nueva para continuar.")
            presentation = create_presentation(medication.id, edited_values)
            presentation = db.session.get(MedicationPresentation, presentation["id"])
    else:
        presentation = create_presentation(
            medication.id,
            {
                "type": item_payload.get("presentation_type"),
                "dose_value": item_payload.get("dose_value"),
                "dose_unit": item_payload.get("dose_unit"),
                "default_boxes": boxes,
            },
        )
        presentation = db.session.get(MedicationPresentation, presentation["id"])

    return MedicationRequestItem(
        medication_id=medication.id,
        presentation_id=presentation.id,
        medication_name=medication.display_name,
        presentation_type=presentation.type,
        dose_value=presentation.dose_value,
        dose_unit=presentation.dose_unit,
        boxes=boxes,
        status="REQUESTED",
    )


def request_to_dict(request):
    return {
        "id": request.id,
        "public_code": request.public_code,
        "status": request.status,
        "doctor": {
            "id": request.doctor.id,
            "label": f"{request.doctor.title} {request.doctor.full_name}".strip(),
            "email": request.doctor.email,
        },
        "patient": {
            "id": request.patient.id,
            "full_name": request.patient.full_name,
        },
        "items": [
            {
                "id": item.id,
                "medication_id": item.medication_id,
                "presentation_id": item.presentation_id,
                "medication_name": item.medication_name,
                "presentation_type": item.presentation_type,
                "dose_value": format_decimal(item.dose_value),
                "dose_unit": item.dose_unit,
                "boxes": item.boxes,
                "status": item.status,
            }
            for item in request.items
        ],
    }


def create_pending_request(payload):
    payload = payload or {}
    patient = get_active_patient(create=True)
    doctor = get_active_doctor_or_error(payload.get("doctor_id"))
    raw_items = payload.get("items") or []
    if not raw_items:
        raise RequestError("Agrega al menos un medicamento.")

    request_items = [build_request_item(item) for item in raw_items]
    seen = set()
    for item in request_items:
        key = (item.medication_id, item.presentation_id, str(item.dose_value), item.dose_unit, item.boxes)
        if key in seen and not payload.get("allow_duplicates"):
            raise RequestError("Hay medicamentos repetidos. Confirma duplicados para continuar.")
        seen.add(key)

    medication_request = MedicationRequest(
        patient_id=patient.id,
        doctor_id=doctor.id,
        status="PENDING",
        subject=f"Solicitud de medicamentos - {patient.full_name}",
        generated_html=None,
    )
    medication_request.items.extend(request_items)
    medication_request.idempotency_hash = build_idempotency_hash(patient.id, doctor.id, request_items)

    db.session.add(medication_request)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise RequestError("Esta solicitud ya fue guardada. No se creo un duplicado.", 409) from error

    return medication_request
