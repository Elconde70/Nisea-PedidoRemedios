from flask import Blueprint, jsonify, request

from app.services.medication_catalog import (
    CatalogError,
    create_medication,
    create_presentation,
    get_presentations_payload,
    list_medications,
)
from app.services.patient_doctors import (
    DirectoryError,
    create_doctor,
    doctor_to_dict,
    get_active_patient,
    list_doctors,
    patient_to_dict,
    set_doctor_active,
    update_active_patient,
    update_doctor,
)
from app.services.medication_requests import RequestError, create_pending_request, request_to_dict
from app.services.email_outbox import (
    EmailOutboxError,
    confirm_and_send_request_email,
    outbox_to_dict,
    retry_outbox_message,
)
from app.services.request_history import HistoryError, item_to_dict, update_request_item_status

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.errorhandler(CatalogError)
def handle_catalog_error(error):
    return jsonify({"ok": False, "error": str(error)}), error.status_code


@api_bp.errorhandler(DirectoryError)
def handle_directory_error(error):
    return jsonify({"ok": False, "error": str(error)}), error.status_code


@api_bp.errorhandler(RequestError)
def handle_request_error(error):
    return jsonify({"ok": False, "error": str(error)}), error.status_code


@api_bp.errorhandler(EmailOutboxError)
def handle_email_outbox_error(error):
    return jsonify({"ok": False, "error": str(error)}), error.status_code


@api_bp.errorhandler(HistoryError)
def handle_history_error(error):
    return jsonify({"ok": False, "error": str(error)}), error.status_code


@api_bp.get("/medications/catalog")
def medications_catalog():
    return jsonify({"ok": True, "medications": list_medications(request.args.get("q"))})


@api_bp.get("/medications/<int:medication_id>/presentations")
def medication_presentations(medication_id):
    return jsonify({"ok": True, **get_presentations_payload(medication_id)})


@api_bp.post("/medications")
def medication_create():
    medication, created = create_medication(request.get_json(silent=True) or {})
    return jsonify({"ok": True, "created": created, "medication": medication}), 201 if created else 200


@api_bp.post("/medications/<int:medication_id>/presentations")
def medication_presentation_create(medication_id):
    presentation = create_presentation(medication_id, request.get_json(silent=True) or {})
    return jsonify({"ok": True, "presentation": presentation}), 201


@api_bp.get("/patient/active")
def patient_active():
    include_sensitive = request.args.get("include_sensitive") == "1"
    patient = get_active_patient(create=True)
    return jsonify({"ok": True, "patient": patient_to_dict(patient, include_sensitive=include_sensitive)})


@api_bp.put("/patient/active")
def patient_update():
    patient = update_active_patient(request.get_json(silent=True) or {})
    return jsonify({"ok": True, "patient": patient_to_dict(patient, include_sensitive=True)})


@api_bp.get("/doctors")
def doctors_list():
    include_inactive = request.args.get("include_inactive") == "1"
    doctors = [doctor_to_dict(doctor) for doctor in list_doctors(include_inactive=include_inactive)]
    return jsonify({"ok": True, "doctors": doctors})


@api_bp.post("/doctors")
def doctors_create():
    doctor = create_doctor(request.get_json(silent=True) or {})
    return jsonify({"ok": True, "doctor": doctor_to_dict(doctor)}), 201


@api_bp.put("/doctors/<int:doctor_id>")
def doctors_update(doctor_id):
    doctor = update_doctor(doctor_id, request.get_json(silent=True) or {})
    return jsonify({"ok": True, "doctor": doctor_to_dict(doctor)})


@api_bp.post("/doctors/<int:doctor_id>/deactivate")
def doctors_deactivate(doctor_id):
    doctor = set_doctor_active(doctor_id, False)
    return jsonify({"ok": True, "doctor": doctor_to_dict(doctor)})


@api_bp.post("/doctors/<int:doctor_id>/reactivate")
def doctors_reactivate(doctor_id):
    doctor = set_doctor_active(doctor_id, True)
    return jsonify({"ok": True, "doctor": doctor_to_dict(doctor)})


@api_bp.post("/requests")
def requests_create():
    medication_request = create_pending_request(request.get_json(silent=True) or {})
    return jsonify({"ok": True, "request": request_to_dict(medication_request)}), 201


@api_bp.post("/requests/<int:request_id>/email/send")
def request_email_send(request_id):
    payload = request.get_json(silent=True) or {}
    outbox_message = confirm_and_send_request_email(
        request_id,
        subject=payload.get("subject"),
        note=payload.get("note"),
    )
    return jsonify({"ok": True, "outbox": outbox_to_dict(outbox_message)})


@api_bp.post("/outbox/<int:outbox_id>/retry")
def outbox_retry(outbox_id):
    outbox_message = retry_outbox_message(outbox_id)
    return jsonify({"ok": True, "outbox": outbox_to_dict(outbox_message)})


@api_bp.put("/request-items/<int:item_id>/status")
def request_item_status_update(item_id):
    payload = request.get_json(silent=True) or {}
    item, audit = update_request_item_status(
        item_id,
        payload.get("status"),
        ip_address=request.remote_addr,
    )
    return jsonify(
        {
            "ok": True,
            "item": item_to_dict(item),
            "audit_created": audit is not None,
        }
    )
