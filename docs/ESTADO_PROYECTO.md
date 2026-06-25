# Estado del proyecto

## Resumen

Proyecto: aplicacion web de solicitud y seguimiento de medicamentos.

Archivo rector: `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`.

Estado actual: Fase 5 completada. Existe una base Flask responsive con modelo normalizado, catalogo inteligente, paciente activo, CRUD de medicos y guardado de solicitudes pendientes, sin envio de correo.

## Fase actual

### Fase 5. Formulario completo de solicitud

Resultado: completada.

Se implemento el flujo para crear una solicitud pendiente usando paciente activo, medico, medicamentos y presentaciones. El flujo permite agregar y quitar items, revisar resumen, guardar nuevas presentaciones y evitar doble guardado por idempotencia.

## Funciones implementadas

- Pagina `GET /solicitudes/nueva`.
- API `POST /api/requests` para guardar solicitudes `PENDING`.
- Servicio `app/services/medication_requests.py`.
- Agregar y quitar medicamentos sin limite interno de tres items.
- Validacion de medico activo, medicamento, presentacion, dosis, unidad y cajas.
- Creacion de nueva presentacion cuando no existe historial.
- Deteccion de edicion de presentacion existente y guardado como nueva solo con confirmacion.
- Copia historica exacta de medicamento, tipo, dosis, unidad y cajas en cada item.
- Resumen en pantalla antes de guardar.
- Bloqueo de doble envio en UI e idempotencia por hash en backend.
- Rechazo de duplicados dentro de la misma solicitud salvo confirmacion explicita.

## Pruebas y verificaciones ejecutadas

- `npm run build`: correcto.
- `python -m py_compile app/services/medication_requests.py app/routes/api.py app/routes/main.py tests/test_requests.py`: correcto.
- `python -m pytest`: 42 tests pasaron.
- Prueba HTTP local en `http://127.0.0.1:5500/solicitudes/nueva`: HTTP 200.
- Prueba HTTP local en `http://127.0.0.1:5500/api/requests`: cubierta por tests de integracion con `test_client`.

## Resultado

Solicitud pendiente creada y verificada. No se implemento vista previa, bandeja ni envio de correo.

## Limitaciones conocidas

- Las rutas aun son publicas; la proteccion por login y CSRF corresponde a la Fase 11.
- La base local generada por `db upgrade` queda bajo `instance/` y no se versiona.
- No hay envio real de correo ni bandeja operativa; eso corresponde a fases posteriores.
- La solicitud se guarda como `PENDING`; vista previa y envio corresponden a Fase 6.

## Proxima fase

Fase 6. Vista previa, bandeja de salida y correo.
