from flask import Blueprint, current_app, jsonify, render_template

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    sections = [
        {
            "title": "Nueva solicitud",
            "description": "Crear un pedido de medicamentos cuando el flujo este disponible.",
            "label": "Proximamente",
        },
        {
            "title": "Historial",
            "description": "Consultar solicitudes anteriores y su estado.",
            "label": "Proximamente",
        },
        {
            "title": "Calendario",
            "description": "Ver fechas y futuras estimaciones cuando haya datos.",
            "label": "Proximamente",
        },
        {
            "title": "Medicos",
            "description": "Administrar profesionales de cabecera.",
            "label": "Proximamente",
        },
    ]
    return render_template("index.html", sections=sections, title=current_app.config["APP_NAME"])


@main_bp.get("/health")
def health():
    return jsonify({"ok": True, "service": current_app.config["APP_NAME"]})
