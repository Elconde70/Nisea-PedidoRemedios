# Pedido de Medicamentos

Aplicacion web Flask para solicitud y seguimiento de medicamentos.

## Estado

Fase 2: base Flask responsive con modelo de datos normalizado y migracion inicial, sin formularios de negocio ni envio de correo.

## Requisitos

- Python 3.9 o superior.
- Node.js solo para compilar Tailwind CSS 4 y Flowbite.

## Instalacion local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm install
npm run build
python -m flask --app wsgi:app db upgrade
python -m flask --app wsgi:app run --port 5500
```

La aplicacion queda disponible en `http://127.0.0.1:5500/`.

## Pruebas

```powershell
python -m pytest
npm run build
```

## Comandos utiles

- `npm run build`: compila CSS local y copia JavaScript final.
- `python -m flask --app wsgi:app db upgrade`: aplica migraciones sobre SQLite.
- `python -m flask --app wsgi:app run --port 5500`: inicia Flask en desarrollo.
- `python -m pytest`: ejecuta pruebas.

## Variables de entorno

Copiar `.env.example` a `.env` para configuracion local. No guardar secretos reales en Git.
