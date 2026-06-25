# Plan de desarrollo por fases para Codex
## Aplicación web de solicitud y seguimiento de medicamentos

**Archivo rector del proyecto:** `PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md`  
**Objetivo:** reemplazar la aplicación actual de Google Apps Script por una aplicación web simple, intuitiva, responsiva y alojable en una VM, conservando y mejorando sus funciones.

---

# 1. Resultado esperado

La aplicación final deberá permitir:

1. Gestionar el paciente y los médicos.
2. Crear solicitudes de uno o más medicamentos.
3. Recuperar correctamente las presentaciones utilizadas anteriormente.
4. Completar juntos el tipo, la dosis, la unidad y la cantidad de cajas.
5. Mostrar una selección de presentación cuando un medicamento tenga varias.
6. Permitir carga manual cuando no exista historial.
7. Revisar el correo antes de enviarlo.
8. Enviar correos mediante un servicio configurable.
9. Conservar historial, estados, calendario y dashboard.
10. Importar la información existente desde Google Sheets.
11. Ejecutarse en una VM y abrirse desde un navegador.
12. Verse correctamente en teléfonos celulares desde la primera fase.

---

# 2. Decisiones técnicas ya tomadas

Codex no debe rediscutir estas decisiones salvo que exista una incompatibilidad técnica demostrable.

| Área | Decisión |
|---|---|
| Backend | Python 3.9 o superior con Flask |
| Interfaz | Jinja + Tailwind CSS 4 + Flowbite + JavaScript nativo |
| Base de datos inicial | SQLite |
| Acceso a datos | SQLAlchemy |
| Migraciones | Flask-Migrate/Alembic |
| Formularios dinámicos | JavaScript nativo + Flowbite + API JSON |
| Calendario | FullCalendar |
| Gráficos | Chart.js |
| Correo | Servicio desacoplado, inicialmente SMTP configurable |
| Servidor Linux | Gunicorn detrás de Nginx |
| Servidor Windows | Waitress detrás de Caddy o IIS |
| Configuración | Variables de entorno y archivo `.env.example` |
| Pruebas | Pytest |
| Diseño | Tailwind CSS 4 + Flowbite, minimalista e inspirado en colores institucionales UTN |
| Prioridad visual | Mobile first |
| Repositorio | Git con un commit automático por fase terminada |
| Push remoto | No realizar `git push` salvo pedido explícito |

No incorporar React, Vue, Angular, Node como backend, microservicios, Docker, Redis, Celery o PostgreSQL durante las primeras fases. Node podrá utilizarse únicamente como herramienta de compilación de Tailwind CSS 4 y Flowbite durante desarrollo o despliegue; no debe ejecutarse como servicio en producción. Solo se incorporarán si una necesidad real y documentada lo exige.

---

# 3. Principios de interfaz

La aplicación es personal, pero debe poder utilizarla cualquier persona sin capacitación.

## 3.1. Diseño

La interfaz debe construirse con:

- Tailwind CSS 4.
- Flowbite.
- Plantillas Jinja.
- JavaScript nativo.
- Componentes Jinja reutilizables.
- CSS y JavaScript compilados localmente.
- Sin dependencia obligatoria de CDN en producción.
- Sin React, Vue ni frontend separado.

Codex debe reutilizar componentes oficiales de Flowbite antes de diseñar controles desde cero. Los componentes adaptados deben centralizarse en:

```text
app/templates/components/
  button.html
  input.html
  select.html
  combobox.html
  medication_card.html
  presentation_card.html
  modal.html
  alert.html
  badge.html
  empty_state.html
  bottom_navigation.html
```

Usar una estética minimalista inspirada en la identidad visual de UTN:

- Fondo blanco o gris muy claro.
- Texto negro o gris carbón.
- Gris medio para elementos secundarios.
- Un rojo sobrio como color de acento.
- Sombras discretas.
- Bordes y separaciones simples.
- Pocos elementos por pantalla.
- Iconos únicamente cuando ayuden a comprender una acción.
- No saturar con colores médicos verdes ni paneles innecesarios.

Los colores deben definirse con variables CSS para poder cambiarlos desde un solo lugar.

## 3.2. Mobile first

Desde la Fase 1, toda pantalla deberá funcionar correctamente como mínimo en:

- 360 × 640.
- 390 × 844.
- 430 × 932.
- 768 × 1024.
- Escritorio de 1366 × 768 o superior.

Reglas:

- No debe existir desplazamiento horizontal.
- Botones principales de ancho completo en celular.
- Tamaño táctil mínimo aproximado de 44 píxeles.
- Campos con fuente mínima de 16 píxeles.
- Tablas deben convertirse en tarjetas, permitir desplazamiento controlado o reducir columnas.
- Modales deben caber en pantalla.
- Calendario debe tener una vista móvil apropiada.
- Los formularios deben presentar una sola columna en celular.
- La acción principal debe ser evidente.
- Los mensajes de error deben aparecer junto al campo correspondiente.

---

# 4. Protocolo obligatorio para Codex

Estas reglas se aplican a todas las fases.

## 4.1. Antes de trabajar

Codex debe:

1. Leer este archivo.
2. Leer `docs/ESTADO_PROYECTO.md`, si existe.
3. Ejecutar `git status`.
4. Revisar solamente los archivos relevantes para la fase.
5. Confirmar internamente cuál es el alcance exacto.
6. No comenzar tareas pertenecientes a fases posteriores.

## 4.2. Durante la fase

Codex debe:

