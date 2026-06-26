from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for

from app.services.patient_doctors import (
    ADMIN_FIELDS,
    DirectoryError,
    create_doctor,
    get_active_patient,
    get_doctor_or_404,
    list_doctors,
    set_doctor_active,
    update_active_patient,
    update_doctor,
)
from app.models import Medication, OutboxMessage
from app.services.email_outbox import EmailOutboxError, preview_request_email
from app.services.request_history import (
    HistoryError,
    ITEM_STATUSES,
    filtered_requests,
    get_request_detail_or_error,
)

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    sections = [
        {
            "title": "Nueva solicitud",
            "description": "Crear un pedido, revisarlo y enviarlo por correo.",
            "label": "Disponible",
        },
        {
            "title": "Historial",
            "description": "Consultar solicitudes, detalles y estados por medicamento.",
            "label": "Disponible",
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


@main_bp.route("/paciente", methods=["GET", "POST"])
def patient_settings():
    if request.method == "POST":
        try:
            update_active_patient(request.form)
            flash("Paciente actualizado.", "success")
            return redirect(url_for("main.patient_settings"))
        except DirectoryError as error:
            flash(str(error), "error")

    patient = get_active_patient(create=True)
    return render_template(
        "patient_settings.html",
        title="Paciente",
        patient=patient,
        admin_fields=ADMIN_FIELDS,
    )


@main_bp.route("/medicos", methods=["GET", "POST"])
def doctors_page():
    if request.method == "POST":
        try:
            create_doctor(request.form)
            flash("Medico creado.", "success")
            return redirect(url_for("main.doctors_page"))
        except DirectoryError as error:
            flash(str(error), "error")

    return render_template(
        "doctors.html",
        title="Medicos",
        doctors=list_doctors(include_inactive=True),
        editing_doctor=None,
    )


@main_bp.route("/medicos/<int:doctor_id>/editar", methods=["GET", "POST"])
def doctor_edit(doctor_id):
    doctor = get_doctor_or_404(doctor_id)
    if request.method == "POST":
        try:
            update_doctor(doctor_id, request.form)
            flash("Medico actualizado.", "success")
            return redirect(url_for("main.doctors_page"))
        except DirectoryError as error:
            flash(str(error), "error")

    return render_template(
        "doctors.html",
        title="Editar medico",
        doctors=list_doctors(include_inactive=True),
        editing_doctor=doctor,
    )


@main_bp.post("/medicos/<int:doctor_id>/desactivar")
def doctor_deactivate(doctor_id):
    set_doctor_active(doctor_id, False)
    flash("Medico desactivado.", "success")
    return redirect(url_for("main.doctors_page"))


@main_bp.post("/medicos/<int:doctor_id>/reactivar")
def doctor_reactivate(doctor_id):
    set_doctor_active(doctor_id, True)
    flash("Medico reactivado.", "success")
    return redirect(url_for("main.doctors_page"))


@main_bp.get("/solicitudes/nueva")
def request_new():
    patient = get_active_patient(create=True)
    doctors = list_doctors(include_inactive=False)
    medications = Medication.query.filter_by(active=True).order_by(Medication.normalized_name.asc()).all()
    return render_template(
        "request_form.html",
        title="Nueva solicitud",
        patient=patient,
        doctors=doctors,
        medications=medications,
    )


@main_bp.get("/solicitudes/<int:request_id>/correo")
def request_email_preview(request_id):
    try:
        preview = preview_request_email(request_id)
    except EmailOutboxError:
        return render_template("errors/404.html", title="Solicitud no encontrada"), 404

    return render_template(
        "email_preview.html",
        title="Vista previa de correo",
        request=preview["request"],
        recipient=preview["recipient"],
        subject=preview["subject"],
        html_body=preview["html_body"],
    )


@main_bp.get("/bandeja-salida")
def outbox_page():
    messages = OutboxMessage.query.order_by(OutboxMessage.created_at.desc(), OutboxMessage.id.desc()).all()
    return render_template("outbox.html", title="Bandeja de salida", messages=messages)


@main_bp.get("/historial")
def request_history():
    filters = {
        "q": request.args.get("q", "").strip(),
        "doctor_id": request.args.get("doctor_id", "").strip(),
        "item_status": request.args.get("item_status", "").strip(),
        "request_status": request.args.get("request_status", "").strip(),
        "date_from": request.args.get("date_from", "").strip(),
        "date_to": request.args.get("date_to", "").strip(),
    }
    try:
        pagination, requests = filtered_requests(
            filters=filters,
            page=request.args.get("page", 1),
            per_page=10,
        )
    except (HistoryError, ValueError) as error:
        flash(str(error), "error")
        filters = {key: "" for key in filters}
        pagination, requests = filtered_requests(per_page=10)

    return render_template(
        "request_history.html",
        title="Historial",
        requests=requests,
        pagination=pagination,
        filters=filters,
        doctors=list_doctors(include_inactive=True),
        item_statuses=ITEM_STATUSES,
    )


@main_bp.get("/solicitudes/<int:request_id>")
def request_detail(request_id):
    try:
        detail = get_request_detail_or_error(request_id)
    except HistoryError:
        return render_template("errors/404.html", title="Solicitud no encontrada"), 404

    return render_template(
        "request_detail.html",
        title=f"Solicitud {detail['public_code']}",
        detail=detail,
        item_statuses=ITEM_STATUSES,
    )
