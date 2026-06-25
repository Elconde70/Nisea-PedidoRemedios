# Sistema actual

## Estado

No hay sistema legacy vigente dentro de esta carpeta.

Durante el inicio de la Fase 0 se constato que los archivos `Codigo.gs` e `Index.html` no estan presentes. El usuario confirmo que ambos fueron eliminados porque ya no sirven y pidio trabajar solamente desde `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`.

## Consecuencia para la linea base

La nueva aplicacion no debe depender de codigo Google Apps Script existente. La referencia funcional queda definida por el plan rector y por esta documentacion inicial.

## Alcance funcional esperado

La aplicacion reemplazara un flujo personal de pedido y seguimiento de medicamentos con estas areas:

- Gestion del paciente activo.
- Gestion de medicos.
- Catalogo de medicamentos.
- Presentaciones de medicamentos separadas del nombre.
- Solicitudes con uno o mas medicamentos.
- Vista previa y envio de correo.
- Bandeja de salida con reintentos.
- Historial.
- Estados por item de medicamento.
- Calendario.
- Dashboard.
- Importacion historica desde CSV o Google Sheets exportado.
- Seguridad, auditoria y backups.

## Dependencias legacy

No se conservan dependencias legacy en el repositorio.

Riesgo documentado: si mas adelante se necesitan datos historicos, deberan provenir de exportaciones CSV o Google Sheets y no de una lectura directa del codigo anterior.

## Datos codificados

No hay datos codificados en codigo vigente dentro de la carpeta. La nueva aplicacion debera evitar secretos, datos personales reales y credenciales en el repositorio.

## Falla central a corregir

El plan rector identifica como problema principal que el sistema anterior no recuperaba de forma confiable las presentaciones de medicamentos. La nueva aplicacion debe modelar medicamento y presentacion como entidades separadas para que tipo, dosis, unidad y cantidad de cajas viajen siempre juntos como una unidad indivisible.

## Criterio de preservacion

No se modifica ni restaura codigo Google Apps Script. La preservacion aplicable en este estado consiste en documentar que el legado fue descartado y mantener el plan rector como fuente de verdad.
