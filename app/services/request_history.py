from datetime import datetime, time

from sqlalchemy import or_
from sqlalchemy.orm import selectinload

from app.extensions import db
from app.models import AuditEvent, Doctor, MedicationRequest, MedicationRequestItem
from app.services.medication_catalog import format_decimal


ITEM_STATUSES = {
    "REQUESTED": "Solicitado",
    "SENT_TO_DOCTOR": "Enviado al medico",
    "PRESCRIBED": "Recetado",
    "RECEIVED": "Recibido",
    "CANCELLED": "Cancelado",
}


class HistoryError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


def parse_date(value, end_of_day=False):
    if not value:
        return None
    try:
        parsed = datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError as error:
        raise HistoryError("La fecha debe tener formato AAAA-MM-DD.") from error
    return datetime.combine(parsed, time.max if end_of_day else time.min)


def derive_request_item_status(medication_request):
    statuses = {item.status for item in medication_request.items}
    if not statuses:
        return "WITHOUT_ITEMS"
    if len(statuses) == 1:
        return next(iter(statuses))
    return "MIXED"


def status_label(status):
    if status == "MIXED":
        return "Mixto"
    if status == "WITHOUT_ITEMS":
        return "Sin items"
    return ITEM_STATUSES.get(status, status)


def request_summary(medication_request):
    item_status = derive_request_item_status(medication_request)
    return {
        "id": medication_request.id,
        "public_code": medication_request.public_code,
        "created_at": medication_request.created_at,
        "doctor": medication_request.doctor,
        "patient": medication_request.patient,
        "request_status": medication_request.status,
        "item_status": item_status,
        "item_status_label": status_label(item_status),
        "items_count": len(medication_request.items),
        "items": medication_request.items,
    }


def item_to_dict(item):
    return {
        "id": item.id,
        "request_id": item.request_id,
        "medication_name": item.medication_name,
        "presentation_type": item.presentation_type,
        "dose_value": format_decimal(item.dose_value),
        "dose_unit": item.dose_unit,
        "boxes": item.boxes,
        "status": item.status,
        "status_label": status_label(item.status),
    }


def request_detail_payload(medication_request):
    return {
        **request_summary(medication_request),
        "items_payload": [item_to_dict(item) for item in medication_request.items],
        "outbox_messages": medication_request.outbox_messages,
    }


def filtered_requests(filters=None, page=1, per_page=10):
    filters = filters or {}
    query = MedicationRequest.query.options(
        selectinload(MedicationRequest.items),
        selectinload(MedicationRequest.outbox_messages),
    ).join(Doctor)

    search = (filters.get("q") or "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.join(MedicationRequestItem).filter(
            or_(
                MedicationRequestItem.medication_name.ilike(pattern),
                MedicationRequest.public_code.ilike(pattern),
            )
        )

    doctor_id = filters.get("doctor_id")
    if doctor_id:
        query = query.filter(MedicationRequest.doctor_id == int(doctor_id))

    item_status = filters.get("item_status")
    if item_status:
        if item_status not in ITEM_STATUSES:
            raise HistoryError("Estado de item invalido.")
        if not search:
            query = query.join(MedicationRequestItem)
        query = query.filter(MedicationRequestItem.status == item_status)

    request_status = filters.get("request_status")
    if request_status:
        query = query.filter(MedicationRequest.status == request_status)

    date_from = parse_date(filters.get("date_from"))
    date_to = parse_date(filters.get("date_to"), end_of_day=True)
    if date_from:
        query = query.filter(MedicationRequest.created_at >= date_from)
    if date_to:
        query = query.filter(MedicationRequest.created_at <= date_to)

    page = max(int(page or 1), 1)
    per_page = min(max(int(per_page or 10), 1), 50)
    pagination = query.order_by(MedicationRequest.created_at.desc(), MedicationRequest.id.desc()).distinct().paginate(
        page=page,
        per_page=per_page,
        error_out=False,
    )
    return pagination, [request_summary(item) for item in pagination.items]


def get_request_detail_or_error(request_id):
    medication_request = db.session.get(MedicationRequest, request_id)
    if not medication_request:
        raise HistoryError("Solicitud no encontrada.", 404)
    return request_detail_payload(medication_request)


def get_item_or_error(item_id):
    item = db.session.get(MedicationRequestItem, item_id)
    if not item:
        raise HistoryError("Item de solicitud no encontrado.", 404)
    return item


def update_request_item_status(item_id, status, user="system", ip_address=None):
    status = (status or "").strip().upper()
    if status not in ITEM_STATUSES:
        raise HistoryError("Estado de item invalido.")

    item = get_item_or_error(item_id)
    previous_status = item.status
    if previous_status == status:
        return item, None

    item.status = status
    audit = AuditEvent(
        user=user,
        action="update_item_status",
        entity="MedicationRequestItem",
        entity_id=str(item.id),
        ip_address=ip_address,
        detail={
            "request_id": item.request_id,
            "previous_status": previous_status,
            "new_status": status,
            "medication_name": item.medication_name,
        },
    )
    db.session.add(audit)
    db.session.commit()
    return item, audit
