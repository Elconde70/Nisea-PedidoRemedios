from flask import Blueprint, jsonify, request

from app.services.medication_catalog import (
    CatalogError,
    create_medication,
    create_presentation,
    get_presentations_payload,
    list_medications,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.errorhandler(CatalogError)
def handle_catalog_error(error):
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
