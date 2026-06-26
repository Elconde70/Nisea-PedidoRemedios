# Estado del proyecto

## Resumen

Proyecto: aplicacion web de solicitud y seguimiento de medicamentos.

Archivo rector: `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`.

Estado actual: Fase 7 completada. Existe una base Flask responsive con modelo normalizado, catalogo inteligente, paciente activo, CRUD de medicos, guardado de solicitudes, vista previa y envio de correo, bandeja de salida con reintentos, historial de solicitudes, detalle y estados individuales por medicamento.

## Fase actual

### Fase 7. Historial, detalle y estados individuales

Resultado: completada.

Se implemento el historial consultable de solicitudes, con busqueda por medicamento o codigo, filtros por medico, estado de item y fecha, detalle de solicitud y cambio de estado por item. El estado general de items se calcula desde los estados individuales y no reemplaza el estado real de cada medicamento.

## Funciones implementadas

- Pagina `GET /historial` con listado, filtros y paginacion.
- Vista movil por tarjetas y vista de escritorio por tabla resumida.
- Pagina `GET /solicitudes/<id>` con detalle de paciente, medico, items y bandeja asociada.
- API `PUT /api/request-items/<id>/status` para cambiar el estado de un solo medicamento.
- Servicio `app/services/request_history.py`.
- Estados de item `REQUESTED`, `SENT_TO_DOCTOR`, `PRESCRIBED`, `RECEIVED` y `CANCELLED`.
- Estado general derivado: un estado unico cuando todos los items coinciden, o `MIXED` cuando hay estados diferentes.
- Auditoria `AuditEvent` al cambiar el estado de un item.
- Reintento de correo fallido disponible desde el detalle cuando existe mensaje de bandeja.
- Navegacion principal actualizada con acceso a Historial.

## Pruebas y verificaciones ejecutadas

- `npm run build`: correcto.
- `python -m py_compile app/services/request_history.py app/routes/api.py app/routes/main.py tests/test_request_history.py`: correcto.
- `python -m pytest`: 62 tests pasaron.
- Prueba HTTP local en `http://127.0.0.1:5501/historial`: HTTP 200.
- Prueba HTTP local en `http://127.0.0.1:5501/solicitudes/nueva`: HTTP 200.

## Resultado

Historial, detalle y cambios de estado individuales quedaron implementados y verificados. Cambiar un medicamento no modifica los demas y queda registrado en auditoria.

## Limitaciones conocidas

- Las rutas aun son publicas; la proteccion por login y CSRF corresponde a la Fase 11.
- La base local generada por `db upgrade` queda bajo `instance/` y no se versiona.
- No hay calendario ni estimaciones de proximas solicitudes; eso corresponde a la Fase 8.
- No hay dashboard ni reportes; eso corresponde a la Fase 9.

## Proxima fase

Fase 8. Calendario y calculo de proximas solicitudes.
