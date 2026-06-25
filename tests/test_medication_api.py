from decimal import Decimal

from app.extensions import db as database
from app.models import Medication, MedicationPresentation


def create_medication_with_presentations(name, presentations):
    medication = Medication(display_name=name)
    database.session.add(medication)
    database.session.flush()
    for item in presentations:
        database.session.add(MedicationPresentation(medication=medication, **item))
    database.session.commit()
    return medication


def test_catalog_returns_ids_and_normalized_search(client, db):
    medication = create_medication_with_presentations(
        "Losartan",
        [{"type": "Comprimidos", "dose_value": Decimal("50"), "dose_unit": "mg", "default_boxes": 2}],
    )

    response = client.get("/api/medications/catalog?q=  LOSARTAN ")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["medications"] == [
        {
            "id": medication.id,
            "display_name": "Losartan",
            "normalized_name": "losartan",
            "presentations_count": 1,
        }
    ]


def test_create_medication_reuses_normalized_name(client, db):
    first = client.post("/api/medications", json={"display_name": " Losartán  "})
    second = client.post("/api/medications", json={"display_name": "LOSARTAN"})

    assert first.status_code == 201
    assert second.status_code == 200
    assert first.get_json()["medication"]["id"] == second.get_json()["medication"]["id"]
    assert second.get_json()["created"] is False


def test_one_presentation_is_auto_selected(client, db):
    medication = create_medication_with_presentations(
        "Atenolol",
        [{"type": "Comprimidos", "dose_value": Decimal("25"), "dose_unit": "miligramos", "default_boxes": 1}],
    )

    response = client.get(f"/api/medications/{medication.id}/presentations")

    payload = response.get_json()
    assert payload["mode"] == "single"
    assert payload["auto_selected_reason"] == "single"
    assert payload["auto_selected_presentation_id"] == payload["presentations"][0]["id"]
    assert payload["presentations"][0]["label"] == "Comprimidos, 25 mg, 1 caja"


def test_multiple_presentations_without_default_require_selection(client, db):
    medication = create_medication_with_presentations(
        "Losartan",
        [
            {"type": "Comprimidos", "dose_value": Decimal("50"), "dose_unit": "mg", "default_boxes": 2},
            {"type": "Comprimidos", "dose_value": Decimal("100"), "dose_unit": "mg", "default_boxes": 1},
        ],
    )

    response = client.get(f"/api/medications/{medication.id}/presentations")

    payload = response.get_json()
    assert payload["mode"] == "multiple"
    assert payload["auto_selected_presentation_id"] is None
    assert [item["dose_value"] for item in payload["presentations"]] == ["50", "100"]
    assert [item["default_boxes"] for item in payload["presentations"]] == [2, 1]


def test_multiple_presentations_with_default_reports_default_selection(client, db):
    medication = create_medication_with_presentations(
        "Losartan",
        [
            {"type": "Comprimidos", "dose_value": Decimal("50"), "dose_unit": "mg", "default_boxes": 2},
            {
                "type": "Comprimidos",
                "dose_value": Decimal("100"),
                "dose_unit": "mg",
                "default_boxes": 1,
                "is_default": True,
            },
        ],
    )

    response = client.get(f"/api/medications/{medication.id}/presentations")

    payload = response.get_json()
    selected = next(item for item in payload["presentations"] if item["id"] == payload["auto_selected_presentation_id"])
    assert payload["auto_selected_reason"] == "default"
    assert selected["dose_value"] == "100"
    assert selected["default_boxes"] == 1


def test_medication_without_presentations_enables_manual_mode(client, db):
    medication = Medication(display_name="Nuevo medicamento")
    database.session.add(medication)
    database.session.commit()

    response = client.get(f"/api/medications/{medication.id}/presentations")

    payload = response.get_json()
    assert payload["mode"] == "manual"
    assert payload["presentations"] == []
    assert payload["auto_selected_presentation_id"] is None


def test_create_presentation_normalizes_units_and_rejects_duplicates(client, db):
    medication = Medication(display_name="Metformina")
    database.session.add(medication)
    database.session.commit()

    response = client.post(
        f"/api/medications/{medication.id}/presentations",
        json={"type": " Comprimidos ", "dose_value": "850", "dose_unit": "Miligramos", "default_boxes": "2"},
    )
    duplicate = client.post(
        f"/api/medications/{medication.id}/presentations",
        json={"type": "Comprimidos", "dose_value": "850", "dose_unit": "mg", "default_boxes": 2},
    )

    assert response.status_code == 201
    assert response.get_json()["presentation"]["label"] == "Comprimidos, 850 mg, 2 cajas"
    assert duplicate.status_code == 409


def test_invalid_presentation_returns_validation_error(client, db):
    medication = Medication(display_name="Metformina")
    database.session.add(medication)
    database.session.commit()

    response = client.post(
        f"/api/medications/{medication.id}/presentations",
        json={"type": "", "dose_value": "abc", "dose_unit": "mg", "default_boxes": 0},
    )

    assert response.status_code == 400
    assert response.get_json()["ok"] is False
