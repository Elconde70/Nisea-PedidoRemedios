# Matriz funcional

| Area | Estado inicial | Fase objetivo | Criterio principal |
|---|---:|---:|---|
| Linea base documental | Completo | 0 | Plan, estado, arquitectura y matriz creados |
| Base Flask | Pendiente | 1 | App factory, rutas base y UI mobile first |
| Modelo de datos | Pendiente | 2 | Medicamentos y presentaciones normalizados |
| Catalogo inteligente | Pendiente | 3 | Tipo, dosis, unidad y cajas viajan juntos |
| Paciente | Pendiente | 4 | Paciente activo editable |
| Medicos | Pendiente | 4 | CRUD con validacion de email y duplicados |
| Solicitudes | Pendiente | 5 | Guardar una solicitud con uno o mas items |
| Vista previa de correo | Pendiente | 6 | Revision segura antes de enviar |
| Bandeja de salida | Pendiente | 6 | Envio recuperable sin duplicados |
| Historial | Pendiente | 7 | Busqueda y detalle de solicitudes |
| Estados individuales | Pendiente | 7 | Cambiar un item sin afectar otros |
| Calendario | Pendiente | 8 | Eventos por identificador de base |
| Estimaciones | Pendiente | 8 | Calculo explicable por presentacion |
| Dashboard | Pendiente | 9 | Metricas utiles y graficos responsivos |
| Importador historico | Pendiente | 10 | CSV idempotente con modo simulacion |
| Seguridad | Pendiente | 11 | Login, CSRF, sesiones y cabeceras |
| Auditoria | Pendiente | 11 | Registro de acciones relevantes |
| Backups | Pendiente | 11 | Backup y restauracion probados |
| Pruebas integrales | Pendiente | 12 | Flujo completo y responsive validado |
| Despliegue VM | Pendiente | 13 | Gunicorn, Nginx, systemd y operacion documentada |

## Riesgos principales

| Riesgo | Mitigacion prevista |
|---|---|
| Mezclar dosis o unidades de distintas presentaciones | Modelo normalizado y seleccion atomica de presentacion |
| Duplicar solicitudes por doble clic o reintento | Hash de idempotencia y bloqueo de boton |
| Perder solicitud por error de correo | Guardar primero, encolar despues, enviar al final |
| Exponer datos personales | Autenticacion, secretos por entorno y logs prudentes |
| Importar historial con estructura antigua rigida | Convertir cada bloque Medicamento 1/2/3 en items independientes |
| Calendario ambiguo por fecha y nombre | Usar identificadores de base de datos |

## Definition of done por fase

Cada fase debe terminar con pruebas ejecutadas, documentacion actualizada y commit especifico. No se debe avanzar a la fase siguiente dentro del mismo commit.