- Trabajar exclusivamente en la fase solicitada.
- Evitar refactorizaciones ajenas.
- No cambiar nombres o estructuras sin necesidad.
- No eliminar funciones anteriores que todavía no hayan sido reemplazadas.
- Elegir la alternativa más simple cuando falte una decisión menor.
- No pedir autorización para decisiones técnicas pequeñas.
- No solicitar confirmación antes del commit.
- No incluir datos personales reales, contraseñas o secretos en el repositorio.
- Usar datos ficticios únicamente dentro de pruebas automatizadas.
- Mantener compatibilidad con Python 3.9 o superior.
- Si crea PowerShell, debe ser compatible con Windows PowerShell 5.1. Si algo exige PowerShell 7, debe documentar el motivo.

## 4.3. Pruebas

Al finalizar una fase, Codex debe:

1. Ejecutar todas las pruebas existentes.
2. Ejecutar las pruebas nuevas de la fase.
3. Realizar pruebas de integración de las rutas modificadas.
4. Revisar errores de sintaxis.
5. Iniciar la aplicación y comprobar que responde.
6. Verificar que no existan errores visibles en consola.
7. Corregir todo error encontrado.
8. Repetir las pruebas hasta que queden en verde.

No se considera terminada una fase con pruebas fallidas.

Cuando una integración externa requiera credenciales, debe utilizar mocks o un proveedor falso para completar las pruebas sin bloquear el desarrollo.

## 4.4. Cierre y commit automático

Cuando la fase esté completa y sin errores, Codex debe:

1. Actualizar `docs/ESTADO_PROYECTO.md`.
2. Registrar:
   - Fase terminada.
   - Funciones implementadas.
   - Pruebas ejecutadas.
   - Resultado.
   - Limitaciones conocidas.
   - Próxima fase.
3. Ejecutar `git diff`.
4. Verificar que no haya cambios ajenos a la fase.
5. Crear automáticamente el commit indicado.
6. No pedir autorización al usuario.
7. No realizar `git push`.
8. Detenerse después del commit.

## 4.5. Informe final de cada ejecución

La respuesta final de Codex debe ser breve y contener solamente:

- Fase completada.
- Cambios principales.
- Pruebas ejecutadas y resultado.
- Hash y mensaje del commit.
- Próxima fase sugerida.
- Bloqueos reales, únicamente si existen.

---

# 5. Definición general de fase terminada

Una fase se considera terminada solamente cuando:

- Su alcance está completo.
- Las pruebas pasan.
- La aplicación inicia.
- No introduce regresiones conocidas.
- La interfaz modificada funciona en celular.
- La documentación de estado fue actualizada.
- Existe un commit específico de la fase.
- Codex se detuvo sin avanzar a la siguiente fase.

---

# 6. Forma de utilizar este documento

1. Abrir el repositorio en Codex.
2. Copiar únicamente el prompt de la fase siguiente.
3. Esperar que Codex termine, pruebe y haga el commit.
4. Revisar el informe.
5. Copiar el prompt de la fase posterior.

No entregar varias fases juntas en un mismo mensaje. Eso aumenta el consumo de tokens y favorece que Codex mezcle tareas.

---

# Fase 0. Auditoría, preservación del sistema actual y línea base

## Prompt para Codex

```text
Trabajá únicamente en la Fase 0 de PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md.

Auditá el repositorio abierto y preservá sin modificar el sistema actual de Google Apps Script. Documentá funciones, dependencias, archivos, riesgos y comportamiento actual. Creá la estructura documental mínima y un estado inicial del proyecto. No implementes todavía la nueva aplicación.

Ejecutá verificaciones básicas sobre los archivos existentes. Si todo queda correcto, actualizá docs/ESTADO_PROYECTO.md y hacé automáticamente el commit:
fase-00: documentar sistema actual y linea base

No pidas autorización, no hagas push y detenete después del commit.
```

## Objetivo

Comprender el sistema actual antes de reemplazarlo y dejar una referencia verificable.

## Alcance

- Inventariar `Codigo.gs`, `Index.html` y cualquier archivo relacionado.
- Documentar:
  - Formulario de solicitudes.
  - Médicos.
  - Medicamentos.
  - Historial.
  - Calendario.
  - Dashboard.
  - Vista previa del correo.
  - Envío.
  - Control de duplicados.
  - Estados.
- Identificar datos codificados directamente.
- Identificar dependencias CDN.
- Identificar riesgos de seguridad y privacidad.
- Identificar la falla actual del historial de presentaciones.
- No alterar el comportamiento existente.

## Archivos esperados

```text
docs/
  ESTADO_PROYECTO.md
  SISTEMA_ACTUAL.md
  ARQUITECTURA_OBJETIVO.md
  MATRIZ_FUNCIONAL.md
```

## Pruebas y verificaciones

- Validar que los archivos originales continúen intactos.
- Verificar sintaxis básica de HTML y JavaScript cuando sea posible.
- Registrar cualquier error existente como deuda previa.
- Ejecutar `git diff` para comprobar que solo se agregó documentación.

## Criterios de aceptación

- Todas las funciones actuales están inventariadas.
- La falla de medicamentos y presentaciones está documentada.
- La arquitectura objetivo coincide con las decisiones de este plan.
- No se implementó código nuevo.
- Commit automático creado.

---

# Fase 1. Estructura Flask y base visual responsiva

## Prompt para Codex

```text
Trabajá únicamente en la Fase 1 del plan. Leé primero el plan y docs/ESTADO_PROYECTO.md.

Creá la base mínima de la nueva aplicación Flask con app factory, configuración por entorno, ruta de salud, plantilla base y una pantalla inicial con Tailwind CSS 4 y Flowbite, mobile first. Usá diseño minimalista inspirado en UTN, con variables CSS, navegación simple y sin desplazamiento horizontal. No implementes todavía base de datos ni funciones de negocio.

Probá inicio, rutas, plantillas y visualización responsive básica. Corregí todo error. Luego actualizá el estado y hacé automáticamente:
fase-01: crear base Flask responsive

No pidas autorización, no hagas push y no avances a la Fase 2.
```

