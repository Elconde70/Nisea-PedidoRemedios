# Estado del proyecto

## Resumen

Proyecto: aplicacion web de solicitud y seguimiento de medicamentos.

Archivo rector: `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`.

Estado actual: Fase 2 completada. Existe una base Flask responsive con SQLAlchemy, migracion inicial y modelo de datos normalizado, sin formularios de negocio ni envio de correo.

## Fase actual

### Fase 2. Modelo de datos, migraciones y repositorios

Resultado: completada.

Se incorporo SQLAlchemy, Flask-Migrate/Alembic y una migracion inicial reproducible para SQLite. El esquema reemplaza la estructura rigida de tres medicamentos por fila con entidades normalizadas y relaciones explicitas.

## Funciones implementadas

- Extension `db` con Flask-SQLAlchemy y `migrate` con Flask-Migrate.
- Configuracion `DATABASE_URL` y SQLite por defecto.
- Modelos `Patient`, `Doctor`, `Medication`, `MedicationPresentation`, `MedicationRequest`, `MedicationRequestItem`, `OutboxMessage` y `AuditEvent`.
- Restricciones unicas para email de medico, nombre normalizado de medicamento, presentacion exacta, codigo publico e hash de idempotencia.
- Validaciones de integridad para cajas, intentos y solicitud con al menos un item.
- Normalizacion de nombres, emails y unidades controladas.
- Copia historica de nombre, tipo, dosis, unidad y cajas en items de solicitud.
- Migracion Alembic inicial en `migrations/versions/262e6a32f56c_crear_modelo_inicial.py`.
- Pruebas de entidades, relaciones, restricciones, copia historica, hash, codigo publico y migracion desde base vacia.

## Pruebas y verificaciones ejecutadas

- `pip install -r requirements.txt`: correcto.
- `npm run build`: correcto.
- `python -m py_compile wsgi.py app/__init__.py app/config.py app/extensions.py app/models/*.py app/routes/main.py`: correcto.
- `python -m pytest`: 14 tests pasaron.
- `python -m flask --app wsgi:app db upgrade`: correcto sobre SQLite local.
- Migracion desde SQLite vacio validada en base temporal por test automatizado.

## Resultado

Modelo de datos creado y verificado. No se implementaron formularios completos, catalogo inteligente ni envio de correo.

## Limitaciones conocidas

- La base local generada por `db upgrade` queda bajo `instance/` y no se versiona.
- No hay interfaz para cargar datos; eso corresponde a fases posteriores.
- No hay envio real de correo ni bandeja operativa; en esta fase solo existe el modelo `OutboxMessage`.

## Proxima fase

Fase 3. Catalogo inteligente de medicamentos y presentaciones.
