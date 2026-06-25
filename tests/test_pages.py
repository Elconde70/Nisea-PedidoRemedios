from pathlib import Path


def test_index_renders(client):
    response = client.get("/")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Catalogo inteligente de medicamentos" in html
    assert "Medicamento 1" in html
    assert "Medicamento 2" in html
    assert "Presentacion seleccionada o manual" in html
    assert "cdn." not in html.lower()
    assert 'name="viewport"' in html
    assert "bottom-0" in html
    assert "md:hidden" in html


def test_404_renders(client):
    response = client.get("/ruta-inexistente")

    assert response.status_code == 404
    assert "Pagina no encontrada" in response.get_data(as_text=True)


def test_compiled_static_files_exist():
    assert Path("app/static/dist/app.css").exists()
    assert Path("app/static/dist/app.js").exists()
    assert Path("app/static/dist/flowbite.min.js").exists()


def test_responsive_css_contract():
    css = Path("app/static/dist/app.css").read_text(encoding="utf-8")

    assert "overflow-x:hidden" in css
    assert "min-width:320px" in css
    assert "@media" in css
    assert ".sm\\:grid-cols-4" in css
    assert ".md\\:hidden" in css


def test_catalog_javascript_avoids_unsafe_html_and_stale_loads():
    source = Path("app/static/src/app.js").read_text(encoding="utf-8")

    assert "innerHTML" not in source
    assert "textContent" in source
    assert "dataset.loadToken" in source
    assert "dataset.searchToken" in source
    assert "querySelectorAll(\"[data-medication-form]\")" in source
    assert "data-request-form" in source