## Objetivo

Crear una aplicación vacía, estable y visualmente coherente.

## Estructura recomendada

```text
app/
  __init__.py
  config.py
  extensions.py
  routes/
    __init__.py
    main.py
  templates/
    base.html
    index.html
    components/
      button.html
      alert.html
      empty_state.html
      bottom_navigation.html
  static/
    src/
      input.css
      app.js
    dist/
      app.css
      app.js
tests/
  test_health.py
  test_pages.py
package.json
tailwind.config.js
wsgi.py
requirements.txt
.env.example
README.md
```

## Funciones

- `create_app()`.
- Configuración Development, Testing y Production.
- `GET /health`.
- `GET /`.
- Manejo básico de errores 404 y 500.
- Barra de navegación adaptable.
- Contenedor principal.
- Componentes reutilizables de mensajes.
- Variables CSS para la paleta.
- Compilación local de Tailwind CSS 4.
- Integración de Flowbite.
- Scripts documentados para desarrollo y producción.
- Archivos finales generados en `app/static/dist/`.
- Navegación inferior móvil reutilizable.
- Componentes Jinja básicos reutilizables.
- Node utilizado solo para compilar recursos estáticos.

## Diseño móvil

La página inicial debe incluir tarjetas simples para:

- Nueva solicitud.
- Historial.
- Calendario.
- Médicos.

Los enlaces pueden estar inactivos o llevar a páginas provisionales claramente identificadas.

## Pruebas

- La app se crea en modo testing.
- `/health` devuelve HTTP 200.
- `/` devuelve HTTP 200.
- Las plantillas principales renderizan.
- Los archivos estáticos compilados existen.
- Tailwind y Flowbite cargan sin CDN obligatoria.
- El comando de compilación funciona.
- No hay errores de importación.
- Prueba visual de 360, 390, 430 y escritorio.
- No existe scroll horizontal.

## Criterios de aceptación

- La aplicación inicia con un solo comando documentado.
- La interfaz inicial se entiende en menos de unos segundos.
- Tailwind CSS 4 y Flowbite quedan correctamente integrados.
- Funciona en celular.
- No hay funciones de negocio adelantadas.
- Commit automático creado.

---

# Fase 2. Modelo de datos, migraciones y repositorios

## Prompt para Codex

```text
Trabajá únicamente en la Fase 2. Leé el plan, el estado y la arquitectura.

Incorporá SQLAlchemy y migraciones. Implementá el modelo normalizado para paciente, médicos, medicamentos, presentaciones, solicitudes, ítems, bandeja de salida y auditoría. Usá SQLite y restricciones que protejan la integridad. No desarrolles todavía formularios completos ni envío real de correo.

Creá pruebas de modelos, relaciones, restricciones y migraciones. Ejecutá toda la suite hasta que pase. Actualizá el estado y hacé automáticamente:
fase-02: crear modelo de datos y migraciones

No pidas autorización, no hagas push y detenete al terminar.
```

## Objetivo

Eliminar la estructura rígida de tres medicamentos por fila y crear una base escalable.

## Modelos mínimos

### `Patient`

- `id`
- `full_name`
- Datos administrativos configurables.
- `active`
- Fechas de creación y modificación.

### `Doctor`

- `id`
- `title`
- `full_name`
- `email`
- `active`
- Fechas.

### `Medication`

- `id`
- `normalized_name`
- `display_name`
- `active`
- Fechas.

### `MedicationPresentation`

- `id`
- `medication_id`
- `type`
- `dose_value`
- `dose_unit`
- `default_boxes`
- `last_used_at`
- `use_count`
- `is_default`
- `active`

Debe existir una restricción que evite duplicados exactos por:

```text
medication_id + type + dose_value + dose_unit + default_boxes
```

### `MedicationRequest`

- `id`
- Código público legible.
- `patient_id`
- `doctor_id`
- Estado.
- Asunto.
- HTML generado.
- Hash de idempotencia.
- Fechas.

### `MedicationRequestItem`

- `id`
- `request_id`
- `medication_id`
- `presentation_id`, opcional.
- Copia histórica de nombre, tipo, dosis, unidad y cajas.
- Estado individual.
- Fechas.

### `OutboxMessage`

- Solicitud asociada.
- Destinatario.
- Asunto.
- HTML.
- Estado.
- Número de intentos.
- Último error.
- Fecha de envío.

### `AuditEvent`

- Usuario.
- Acción.
- Entidad.
- Identificador.
- IP.
- Detalle.
- Fecha.

## Reglas

- Los ítems históricos no deben cambiar cuando una presentación se edite.
- Una solicitud debe tener al menos un ítem.
- El correo de médico debe normalizarse.
- Los nombres deben normalizarse sin perder el nombre visible.
- Las eliminaciones deben ser lógicas cuando corresponda.

## Pruebas

- Crear y recuperar cada entidad.
- Relaciones.
- Restricciones únicas.
- Cascadas controladas.
- Copia histórica.
- Migración desde base vacía.
- Código público de solicitud.
- Hash único.
- Compatibilidad con SQLite.

## Criterios de aceptación

- Esquema normalizado.
- Migración reproducible.
- Pruebas verdes.
- Sin interfaz adelantada.
- Commit automático creado.

---

# Fase 3. Catálogo inteligente de medicamentos y presentaciones

## Prompt para Codex

