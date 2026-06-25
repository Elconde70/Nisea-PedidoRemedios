# Arquitectura objetivo

## Objetivo

Construir una aplicacion web simple, responsiva y alojable en VM para solicitar y seguir medicamentos, reemplazando el flujo anterior de Google Apps Script.

## Stack decidido

| Area | Decision |
|---|---|
| Backend | Python 3.9+ con Flask |
| Patron Flask | App factory |
| Templates | Jinja |
| Interfaz | Tailwind CSS 4, Flowbite y JavaScript nativo |
| Base inicial | SQLite |
| ORM | SQLAlchemy |
| Migraciones | Flask-Migrate / Alembic |
| Calendario | FullCalendar |
| Graficos | Chart.js |
| Correo | Servicio desacoplado, SMTP configurable y proveedor falso para pruebas |
| Linux | Gunicorn detras de Nginx |
| Windows | Waitress detras de Caddy o IIS |
| Configuracion | Variables de entorno y `.env.example` |
| Pruebas | Pytest |

## Puertos

Por compatibilidad con la VM del usuario, no usar el puerto `5000` para esta aplicacion. En desarrollo, pruebas manuales y despliegue interno se debe usar `5500` o superior, salvo que se documente una excepcion puntual.

## Limites iniciales

No incorporar durante las primeras fases:

- React, Vue o Angular.
- Backend Node.
- Microservicios.
- Docker.
- Redis.
- Celery.
- PostgreSQL.

Node queda permitido solo como herramienta de compilacion de Tailwind CSS 4 y Flowbite.

## Modulos previstos

- `app/routes`: rutas HTML y APIs JSON.
- `app/templates`: layout base, pantallas y componentes Jinja.
- `app/static/src`: fuentes CSS y JavaScript.
- `app/static/dist`: assets compilados.
- `app/models`: modelos SQLAlchemy.
- `app/services`: correo, importacion, catalogo, dashboard y backups.
- `app/repositories`: acceso a datos cuando el crecimiento lo justifique.
- `tests`: pruebas unitarias, integracion y rutas.
- `docs`: estado, arquitectura, operacion y despliegue.

## Modelo conceptual

Entidades principales:

- Paciente.
- Medico.
- Medicamento.
- Presentacion de medicamento.
- Solicitud.
- Item de solicitud.
- Mensaje de bandeja de salida.
- Evento de auditoria.

Regla central: una presentacion agrupa tipo, dosis, unidad y cajas. Esos datos no deben mezclarse entre filas ni llamadas separadas.

## Flujo principal esperado

1. Seleccionar medico.
2. Agregar uno o mas medicamentos.
3. Elegir una presentacion previa o cargar una nueva.
4. Guardar solicitud.
5. Revisar correo.
6. Encolar envio.
7. Enviar o registrar error recuperable.
8. Consultar historial, estados, calendario y dashboard.

## Diseño

La interfaz sera mobile first, minimalista e inspirada en UTN:

- Fondo blanco o gris claro.
- Texto negro o gris carbon.
- Rojo sobrio como acento.
- Sombras discretas.
- Componentes Flowbite adaptados a Jinja.
- Sin dependencia obligatoria de CDN en produccion.
- Sin desplazamiento horizontal en 360 px.

## Seguridad y operacion

La aplicacion final debera incluir login, sesiones seguras, CSRF, rate limiting basico, auditoria, backups y restauracion de SQLite antes de exponerse fuera de una red local.
