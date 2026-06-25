def test_create_app_testing(app):
    assert app.config["TESTING"] is True
    assert app.config["APP_NAME"] == "Pedido de Medicamentos"


def test_health_returns_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"ok": True, "service": "Pedido de Medicamentos"}