```text
Trabajá únicamente en la Fase 3. Esta fase corrige el problema central del sistema actual.

Implementá catálogo y selección inteligente de medicamentos. El nombre y la presentación deben ser entidades separadas. Al elegir un medicamento: si tiene una presentación, completar tipo, dosis, unidad y cajas; si tiene varias, mostrar selector; si no tiene ninguna, habilitar carga manual. La carga debe hacerse en una sola operación coherente y el selector debe permanecer deshabilitado hasta finalizar.

No implementes todavía el envío completo de solicitudes. Agregá pruebas para una, varias y ninguna presentación, nombres normalizados y ausencia de condiciones de carrera. Corregí todo. Actualizá el estado y hacé:
fase-03: implementar catalogo y presentaciones inteligentes

No pidas autorización, no hagas push y no avances.
```

## Objetivo

Resolver correctamente la función que hoy no recupera de manera confiable los miligramos y los demás datos.

## Comportamiento obligatorio

### Caso A. Una presentación

Al elegir el medicamento:

- Completar tipo.
- Completar dosis.
- Completar unidad.
- Completar cajas.
- Mostrar la presentación seleccionada.
- Permitir edición mediante una acción clara.

### Caso B. Varias presentaciones

Mostrar:

```text
Medicamento: Losartán

Presentaciones anteriores:
- Comprimidos, 50 mg, 2 cajas
- Comprimidos, 100 mg, 1 caja
```

No seleccionar silenciosamente una presentación si existen varias, salvo que exista una marcada explícitamente como predeterminada y la pantalla lo indique.

### Caso C. Sin presentaciones

- Mostrar campos vacíos.
- Habilitar carga manual.
- Permitir guardar la combinación como nueva presentación posteriormente.

## API mínima

```text
GET  /api/medications/catalog
GET  /api/medications/<id>/presentations
POST /api/medications
POST /api/medications/<id>/presentations
```

La respuesta del catálogo debe contener identificadores, no depender solo del texto del nombre.

## Reglas de datos

Normalizar para comparar:

- Mayúsculas y minúsculas.
- Espacios al principio y al final.
- Espacios repetidos.
- Tildes para búsqueda, sin modificar el nombre visible.
- Unidades equivalentes definidas por una tabla controlada.

No mezclar:

- Tipo de una fila.
- Dosis de otra.
- Unidad de otra.
- Cajas de otra.

La presentación es una unidad indivisible.

## Interfaz

Usar componentes Flowbite adaptados a Jinja:

- Combobox o buscador con resultados filtrados para medicamentos.
- Tarjetas seleccionables para presentaciones.
- Drawer o modal solo cuando simplifique la experiencia.
- Estados de carga con skeleton o indicador discreto.
- Toasts para confirmaciones breves.
- Mensajes inline para errores de validación.
- Evitar desplegables largos cuando existan muchas opciones.

- Búsqueda simple.
- Selección táctil cómoda.
- Mensaje de carga.
- Mensaje sin resultados.
- Selector deshabilitado durante la carga.
- Indicador claro de presentación anterior.
- Una columna en celular.
- Sin listas gigantes abiertas.

## Pruebas

- Medicamento con una presentación.
- Medicamento con dos presentaciones.
- Medicamento sin historial.
- Nombre con diferentes mayúsculas.
- Nombre con espacios.
- Presentaciones con 50 mg y 100 mg.
- Selección manual.
- Cambio entre medicamentos.
- No conservar valores del medicamento anterior.
- Error de API.
- Carga lenta simulada.
- Dos formularios de medicamento simultáneos.
- No generar HTML inseguro mediante `innerHTML` con datos externos.

## Criterios de aceptación

- Los miligramos aparecen correctamente.
- Todos los campos pertenecen a la misma presentación.
- No existe carrera entre dos llamadas separadas.
- La selección funciona en celular.
- Pruebas verdes.
- Commit automático creado.

---

# Fase 4. Gestión del paciente y médicos

## Prompt para Codex

```text
Trabajá únicamente en la Fase 4.

Implementá una configuración simple del paciente y un CRUD de médicos. La aplicación es personal, por lo que debe existir un paciente activo fácilmente editable. Los médicos deben poder crearse, editarse, desactivarse y seleccionarse por nombre. Validá email y evitá duplicados.

La interfaz debe ser minimalista y mobile first. No implementes todavía envío real de correo. Agregá pruebas de rutas, validaciones, duplicados y permisos provisionales. Luego actualizá estado y commit automático:
fase-04: gestionar paciente y medicos

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Reemplazar los datos personales codificados dentro del programa.

## Paciente

- Una pantalla simple de configuración.
- Nombre.
- Datos administrativos necesarios para el correo.
- Posibilidad de ocultar visualmente datos sensibles.
- Un paciente activo por defecto en esta primera versión.
- No mostrar datos sensibles en logs.

## Médicos

- Listar activos.
- Crear.
- Editar.
- Desactivar.
- Reactivar.
- Validar título, nombre y email.
- Evitar emails duplicados.
- Ordenar por nombre.
- Selección clara dentro de la solicitud.

## Interfaz

En celular:

- Lista de médicos como tarjetas.
- Botones Editar y Desactivar accesibles.
- Formulario de una columna.
- Confirmación antes de desactivar.
- Mensajes no técnicos.

## Pruebas

- Crear médico válido.
- Rechazar email inválido.
- Rechazar duplicado.
- Editar.
- Desactivar.
- Reactivar.
- Cargar paciente.
- Editar paciente.
- No filtrar datos sensibles en respuestas no necesarias.
- Responsive básico.

## Criterios de aceptación

- No quedan datos sensibles codificados en plantillas o servicios.
- El usuario puede elegir un médico sin escribirlo cada vez.
- CRUD completo y simple.
- Commit automático creado.

---

# Fase 5. Formulario completo de solicitud

## Prompt para Codex

```text
Trabajá únicamente en la Fase 5.

