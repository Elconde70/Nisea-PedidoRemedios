from decimal import Decimal, InvalidOperation

from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Medication, MedicationPresentation
from app.models.normalization import collapse_spaces, normalize_name, normalize_unit


class CatalogError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


def format_decimal(value):
    decimal = Decimal(value)
    normalized = decimal.normalize()
    if normalized == normalized.to_integral():
        return str(normalized.quantize(Decimal("1")))
    return format(normalized, "f")


def presentation_to_dict(presentation):
    return {
        "id": presentation.id,
        "type": presentation.type,
        "dose_value": format_decimal(presentation.dose_value),
        "dose_unit": presentation.dose_unit,
        "default_boxes": presentation.default_boxes,
        "is_default": presentation.is_default,
        "use_count": presentation.use_count,
        "last_used_at": presentation.last_used_at.isoformat() if presentation.last_used_at else None,
        "label": (
            f"{presentation.type}, "
            f"{format_decimal(presentation.dose_value)} {presentation.dose_unit}, "
            f"{presentation.default_boxes} caja"
            f"{'' if presentation.default_boxes == 1 else 's'}"
        ),
    }


def medication_to_catalog_dict(medication):
    active_presentations = [item for item in medication.presentations if item.active]
    return {
        "id": medication.id,
        "display_name": medication.display_name,
        "normalized_name": medication.normalized_name,
        "presentations_count": len(active_presentations),
    }


def list_medications(query=None):
    stmt = Medication.query.filter_by(active=True)
    normalized_query = normalize_name(query)
    if normalized_query:
        stmt = stmt.filter(Medication.normalized_name.contains(normalized_query))
    medications = stmt.order_by(Medication.normalized_name.asc()).limit(30).all()
    return [medication_to_catalog_dict(medication) for medication in medications]


def get_medication_or_404(medication_id):
    medication = Medication.query.filter_by(id=medication_id, active=True).first()
    if not medication:
        raise CatalogError("Medicamento no encontrado.", 404)
    return medication


def get_presentations_payload(medication_id):
    medication = get_medication_or_404(medication_id)
    presentations = (
        MedicationPresentation.query.filter_by(medication_id=medication.id, active=True)
        .order_by(
            MedicationPresentation.is_default.desc(),
            MedicationPresentation.last_used_at.desc().nullslast(),
            MedicationPresentation.type.asc(),
            MedicationPresentation.dose_value.asc(),
        )
        .all()
    )

    auto_selected_id = None
    auto_selected_reason = None
    mode = "manual"
    if len(presentations) == 1:
        auto_selected_id = presentations[0].id
        auto_selected_reason = "single"
        mode = "single"
    elif presentations:
        mode = "multiple"
        defaults = [item for item in presentations if item.is_default]
        if len(defaults) == 1:
            auto_selected_id = defaults[0].id
            auto_selected_reason = "default"

    return {
        "medication": medication_to_catalog_dict(medication),
        "presentations": [presentation_to_dict(item) for item in presentations],
        "mode": mode,
        "auto_selected_presentation_id": auto_selected_id,
        "auto_selected_reason": auto_selected_reason,
    }


def create_medication(payload):
    display_name = collapse_spaces((payload or {}).get("display_name"))
    if not display_name:
        raise CatalogError("El nombre del medicamento es obligatorio.")

    normalized = normalize_name(display_name)
    existing = Medication.query.filter_by(normalized_name=normalized).first()
    if existing:
        return medication_to_catalog_dict(existing), False

    medication = Medication(display_name=display_name, normalized_name=normalized)
    db.session.add(medication)
    db.session.commit()
    return medication_to_catalog_dict(medication), True


def parse_dose(value):
    try:
        dose = Decimal(str(value).replace(",", "."))
    except (InvalidOperation, AttributeError):
        raise CatalogError("La dosis debe ser numerica.")
    if dose <= 0:
        raise CatalogError("La dosis debe ser mayor a cero.")
    return dose


def parse_boxes(value):
    try:
        boxes = int(value)
    except (TypeError, ValueError):
        raise CatalogError("La cantidad de cajas debe ser un numero entero.")
    if boxes <= 0:
        raise CatalogError("La cantidad de cajas debe ser mayor a cero.")
    return boxes


def create_presentation(medication_id, payload):
    medication = get_medication_or_404(medication_id)
    payload = payload or {}
    presentation_type = collapse_spaces(payload.get("type"))
    dose_unit = normalize_unit(payload.get("dose_unit"))
    if not presentation_type:
        raise CatalogError("El tipo de presentacion es obligatorio.")
    if not dose_unit:
        raise CatalogError("La unidad es obligatoria.")

    presentation = MedicationPresentation(
        medication=medication,
        type=presentation_type,
        dose_value=parse_dose(payload.get("dose_value")),
        dose_unit=dose_unit,
        default_boxes=parse_boxes(payload.get("default_boxes")),
        is_default=bool(payload.get("is_default")),
    )

    if presentation.is_default:
        MedicationPresentation.query.filter_by(medication_id=medication.id).update({"is_default": False})

    db.session.add(presentation)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        raise CatalogError("Esa presentacion ya existe para el medicamento.", 409) from error

    return presentation_to_dict(presentation)
