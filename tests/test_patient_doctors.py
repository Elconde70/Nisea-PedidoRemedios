from app.extensions import db as database
from app.models import Doctor, Patient


def test_patient_page_creates_default_patient(client, db):
    response = client.get("/paciente")

    assert response.status_code == 200
    assert "Configuracion del paciente" in response.get_data(as_text=True)
    assert Patient.query.count() == 1
    assert Patient.query.one().full_name == "Paciente sin configurar"


def test_edit_patient_from_page(client, db):
    response = client.post(
        "/paciente",
        data={
            "full_name": "Paciente Ejemplo",
            "dni": "123",
            "beneficio": "456",
            "pami_card": "",
            "pami_affiliate": "789",
        },
        follow_redirects=True,
    )

    patient = Patient.query.one()
    assert response.status_code == 200
    assert "Paciente actualizado." in response.get_data(as_text=True)
    assert patient.full_name == "Paciente Ejemplo"
    assert patient.administrative_data == {"dni": "123", "beneficio": "456", "pami_affiliate": "789"}


def test_patient_api_hides_sensitive_data_by_default(client, db):
    database.session.add(Patient(full_name="Paciente", administrative_data={"dni": "123"}))
    database.session.commit()

    response = client.get("/api/patient/active")
    sensitive = client.get("/api/patient/active?include_sensitive=1")

    payload = response.get_json()["patient"]
    assert "administrative_data" not in payload
    assert payload["administrative_fields"] == ["dni"]
    assert sensitive.get_json()["patient"]["administrative_data"] == {"dni": "123"}


def test_create_valid_doctor(client, db):
    response = client.post(
        "/api/doctors",
        json={"title": "Dra.", "full_name": "Medica Ejemplo", "email": " DOCTORA@example.COM "},
    )

    assert response.status_code == 201
    payload = response.get_json()["doctor"]
    assert payload["email"] == "doctora@example.com"
    assert payload["label"] == "Dra. Medica Ejemplo"
    assert Doctor.query.count() == 1


def test_reject_invalid_email(client, db):
    response = client.post(
        "/api/doctors",
        json={"title": "Dr.", "full_name": "Medico", "email": "correo-invalido"},
    )

    assert response.status_code == 400
    assert "email valido" in response.get_json()["error"]


def test_reject_duplicate_doctor_email(client, db):
    client.post("/api/doctors", json={"title": "Dr.", "full_name": "Uno", "email": "uno@example.com"})
    duplicate = client.post("/api/doctors", json={"title": "Dra.", "full_name": "Dos", "email": " UNO@example.com "})

    assert duplicate.status_code == 409
    assert Doctor.query.count() == 1


def test_edit_deactivate_and_reactivate_doctor(client, db):
    created = client.post("/api/doctors", json={"title": "Dr.", "full_name": "Juan Perez", "email": "juan@example.com"})
    doctor_id = created.get_json()["doctor"]["id"]

    edited = client.put(
        f"/api/doctors/{doctor_id}",
        json={"title": "Dra.", "full_name": "Juana Perez", "email": "juana@example.com"},
    )
    deactivated = client.post(f"/api/doctors/{doctor_id}/deactivate")
    active_list = client.get("/api/doctors")
    all_list = client.get("/api/doctors?include_inactive=1")
    reactivated = client.post(f"/api/doctors/{doctor_id}/reactivate")

    assert edited.get_json()["doctor"]["label"] == "Dra. Juana Perez"
    assert deactivated.get_json()["doctor"]["active"] is False
    assert active_list.get_json()["doctors"] == []
    assert all_list.get_json()["doctors"][0]["active"] is False
    assert reactivated.get_json()["doctor"]["active"] is True


def test_doctors_page_crud_flow(client, db):
    create = client.post(
        "/medicos",
        data={"title": "Dr.", "full_name": "Juan Perez", "email": "juan@example.com"},
        follow_redirects=True,
    )
    doctor = Doctor.query.one()
    edit = client.post(
        f"/medicos/{doctor.id}/editar",
        data={"title": "Dra.", "full_name": "Juana Perez", "email": "juana@example.com"},
        follow_redirects=True,
    )
    deactivate = client.post(f"/medicos/{doctor.id}/desactivar", follow_redirects=True)
    reactivate = client.post(f"/medicos/{doctor.id}/reactivar", follow_redirects=True)

    assert create.status_code == 200
    assert "Medico creado." in create.get_data(as_text=True)
    assert "Medico actualizado." in edit.get_data(as_text=True)
    assert "Medico desactivado." in deactivate.get_data(as_text=True)
    assert "Medico reactivado." in reactivate.get_data(as_text=True)
    assert Doctor.query.one().active is True


def test_doctors_page_is_mobile_card_based(client, db):
    database.session.add(Doctor(title="Dra.", full_name="Medica Ejemplo", email="medica@example.com"))
    database.session.commit()

    response = client.get("/medicos")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "<article" in html
    assert "Desactivar" in html
    assert "confirm('Desactivar este medico?')" in html
    assert "grid gap-6" in html