Construí el flujo completo para crear una solicitud usando paciente, médico, medicamentos y presentaciones ya implementados. Debe permitir agregar o quitar medicamentos, validar cada ítem, mostrar resumen y guardar la solicitud como pendiente sin enviar correo todavía.

Priorizá simplicidad, prevención de errores y celular. No agregues dashboard, calendario ni correo real. Probá validaciones, múltiples ítems, presentación existente, nueva presentación, duplicados y navegación. Luego actualizá estado y hacé:
fase-05: crear flujo de solicitudes

No pidas autorización, no hagas push y no avances.
```

## Objetivo

Crear solicitudes confiables sin involucrar aún el proveedor de correo.

## Flujo

1. Seleccionar médico.
2. Agregar medicamento.
3. Seleccionar o cargar presentación.
4. Indicar cajas.
5. Agregar otro medicamento si corresponde.
6. Revisar resumen.
7. Guardar solicitud pendiente.

## Reglas

- Comenzar con un medicamento.
- Permitir agregar y quitar filas.
- No limitar internamente a tres medicamentos.
- En celular, cada medicamento debe mostrarse en una tarjeta.
- No permitir guardar filas incompletas.
- Evitar duplicar el mismo medicamento y presentación dentro de una solicitud, o solicitar confirmación clara.
- Crear hash de idempotencia.
- Evitar doble envío del formulario.
- Conservar los valores ante un error de validación.
- Si se editó una presentación existente, preguntar de forma simple si debe guardarse como nueva presentación.
- Nunca modificar silenciosamente la presentación histórica original.

## Estados iniciales

```text
DRAFT
PENDING
CANCELLED
```

## Pruebas

- Solicitud con un medicamento.
- Solicitud con varios.
- Presentación existente.
- Nueva presentación.
- Campos faltantes.
- Cantidad de cajas inválida.
- Dosis decimal.
- Doble clic.
- Hash duplicado.
- Eliminación de una fila.
- Resumen correcto.
- Persistencia histórica exacta.
- Visualización móvil.

## Criterios de aceptación

- La solicitud se guarda sin correo.
- Todos los ítems permanecen asociados.
- La interfaz evita errores comunes.
- No hay doble registro.
- Commit automático creado.

---

# Fase 6. Vista previa, bandeja de salida y correo

## Prompt para Codex

```text
Trabajá únicamente en la Fase 6.

Implementá generación de correo, vista previa segura y bandeja de salida. Usá un EmailService desacoplado con proveedor falso para pruebas y SMTP configurable para producción. Primero guardar, luego encolar, luego enviar. Un fallo de correo no debe perder ni duplicar la solicitud.

Permití revisar el contenido sin aceptar HTML inseguro. Agregá reintento, estados y mensajes claros. Ejecutá pruebas completas con mocks. Después actualizá estado y commit:
fase-06: implementar correo y bandeja de salida

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Conseguir un envío confiable y recuperable.

## Flujo correcto

```text
Solicitud guardada
→ Vista previa
→ Confirmación
→ Mensaje en bandeja de salida
→ Intento de envío
→ SENT o ERROR
```

## Servicio de correo

Interfaz sugerida:

```python
class EmailService:
    def send(self, recipient, subject, html_body):
        ...
```

Proveedores:

- `FakeEmailService` para desarrollo y pruebas.
- `SmtpEmailService` para producción.

No incorporar Microsoft Graph en esta fase salvo que ya exista una necesidad documentada.

## Seguridad

- Escapar datos de usuario.
- No permitir scripts.
- No aceptar HTML arbitrario sin sanitización.
- Preferir edición de asunto y texto estructurado.
- Si se conserva edición HTML, usar una lista permitida de etiquetas.
- No registrar contenido sensible completo.

## Estados

Solicitud:

```text
PENDING
QUEUED
SENT
EMAIL_ERROR
CANCELLED
```

Bandeja:

```text
PENDING
PROCESSING
SENT
ERROR
```

## Pruebas

- Generación de asunto.
- Saludo Dr. y Dra.
- Una y varias medicaciones.
- Datos de paciente.
- Provider falso.
- SMTP simulado.
- Error de conexión.
- Reintento.
- No duplicar solicitud.
- No duplicar bandeja.
- Contenido escapado.
- Botón bloqueado durante envío.
- Mensaje de éxito y de error.
- Revisión en celular.

## Criterios de aceptación

- Un fallo de correo no pierde información.
- Se puede reintentar.
- El historial registra el resultado.
- No se duplica la solicitud.
- Pruebas verdes.
- Commit automático creado.

---

# Fase 7. Historial, detalle y estados individuales

## Prompt para Codex

```text
Trabajá únicamente en la Fase 7.

Implementá historial de solicitudes, detalle y actualización de estados. Cada medicamento debe tener estado individual; no reutilices el error del sistema anterior de un solo estado por fila. Permití buscar y filtrar sin sobrecargar la pantalla.

La vista móvil debe usar tarjetas y acciones claras. No implementes todavía calendario ni dashboard. Probá filtros, estados, permisos y trazabilidad. Luego actualizá estado y commit:
fase-07: implementar historial y estados

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Consultar qué se pidió, cuándo, a quién y cuál es el estado real de cada medicamento.

## Funciones

- Lista de solicitudes.
- Detalle.
- Búsqueda por medicamento.
- Filtro por médico.
- Filtro por estado.
- Filtro por fecha.
- Estado general calculado.
- Estado por ítem.
- Registro de cambios.
- Reenvío de correo fallido desde el detalle.

## Estados de ítem

```text
REQUESTED
SENT_TO_DOCTOR
PRESCRIBED
RECEIVED
CANCELLED
```

## Interfaz

Escritorio:

- Tabla resumida.
- Botón de detalle.

Celular:

- Tarjetas.
- Fecha.
- Médico.
- Cantidad de ítems.
- Estado.
- Botón de detalle.

No mostrar todas las columnas en 360 píxeles.

## Pruebas

- Listado vacío.
- Listado paginado.
- Filtros.
- Detalle.
- Cambio de estado individual.
- Estado general derivado.
- Auditoría.
- Solicitud con tres estados distintos.
- Datos inexistentes.
- Responsive.

## Criterios de aceptación

- Cambiar un medicamento no cambia los demás.
- Historial claro.
- Búsqueda rápida.
- Auditoría creada.
- Commit automático creado.

---

# Fase 8. Calendario y cálculo de próximas solicitudes

## Prompt para Codex

```text
Trabajá únicamente en la Fase 8.

