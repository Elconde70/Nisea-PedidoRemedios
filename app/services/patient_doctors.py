import re

from app.extensions import db
from app.models import Doctor, Patient
from app.models.normalization import collapse_spaces, normalize_email


class DirectoryError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


VALID_TITLES = {"Dr.", "Dra."}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ADMIN_FIELDS = {
    "dni": "DNI",
    "beneficio": "Beneficio",
    "pami_card": "PAMI tarjeta",
    "pami_affiliate": "Afiliado PAMI",
}


def validate_title(value):
    title = collapse_spaces(value)
    if title not in VALID_TITLES:
        raise DirectoryError("Selecciona un titulo valido.")
    return title


def validate_email(value):
    email = normalize_email(value)
    if not EMAIL_PATTERN.match(email):
        raise DirectoryError("Ingresa un email valido.")
    return email


def patient_to_dict(patient, include_sensitive=False):
    payload = {
        "id": patient.id,
        "full_name": patient.full_name,
        "active": patient.active,
        "administrative_fields": sorted((patient.administrative_data or {}).keys()),
    }
    if include_sensitive:
        payload["administrative_data"] = patient.administrative_data or {}
    return payload


def doctor_to_dict(doctor):
    return {
        "id": doctor.id,
        "title": doctor.title,
        "full_name": doctor.full_name,
        "email": doctor.email,
        "active": doctor.active,
        "label": f"{doctor.title} {doctor.full_name}".strip(),
    }


def get_active_patient(create=True):
    patient = Patient.query.filter_by(active=True).order_by(Patient.id.asc()).first()
    if patient or not create:
        return patient

    patient = Patient(full_name="Paciente sin configurar", administrative_data={})
    db.session.add(patient)
    db.session.commit()
    return patient


def update_active_patient(payload):
    payload = payload or {}
    full_name = collapse_spaces(payload.get("full_name"))
    if not full_name:
        raise DirectoryError("El nombre del paciente es obligatorio.")

    patient = get_active_patient(create=True)
    administrative_data = {}
    for key in ADMIN_FIELDS:
        value = collapse_spaces(payload.get(key))
        if value:
            administrative_data[key] = value

    patient.full_name = full_name
    patient.administrative_data = administrative_data
    db.session.commit()
    return patient


def list_doctors(include_inactive=False):
    query = Doctor.query
    if not include_inactive:
        query = query.filter_by(active=True)
    return query.order_by(Doctor.full_name.asc(), Doctor.email.asc()).all()


def get_doctor_or_404(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        raise DirectoryError("Medico no encontrado.", 404)
    return doctor


def ensure_unique_email(email, doctor_id=None):
    existing = Doctor.query.filter_by(email=email).first()
    if existing and existing.id != doctor_id:
        raise DirectoryError("Ya existe un medico con ese email.", 409)


def create_doctor(payload):
    payload = payload or {}
    title = validate_title(payload.get("title"))
    full_name = collapse_spaces(payload.get("full_name"))
    email = validate_email(payload.get("email"))
    if not full_name:
        raise DirectoryError("El nombre del medico es obligatorio.")
    ensure_unique_email(email)

    doctor = Doctor(title=title, full_name=full_name, email=email)
    db.session.add(doctor)
    db.session.commit()
    return doctor


def update_doctor(doctor_id, payload):
    doctor = get_doctor_or_404(doctor_id)
    payload = payload or {}
    title = validate_title(payload.get("title"))
    full_name = collapse_spaces(payload.get("full_name"))
    email = validate_email(payload.get("email"))
    if not full_name:
        raise DirectoryError("El nombre del medico es obligatorio.")
    ensure_unique_email(email, doctor_id=doctor.id)

    doctor.title = title
    doctor.full_name = full_name
    doctor.email = email
    db.session.commit()
    return doctor


def set_doctor_active(doctor_id, active):
    doctor = get_doctor_or_404(doctor_id)
    doctor.active = bool(active)
    db.session.commit()
    return doctor
