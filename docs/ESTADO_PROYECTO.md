# Estado del proyecto

## Resumen

Proyecto: aplicacion web de solicitud y seguimiento de medicamentos.

Archivo rector: `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`.

Estado actual: Fase 4 completada. Existe una base Flask responsive con modelo normalizado, catalogo inteligente, paciente activo editable y CRUD de medicos, sin guardado de solicitudes ni envio de correo.

## Fase actual

### Fase 4. Gestion del paciente y medicos

Resultado: completada.

Se implemento una configuracion simple del paciente activo y una gestion completa de medicos con crear, editar, desactivar y reactivar. La interfaz es server-rendered, mobile first y no incorpora autenticacion todavia porque corresponde a la Fase 11.

## Funciones implementadas

- Pagina `GET/POST /paciente` para cargar y editar el paciente activo.
- Paciente activo por defecto sin datos personales reales.
- Datos administrativos ocultos visualmente en el formulario.
- API `GET /api/patient/active` y `PUT /api/patient/active`.
- API `GET /api/doctors`, `POST /api/doctors`, `PUT /api/doctors/<id>`.
- API para desactivar y reactivar medicos.
- Pagina `GET/POST /medicos` con lista de tarjetas.
- Pagina `GET/POST /medicos/<id>/editar`.
- Acciones HTML para desactivar y reactivar.
- Validacion de titulo, nombre y email.
- Prevencion de emails duplicados.
- Respuestas de paciente sin datos sensibles salvo pedido explicito con `include_sensitive=1`.

## Pruebas y verificaciones ejecutadas

- `npm run build`: correcto.
- `python -m py_compile wsgi.py app/routes/main.py app/routes/api.py app/services/patient_doctors.py tests/test_patient_doctors.py`: correcto.
- `python -m pytest`: 32 tests pasaron.
- Prueba HTTP local en `http://127.0.0.1:5500/paciente`: HTTP 200.
- Prueba HTTP local en `http://127.0.0.1:5500/medicos`: HTTP 200.
- Prueba HTTP local en `http://127.0.0.1:5500/api/doctors`: HTTP 200.

## Resultado

Paciente y medicos creados y verificados. No se implemento guardado de solicitudes ni envio de correo.

## Limitaciones conocidas

- Las rutas aun son publicas; la proteccion por login y CSRF corresponde a la Fase 11.
- La pantalla permite probar catalogo, paciente y medicos, pero no crea solicitudes.
- La base local generada por `db upgrade` queda bajo `instance/` y no se versiona.
- No hay envio real de correo ni bandeja operativa; eso corresponde a fases posteriores.

## Proxima fase

Fase 5. Formulario completo de solicitud.