Implementá el calendario usando FullCalendar y datos de solicitudes reales. Cada evento debe usar identificadores de base de datos, nunca fecha más nombre. Agregá detalle, filtros y una estimación simple y explicable de próxima solicitud basada en historial suficiente.

La vista móvil debe usar una configuración apropiada, preferentemente lista o agenda. Probá zonas horarias, eventos repetidos, identificadores y cálculo. Después actualizá estado y hacé:
fase-08: implementar calendario y estimaciones

No pidas autorización, no hagas push y no avances.
```

## Objetivo

Reemplazar la identificación frágil por fecha y nombre.

## Reglas

- Cada evento debe incluir `request_item_id`.
- La zona horaria será `America/Argentina/Buenos_Aires`.
- No buscar eventos por nombre.
- Mostrar:
  - Medicamento.
  - Presentación.
  - Médico.
  - Estado.
  - Fecha.
- En celular usar vista de lista como predeterminada.
- En escritorio se puede usar mes.

## Estimación

La estimación debe ser transparente:

- Requiere al menos dos o tres solicitudes comparables.
- Calcular intervalo mediano o promedio robusto.
- Mostrar que es una estimación, no una indicación médica.
- No calcular cuando los datos son insuficientes.
- No mezclar distintas dosis del mismo medicamento.
- Calcular por presentación.

## Pruebas

- Dos solicitudes del mismo medicamento con diferente dosis.
- Eventos del mismo día.
- Eventos con mismo nombre.
- Zona horaria.
- Vista móvil.
- Cálculo con datos suficientes.
- Cálculo sin datos suficientes.
- Intervalos anómalos.
- Filtros.
- Apertura del detalle correcto.

## Criterios de aceptación

- Cada evento abre el registro correcto.
- No se mezclan presentaciones.
- El calendario funciona en celular.
- La estimación es explicable.
- Commit automático creado.

---

# Fase 9. Dashboard y reportes simples

## Prompt para Codex

```text
Trabajá únicamente en la Fase 9.

Implementá un dashboard simple con métricas útiles, sin convertirlo en un panel complejo. Usá Chart.js y consultas eficientes. Mostrá solicitudes por mes, medicamentos más pedidos, estados y próximos pedidos estimados. Los gráficos deben adaptarse al celular y tener alternativa textual.

Probá cálculos, años vacíos, filtros y responsive. Corregí todo. Actualizá estado y hacé:
fase-09: implementar dashboard y reportes

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Ofrecer información útil sin distraer del flujo principal.

## Métricas

- Solicitudes del mes.
- Medicamentos pendientes.
- Correos con error.
- Medicamento más solicitado.
- Próximas solicitudes estimadas.
- Solicitudes por mes.
- Solicitudes por medicamento.
- Distribución por estado.

## Reglas visuales

- Máximo de cuatro métricas principales.
- Gráficos legibles.
- No usar más de seis series simultáneas.
- Leyendas cortas.
- Alternativa en lista para celular.
- No depender exclusivamente del color.
- Carga diferida para no retrasar el formulario.

## Pruebas

- Base vacía.
- Un año.
- Varios años.
- Filtro anual.
- Medicamentos con varias presentaciones.
- Datos del mes.
- Datos por estado.
- API JSON.
- Rendimiento básico.
- Responsive.

## Criterios de aceptación

- Los números coinciden con la base.
- El dashboard no ralentiza la solicitud.
- La pantalla es comprensible en celular.
- Commit automático creado.

---

# Fase 10. Importador desde Google Sheets o CSV

## Prompt para Codex

```text
Trabajá únicamente en la Fase 10.

Creá un importador seguro para los datos históricos exportados desde las hojas Historial_Pedidos y Medicos. Debe admitir modo simulación, validar encabezados, normalizar nombres y convertir cada bloque Medicamento 1, 2 y 3 en ítems independientes. Debe preservar todas las combinaciones de tipo, dosis, unidad y cajas.

No uses datos reales en pruebas. Generá fixtures ficticios. El importador debe ser idempotente y producir un informe. Probá casos normales y defectuosos. Luego actualizá estado y commit:
fase-10: importar datos historicos

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Migrar sin perder el historial ni repetir el defecto del modelo anterior.

## Entrada

CSV con columnas equivalentes a:

```text
Fecha
Nombre Paciente
Médico
Email Médico
Medicamento 1
Tipo 1
Dosis 1
Medida 1
Cajas 1
Medicamento 2
Tipo 2
Dosis 2
Medida 2
Cajas 2
Medicamento 3
Tipo 3
Dosis 3
Medida 3
Cajas 3
Status
Mes
```

## Comando sugerido

```text
flask import-legacy --history archivo.csv --doctors medicos.csv --dry-run
flask import-legacy --history archivo.csv --doctors medicos.csv
```

## Reglas

- `--dry-run` no modifica la base.
- Validar encabezados.
- Informar filas descartadas.
- Importar cada medicamento como ítem.
- Crear medicamentos normalizados.
- Crear presentaciones únicas.
- Mantener presentaciones de 50 mg y 100 mg por separado.
- Convertir estados antiguos.
- Evitar duplicados al ejecutar dos veces.
- Generar informe JSON o texto.
- Hacer copia de seguridad antes de una importación real.

## Pruebas

- Una fila con un medicamento.
- Una fila con tres.
- Campos vacíos.
- Fecha inválida.
- Dosis decimal.
- Unidad desconocida.
- Médico inexistente.
- Duplicados.
- Segunda ejecución.
- Modo simulación.
- Informe de resultados.
- Transacción revertida ante error crítico.

## Criterios de aceptación

- No se pierden presentaciones.
- La importación es repetible.
- Existe simulación.
- Existe informe.
- Commit automático creado.

---

# Fase 11. Autenticación, seguridad, auditoría y copias de seguridad

## Prompt para Codex

```text
Trabajá únicamente en la Fase 11.

