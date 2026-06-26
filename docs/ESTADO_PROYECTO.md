# Estado del proyecto

## Resumen

Proyecto: aplicacion web de solicitud y seguimiento de medicamentos.

Archivo rector: `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`.

Estado actual: Fase 6 completada. Existe una base Flask responsive con modelo normalizado, catalogo inteligente, paciente activo, CRUD de medicos, guardado de solicitudes pendientes, vista previa segura de correo, envio por proveedor configurable y bandeja de salida con reintentos.

## Fase actual

### Fase 6. Vista previa, bandeja de salida y correo

Resultado: completada.

Se implemento la generacion de correo desde datos estructurados de solicitud, paciente, medico y medicamentos. El flujo guarda primero la solicitud, abre una vista previa, permite ajustar asunto y observacion de texto simple, encola un mensaje de bandeja y realiza el envio con proveedor desacoplado.

## Funciones implementadas

- Pagina `GET /solicitudes/<id>/correo` para revisar el correo antes de enviarlo.
- Pagina `GET /bandeja-salida` para revisar mensajes, estados, intentos y errores.
- API `POST /api/requests/<id>/email/send` para confirmar, encolar y enviar.
- API `POST /api/outbox/<id>/retry` para reintentar mensajes pendientes o con error.
- Servicio `app/services/email_outbox.py`.
- `EmailService` desacoplado con `FakeEmailService` y `SmtpEmailService`.
- Configuracion por entorno para `EMAIL_PROVIDER`, remitente y SMTP.
- Generacion segura de asunto, saludo `Dr.`/`Dra.`, datos de paciente y uno o varios medicamentos.
- Escape de datos de usuario y observaciones; no se acepta HTML arbitrario.
- Estados de solicitud `QUEUED`, `SENT` y `EMAIL_ERROR`.
- Estados de bandeja `PENDING`, `PROCESSING`, `SENT` y `ERROR`.
- Reintentos sobre el mismo mensaje de bandeja, sin duplicar la solicitud ni la bandeja.
- Bloqueo de botones durante envio y reintento.

## Pruebas y verificaciones ejecutadas

- `npm run build`: correcto.
- `python -m py_compile app/services/email_outbox.py app/services/medication_requests.py app/routes/api.py app/routes/main.py tests/test_email_outbox.py tests/test_requests.py`: correcto.
- `python -m pytest`: 53 tests pasaron.
- Prueba HTTP local en `http://127.0.0.1:5500/solicitudes/nueva`: HTTP 200 y boton `Guardar y revisar correo` presente.
- Prueba HTTP local de vista previa y bandeja: cubierta por tests de integracion con `test_client`.

## Resultado

Correo y bandeja quedaron implementados y verificados con proveedor falso y SMTP simulado. Un fallo de correo conserva la solicitud y el mensaje de bandeja para reintentar.

## Limitaciones conocidas

- Las rutas aun son publicas; la proteccion por login y CSRF corresponde a la Fase 11.
- La base local generada por `db upgrade` queda bajo `instance/` y no se versiona.
- `EMAIL_PROVIDER=fake` no envia correos reales; para produccion se debe configurar SMTP.
- No hay historial completo ni cambio de estado individual de items; eso corresponde a la Fase 7.

## Proxima fase

Fase 7. Historial, detalle y estados individuales.