Protegé la aplicación con autenticación simple para un usuario administrador, sesiones seguras, CSRF, rate limiting básico y auditoría. Implementá backup y restauración de SQLite mediante comandos documentados. No incorpores Entra ID todavía.

Revisá secretos, logs, XSS, inyección, permisos y cabeceras. Agregá pruebas de acceso, CSRF, sesión y backup. Corregí todo. Actualizá estado y hacé:
fase-11: reforzar seguridad y backups

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Evitar que una URL abierta exponga información personal o permita enviar correos.

## Seguridad mínima

- Login.
- Contraseña con hash robusto.
- Sesión segura.
- Cookies `HttpOnly`.
- `SameSite`.
- `Secure` en producción.
- CSRF.
- Protección de rutas.
- Cierre de sesión.
- Rate limiting básico.
- Cabeceras de seguridad.
- Validación del lado servidor.
- Escape de salida.
- Sanitización de vista previa.
- Secretos solo en entorno.
- `.env` ignorado por Git.
- No guardar contraseñas en logs.

## Auditoría

Registrar:

- Login correcto e incorrecto.
- Creación de solicitud.
- Envío.
- Reintento.
- Cambio de estado.
- Modificación de médico.
- Modificación de paciente.
- Importación.
- Backup y restauración.

## Backup

Comandos sugeridos:

```text
flask backup-db
flask restore-db archivo.sqlite
```

Reglas:

- Nombre con fecha y hora.
- Integridad verificada.
- No sobrescribir sin control.
- Restauración en una base temporal antes de reemplazar.
- Documentar ubicación.

## Pruebas

- Ruta protegida.
- Login válido e inválido.
- CSRF.
- Sesión expirada.
- Logout.
- Rate limit.
- XSS.
- Backup.
- Restauración.
- Auditoría.
- Variables de entorno faltantes.

## Criterios de aceptación

- Ninguna pantalla sensible es pública.
- Backup probado.
- Restauración probada.
- Auditoría útil.
- Commit automático creado.

---

# Fase 12. Pruebas integrales, accesibilidad y experiencia móvil

## Prompt para Codex

```text
Trabajá únicamente en la Fase 12.

Realizá una revisión integral del sistema sin agregar funciones nuevas. Corregí regresiones, accesibilidad, mensajes, navegación, rendimiento y responsive. Probá el flujo completo desde login hasta envío, historial, estados, calendario, dashboard e importación simulada.

Usá tamaños móviles 360, 390 y 430, además de tablet y escritorio. Documentá evidencia y resultados. Solo cuando toda la suite pase, actualizá estado y hacé:
fase-12: completar pruebas integrales y responsive

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Convertir el conjunto de funciones en una aplicación coherente y preparada para producción.

## Pruebas de flujo completo

1. Iniciar sesión.
2. Elegir médico.
3. Elegir medicamento con una presentación.
4. Elegir medicamento con varias presentaciones.
5. Crear una nueva presentación.
6. Guardar solicitud.
7. Revisar correo.
8. Enviar con proveedor falso.
9. Simular error.
10. Reintentar.
11. Consultar historial.
12. Cambiar estado individual.
13. Abrir calendario.
14. Abrir dashboard.
15. Ejecutar importación simulada.
16. Crear backup.
17. Cerrar sesión.

## Revisión móvil

- 360 × 640.
- 390 × 844.
- 430 × 932.
- Orientación vertical.
- Orientación horizontal.
- Teclado virtual.
- Botones táctiles.
- Modales.
- Calendario.
- Gráficos.
- Listas largas.
- Mensajes de error.

## Accesibilidad

- Etiquetas asociadas.
- Navegación por teclado.
- Foco visible.
- Contraste.
- Texto alternativo.
- No depender solo del color.
- Mensajes anunciables.
- Jerarquía de títulos.

## Rendimiento

- Evitar consultas repetidas.
- Evitar cargar dashboard en el formulario.
- Paginar historial.
- No devolver todo el historial al navegador.
- Índices de base.
- Tamaño razonable de JavaScript y CSS.

## Criterios de aceptación

- Suite completa verde.
- Sin errores de consola.
- Sin scroll horizontal.
- Flujo completo funcional.
- Evidencia de tamaños probados.
- Sin nuevas funciones fuera de alcance.
- Commit automático creado.

---

# Fase 13. Despliegue en VM y operación

## Prompt para Codex

```text
Trabajá únicamente en la Fase 13.

Prepará el despliegue productivo en una VM Debian usando Gunicorn, Nginx y systemd. Incluí configuración de entorno, HTTPS preparado, firewall documentado, backups programados, logs, actualización y rollback. No incluyas secretos ni ejecutes acciones destructivas.

Validá la configuración localmente todo lo posible y agregá un procedimiento de prueba posterior al despliegue. Si todo está correcto, actualizá estado y hacé:
fase-13: preparar despliegue en VM

No pidas autorización, no hagas push y detenete.
```

## Objetivo

Dejar la aplicación lista para instalar y mantener en una VM.

## Arquitectura

```text
Navegador
→ HTTPS
→ Nginx
→ Gunicorn
→ Flask
→ SQLite
```

## Archivos esperados

```text
deploy/
  medicamentos.service
  nginx-medicamentos.conf
  install.sh
  update.sh
  rollback.sh
  backup.sh
docs/
  DESPLIEGUE_VM.md
  OPERACION.md
  RECUPERACION.md
```

## Reglas

- Servicio ejecutado con usuario sin privilegios.
- Base fuera del repositorio.
- Secretos fuera del repositorio.
- Gunicorn escuchando en localhost o socket Unix.
- Nginx como único punto público.
- HTTPS documentado.
- Firewall con mínimos puertos.
- Logs con rotación.
- Backup diario.
- Conservación definida.
- Restauración probada.
- Actualización con rollback.
- No usar `git reset --hard` sin respaldo.
- Health check.
- No exponer servidor de desarrollo Flask.

## Instalación

El documento debe incluir:

1. Requisitos.
2. Usuario de servicio.
3. Directorios.
4. Entorno virtual.
5. Dependencias Python y Node de compilación.
6. Compilación de Tailwind CSS 4 y Flowbite.
7. Variables.
8. Migraciones.
9. Servicio.
10. Nginx.
11. HTTPS.
12. Firewall.
13. Backup.
14. Prueba.
15. Actualización.
16. Rollback.

## Pruebas

- Validar sintaxis de Nginx si está disponible.
- Validar unidad systemd.
- Iniciar Gunicorn localmente.
- Consultar `/health`.
- Verificar permisos.
- Verificar rutas de archivos.
- Probar backup.
- Probar restauración en entorno de prueba.
- Probar script de actualización en modo seguro.
- Documentar prueba desde celular.

## Criterios de aceptación

- Despliegue reproducible.
- Servicio reiniciable.
- HTTPS preparado.
- Backup y recuperación documentados.
- Procedimiento de actualización seguro.
- Commit automático creado.

---

# 7. Validación final del proyecto

Al terminar la Fase 13, la aplicación debe cumplir:

| Requisito | Validación |
|---|---|
| Alojable en VM | Gunicorn, Nginx y systemd |
| Abierta por navegador | HTTPS |
| Simple | Flujo principal evidente |
| Intuitiva | Mensajes y acciones comprensibles |
| Responsiva | Probada desde 360 píxeles |
| Catálogo correcto | Medicamento separado de presentación |
| Dosis correcta | Tipo, dosis, unidad y cajas viajan juntas |
| Varias dosis | Selector de presentación |
| Sin historial | Carga manual |
| Correo confiable | Bandeja y reintentos |
| Sin duplicados | Idempotencia |
| Historial preciso | Ítems individuales |
| Calendario seguro | Identificadores de base |
| Datos migrables | Importador CSV |
| Seguridad | Login, CSRF y secretos externos |
| Continuidad | Backup y restauración |
| Trazabilidad | Auditoría |
| Control de versiones | Un commit por fase |

---

# 8. Prompt breve de reanudación

Usar este prompt cuando una sesión de Codex se interrumpa:

```text
Reanudá exclusivamente la fase en curso del archivo PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md.

Leé docs/ESTADO_PROYECTO.md, revisá git status y continuá desde el último punto comprobable. No repitas trabajo ya terminado, no avances de fase y no amplíes alcance. Ejecutá las pruebas de la fase, corregí hasta que pasen, actualizá el estado y hacé el commit automático indicado. No pidas autorización y no hagas push.
```

---

# 9. Prompt para auditar una fase antes de continuar

Usar solamente cuando haya dudas sobre el resultado de una fase:

```text
Auditá únicamente la última fase completada. Compará el commit actual con los criterios de aceptación definidos en PLAN_DESARROLLO_APP_MEDICAMENTOS_CODEX.md. Ejecutá sus pruebas y buscá regresiones, código fuera de alcance y fallas responsive.

Si encontrás errores, corregilos, repetí las pruebas, actualizá docs/ESTADO_PROYECTO.md y creá un commit automático:
fix: corregir auditoria de fase

Si no encontrás errores, no modifiques archivos ni crees commit. No avances a otra fase y no hagas push.
```

---

# 10. Convención de commits

```text
fase-00: documentar sistema actual y linea base
fase-01: crear base Flask responsive
fase-02: crear modelo de datos y migraciones
fase-03: implementar catalogo y presentaciones inteligentes
fase-04: gestionar paciente y medicos
fase-05: crear flujo de solicitudes
fase-06: implementar correo y bandeja de salida
fase-07: implementar historial y estados
fase-08: implementar calendario y estimaciones
fase-09: implementar dashboard y reportes
fase-10: importar datos historicos
fase-11: reforzar seguridad y backups
fase-12: completar pruebas integrales y responsive
fase-13: preparar despliegue en VM
```

Correcciones posteriores:

```text
fix: describir correccion
docs: actualizar documentacion
test: ampliar cobertura
```

No agrupar varias fases dentro del mismo commit.

---

# 11. Regla final para Codex

La prioridad no es escribir mucho código. La prioridad es construir una aplicación confiable mediante incrementos pequeños, comprobables y reversibles.

Codex debe:

- Resolver una sola fase.
- Probarla.
- Corregirla.
- Documentarla.
- Hacer el commit automáticamente.
- Detenerse.

Ese ciclo debe repetirse hasta completar el proyecto.
