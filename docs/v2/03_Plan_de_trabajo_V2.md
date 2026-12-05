# Plan de trabajo de la versión 2

Equipo de seis integrantes; desarrollo del 1 al 13 de diciembre, entrega el 21 de diciembre

Documento 2.1 | 1 de diciembre de 2026

## Objetivo y fechas

| Periodo | Qué se hace |
| --- | --- |
| **Mar 1 – dom 13 dic** | Desarrollo. Cada función la construye completa una sola persona. **El código se congela el domingo 13 a las 23:59** y se hace el despliegue final. |
| **Lun 14 – dom 20 dic** | Ejecución de los 23 casos, correcciones, documentación, video e informe. |
| **Lun 21 dic** | Entrega del informe a la hora indicada en el aula virtual. |

**Ya terminado (28–30 de noviembre):**

- J0: documentos V2, decisiones y etiqueta `v1.0`. Las decisiones fueron:
  - D-01: nombre «Huertos»;
  - D-02: código en `codigo/`;
  - D-03: PythonAnywhere con la cuenta `huertosnova`;
  - D-04: la profesora movió la entrega al 21 de diciembre.
- J1: reorganización del repositorio en `codigo/`.
- J2: despliegue de V1 en <https://huertosnova.pythonanywhere.com> y `docs/v2/despliegue.md` preliminar.

Las demás tareas empiezan hoy, martes 1 de diciembre.

## Dedicación estimada

Las horas sirven para detectar sobrecarga; no son cuotas ni un registro.

| Integrante y rol | Desarrollo (1–13 dic) | Pruebas y cierre (14–21 dic) | Total |
| --- | --- | --- | --- |
| Juan, gestor | 25 h | 10 h | 35 h |
| Matthew, analista | 31 h | 5,5 h | 36,5 h |
| Doménica, diseñadora | 21 h | 10,5 h | 31,5 h |
| Bryan, programador 1 | 25 h | 5,5 h | 30,5 h |
| Fernando, programador 2 | 22 h | 8,5 h | 30,5 h |
| Guillermo, tester | 22 h | 10 h | 32 h |

En total son unas 196 horas en 21 días: alrededor de 1 h 30 min diarios por persona. Los fines de semana pesan más que los días laborables.

## Reglas para trabajar sin depender de otros

1. **Una función, una persona.** Quien hace una función hace todo: modelo, migración, servicio, formulario, vista, plantilla completa, enlace en el menú y pruebas automáticas. No hay plantillas «mínimas» que otra persona termine después.
2. **Plantillas.** Se usan las clases de Bootstrap y, si ya existen, los componentes de Doménica. Al final, Doménica ajusta la accesibilidad y el diseño de todas las pantallas por su cuenta (D4), sin pedir nada a nadie.
3. **Secciones en pantallas ajenas.** Si una función añade algo a una pantalla de otra persona, lo pone en su propio archivo (por ejemplo `actividades/_insignias.html`) y agrega una sola línea `{% include %}`. Del mismo modo, quien añade pruebas a una aplicación ajena usa su propio archivo `tests_<función>.py` (por ejemplo `actividades/tests_insignias.py`), que Django también ejecuta.
4. **Migraciones en orden.** Cada aplicación tiene un orden fijo:

   | Aplicación | Orden |
   | --- | --- |
   | `comunidades` | Solo Bryan (B1) |
   | `cuentas` | Bryan (B1) y después Juan (J4) |
   | `foro` | Solo Matthew (M1) |
   | `catalogo` | Solo Matthew (M3) |
   | `actividades` | Solo Fernando (F4) |
5. **Ruff y pruebas en cada PR.** Antes de cada PR, cada persona ejecuta `manage.py test` y Ruff sobre los archivos que tocó y los deja sin errores. No hay una tarea aparte de refactorización.
6. **Integración.** Juan revisa e integra todas las PR en los hitos. No hay revisores adicionales ni reuniones de coordinación.
7. **Estado.** Cada miércoles y sábado, cada persona escribe en el grupo dos líneas: qué terminó y qué la bloquea.

**Las únicas cinco dependencias.** Todas son de orden: una persona usa algo que otra ya entregó. Nadie trabaja a la par con nadie.

| Lo que se entrega | Quién y cuándo | Lo usan |
| --- | --- | --- |
| Documento de historias de usuario (Word) | Matthew, M0, vie 4 | Guillermo (casos de prueba, G3) |
| `huertos/imagenes.py` y Pillow | Fernando, F1, mié 2 | Matthew (fotos del foro y del catálogo) y Fernando (evidencias) |
| Perfil MSP, `msp_requerido` y campos nuevos de `Huerto` | Bryan, B1, jue 3 | Fernando (ubicación), Guillermo (ranking), Juan (aceptaciones) y Matthew (catálogo) |
| Modelos del foro | Matthew, M1, sáb 5 | Juan (respuesta automática, desde el lunes 7) y Bryan (moderación, desde el jueves 10) |
| Ficha MSP | Bryan, B2, dom 6 | Doménica (incluye el gemelo) y Fernando (incluye las fotos de evidencia) |

## Hitos

Juan integra las PR que estén listas, ejecuta las pruebas y, desde H2, redespliega con un respaldo previo.

| Hito | Se integra |
| --- | --- |
| H1<br>jue 3 dic, 22:00 | F1 imágenes, G1 herramientas de calidad, B1 configuración y perfil MSP, D1 identidad y componentes |
| H2<br>dom 6 dic, 22:00 | M1 foro, D2 páginas de error, F2 ubicación, G2 rankings, B2 panel y ficha, J4 aceptaciones, J7a calendario por mes y año |
| H3<br>mié 9 dic, 22:00 | J5 respuesta automática, B3 validación, F3 mapa, M3a catálogo (crear y editar) |
| H4<br>sáb 12 dic, 22:00 | D3 gemelo, G4 insignias, J6 fuentes, J7b eventos lunares 2027, J8 README, B4 moderación, M3b catálogo (foto, retiro y reactivación), F4 evidencias |
| H5<br>dom 13 dic, 23:59 | G5 escenario de demostración, D4 accesibilidad y diseño. **Congelación y despliegue final.** |

**Corte único:** si las insignias (G4) no están integradas el sábado 12 a las 22:00, quedan fuera de V2 y se declara en el informe. Las demás funciones no se recortan; si alguien se atrasa, Juan reasigna la función completa a quien tenga menos carga.

## Calendario por día

| Fecha | Juan | Matthew | Doménica | Bryan | Fernando | Guillermo |
| --- | --- | --- | --- | --- | --- | --- |
| mar 1 | J3 textos legales | M0 historias; M1 modelos del foro | D1 logotipo y base | B1 configuración | F1 imágenes | G1 herramientas |
| mié 2 | J3 textos legales | M0 historias; M1 temas y respuestas | D1 componentes | B1 perfil MSP | F1 PR 20:00 | G1 PR 20:00 |
| jue 3 | Integra H1 22:00 | M0 historias; M1 temas y respuestas | D1 PR 18:00 | B1 migraciones; PR 18:00 | F2 coordenadas | G2 rankings |
| vie 4 | J4 aceptaciones; J7a calendario | M0 entrega 20:00; M1 imágenes del foro | D2 páginas de error | B2 panel | F2 formulario | G2 rankings |
| sáb 5 | J4 aceptaciones; J7a PR 20:00 | M1 PR 20:00 | D3 gemelo | B2 ficha | F2 `ubicacion.js`; PR 20:00 | G2 PR 20:00 |
| dom 6 | J4 PR 17:00; integra H2 22:00 | — | D3 gemelo | B2 PR 17:00 | F3 mapa | G3 casos CP-01 a CP-10 |
| lun 7 | J5 respuesta automática | M3a catálogo | D3 gemelo | B3 validación | F3 mapa | G3 casos CP-11 a CP-16 |
| mar 8 | J5 PR 20:00 | M3a catálogo | D3 gemelo | B3 vuelta a pendiente | F3 `mapa.js` | G3 casos CP-17 a CP-23; G4 insignias |
| mié 9 | J6 fuentes; integra H3 22:00 | M3a PR 20:00 | D3 gemelo | B3 PR 20:00 | F3 PR 20:00 | G4 insignias |
| jue 10 | J6 PR 20:00 | M3b foto del catálogo | D3 PR 20:00 | B4 moderación | F4 evidencias | G4 PR 20:00 |
| vie 11 | J7b eventos 2027; J8 README | M3b retiro y reactivación | D4 accesibilidad | B4 moderación | F4 evidencias | G5 demostración |
| sáb 12 | J8 PR 17:00; integra H4 22:00 | M3b PR 17:00 | D4 accesibilidad | B4 PR 17:00 | F4 PR 17:00 | G5 demostración |
| dom 13 | J9 congelación y despliegue final | M4 historias y alcance | D4 PR 18:00 | — | — | G5 PR 12:00 |
| lun 14 | J10 CP-03, CP-10 | M5 CP-05 | D5 CP-01, CP-04 | B5 CP-07, CP-08 | F5 CP-09, CP-11 | G6 publica el commit 09:00; CP-02 |
| mar 15 | J10 CP-17 | M5 CP-06 | D5 CP-14 | B5 CP-13 | F5 CP-15, CP-22; F6 arquitectura | G6 CP-12, CP-18 |
| mié 16 | J10 CP-19 | M5 CP-16 | D5 CP-23 | B5 CP-21 | F6 arquitectura | G6 CP-20; defectos 22:00 |
| jue 17 | J11 corrige | M6 corrige | D6 corrige | B6 corrige | F7 corrige | — |
| vie 18 | J11 redespliegue 14:00 | M6 corrige hasta 12:00 | D6 capturas | B6 corrige hasta 12:00 | F7 corrige hasta 12:00 | G7 casos afectados 14:00–20:00 |
| sáb 19 | Graba | Graba | D7 graba y edita el video | Graba | Graba | G8 cierra resultados; graba |
| dom 20 | J12 informe y PDF | — | — | — | — | — |
| lun 21 | J13 entrega y renovación | — | — | — | — | — |

El sábado 19, cada persona graba su parte antes de las 16:00 y la envía a Doménica. Además, cada persona envía a Juan antes de las 22:00 su declaración de uso de IA y una línea de aprendizaje.

## Juan Camilo Chugá Rosero — Gestor

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| J0, J1, J2<br>28–30 nov | Terminadas. | — |
| J3<br>mar 1 – mié 2<br>2 h | Textos legales con su versión: términos y condiciones 1.0; aviso de datos 2.0, que añade MSP, mapa aproximado, foro y fotos sin rostros; reglas del foro 1.0. | `cuentas/aviso.py` |
| J4<br>vie 4 – dom 6<br>5 h | Aceptaciones, después de integrar B1: campos y migración en `Usuario`, tres casillas en el registro, middleware de aceptaciones pendientes, pantalla de aceptación, textos en el perfil y pruebas. **PR dom 6, 17:00.** | `cuentas/models.py`, `migrations/`, `forms.py`, `servicios.py`, `middleware.py`, `views.py`, `urls.py`, `tests.py`; `templates/cuentas/`; `huertos/settings.py` (middleware) |
| J5<br>lun 7 – mar 8<br>3 h | Respuesta automática sobre los modelos de M1: al crear un tema con planta, se crea la respuesta que muestra los datos vigentes de la ficha, con contraindicaciones, fuentes y aviso médico. Pruebas con y sin planta. **PR mar 8, 20:00.** | `foro/automatica.py`; una llamada en `foro/servicios.py`; `templates/foro/_respuesta_automatica.html`; `foro/tests_automatica.py` |
| J6<br>mié 9 – jue 10<br>3 h | Página de fuentes completa, con enlace en el menú y pruebas. **PR jue 10, 20:00.** | `catalogo/servicios.py`, `views.py`, `urls.py`, `tests_fuentes.py`; `templates/catalogo/fuentes.html` |
| J7a<br>vie 4 – sáb 5<br>2 h | Calendario por mes y año (detectado por Matthew al preparar M0): el período se deduce de los eventos cargados, sin años fijos en el código; la vista recibe `?anio=&mes=`, los enlaces antiguos sin año siguen funcionando y las flechas cruzan de diciembre a enero. Pruebas con eventos ficticios. Se integra antes del lunes 7 para no chocar con M3a en `catalogo`. **PR sáb 5, 20:00.** | `catalogo/servicios.py`, `views.py`, `templatetags/presentacion.py`, `tests.py`, `tests_calendario.py`; `templates/catalogo/calendario.html` |
| J7b<br>vie 11<br>1 h | Eventos lunares de enero a marzo de 2027, verificados en USNO. Con J7a, el calendario los muestra sin cambiar código. **PR vie 11, 20:00.** | `catalogo/datos/luna.py` |
| J8<br>vie 11 – sáb 12<br>3 h | README V2 para desarrolladores: estado, instalación con Pillow y herramientas de desarrollo, cuenta MSP, demostración, pruebas, calidad, enlace al despliegue y estructura. **PR sáb 12, 17:00.** | `README.md` |
| Integraciones<br>H1 a H4<br>4 h | Integrar las PR en el orden de llegada, ejecutar las pruebas y redesplegar con respaldo desde H2 (`despliegue.md`, sección 5). | Servidor |
| J9<br>dom 13<br>2 h | Integrar H5 y congelar a las 23:59. Despliegue final con base nueva: `migrate`, `cargar_catalogo`, `crear_cuenta_msp` y `crear_demo.py` con `DEMO_PASSWORD`. Prueba de humo. Completar el registro de `despliegue.md` y corregir la vigencia: se renueva **cada mes**, no cada tres meses. | Servidor; `docs/v2/despliegue.md` |
| J10<br>lun 14 – mié 16<br>3 h | Ejecutar CP-03, CP-10, CP-17 y CP-19. Verificar el enlace cada día del 14 al 21. | `docs/v2/pruebas/resultados.md` |
| J11<br>jue 17 – vie 18<br>2 h | Corregir los defectos asignados de aceptaciones, respuesta automática y fuentes. Redesplegar las correcciones el viernes 18 a las 14:00. | Servidor |
| Video<br>sáb 19<br>0,5 h | Grabar el segmento de despliegue. | — |
| J12<br>dom 20<br>4 h | Armar el informe en la plantilla oficial con los documentos de `docs/v2/`, la tabla de resultados, la declaración de IA, los aprendizajes, los enlaces y las referencias. Exportar `Proyecto-Version2-NovaAlexandria.pdf` y probar los enlaces en una ventana privada. | Informe |
| J13<br>lun 21<br>0,5 h | Entregar el PDF y pulsar *Run until 1 month from today* en PythonAnywhere, para que el producto siga activo durante la evaluación. Repetirlo a mediados de enero si hace falta. | Aula virtual; PythonAnywhere |

## Matthew Vladimir Redín Espinel — Analista

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| M0<br>mar 1 – vie 4<br>4 h | Documento de historias de usuario de la versión 2 en Word, con la plantilla usada en V1: HU-001 a HU-024 con la numeración del alcance (sección «Historias de usuario»), cada una con sus criterios de aceptación tomados de las secciones del alcance y de RC-01 a RC-16. **Se comparte en la carpeta de documentación del equipo el viernes 4 a las 20:00**, para que Guillermo escriba los casos (G3). | Carpeta compartida de documentación |
| M1<br>mar 1 – sáb 5<br>11 h | Aplicación `foro` completa salvo la respuesta automática y la moderación:<br>• modelos `Tema`, `Respuesta` (con `automatica` y autor opcional), `Reporte` y el historial `Moderacion`, con los campos de moderación y los métodos `ocultar()` y `restaurar()` ya incluidos para que Juan y Bryan no creen migraciones;<br>• temas y respuestas con imagen (usa `huertos/imagenes.py` desde el miércoles 2);<br>• paginación, aviso médico, plantillas, enlace en el menú y pruebas.<br>**PR sáb 5, 20:00.** | `foro/`; `templates/foro/`; `huertos/settings.py`; `huertos/urls.py` |
| M3a<br>lun 7 – mié 9<br>8 h | Catálogo MSP, primera parte: migración en `catalogo` (activa, foto subida, última edición), lista MSP y crear y editar fichas sin foto, con las validaciones del alcance. Pruebas, incluido que otros perfiles reciben 403. **PR mié 9, 20:00.** | `catalogo/models.py`, `migrations/`, `forms.py`, `servicios.py`, `views.py`, `urls.py`, `tests.py`; `templates/catalogo/` |
| M3b<br>jue 10 – sáb 12<br>7 h | Catálogo MSP, segunda parte: foto con autor y licencia, retirar y reactivar con confirmación, catálogo y foro solo con plantas activas, etiqueta «Retirada» y una línea en `comunidades` para elegir solo plantas activas (después de B3). Pruebas. **PR sáb 12, 17:00.** | `catalogo/`; `foro/forms.py`; `comunidades/forms.py` (una línea) |
| M4<br>dom 13<br>1 h | Actualizar el documento de historias y el alcance con lo realmente implementado. | Documento de historias; `docs/v2/01_Alcance_V2_Huertos_Medicinales.md` |
| M5<br>lun 14 – mié 16<br>3 h | Ejecutar CP-05, CP-06 y CP-16. | `docs/v2/pruebas/resultados.md` |
| M6<br>jue 17 – vie 18<br>2 h | Corregir los defectos asignados del foro y del catálogo hasta el viernes a las 12:00. | `foro/`; `catalogo/` |
| Video<br>sáb 19<br>0,5 h | Grabar el segmento de documentación. | — |

## Doménica Anabell Astudillo Ayala — Diseñadora

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| D1<br>mar 1 – jue 3<br>6 h | Logotipo SVG y favicon. `base.html` con el nombre «Huertos» y el menú organizado por perfil (cada dueño de función añade después su enlace). Componentes genéricos: confirmación, paginación, imagen con texto alternativo y etiqueta de estado. Estilos. **PR jue 3, 18:00.** | `static/img/marca/`; `templates/base.html`; `templates/componentes/`; `static/css/estilos.css` |
| D2<br>vie 4<br>1 h | Páginas `403.html`, `404.html` y `500.html`, sin detalles técnicos. Django las usa solas cuando DEBUG está desactivado. **PR vie 4, 20:00.** | `templates/` |
| D3<br>sáb 5 – jue 10<br>9 h | Gemelo digital: un `inclusion_tag` que dibuja el SVG con suelo, cerca, zonas por diseño, agua y plantas por estado, más leyenda y descripción textual. Se incluye en «Mi huerto» y en la ficha MSP (después de B2). Pruebas del tag con distintas configuraciones. **PR jue 10, 20:00.** | `actividades/templatetags/gemelo.py`; `templates/actividades/_gemelo.html`; una línea `include` en `inicio_huerto_virtual.html` y en `supervision/ficha_huerto.html`; `actividades/tests_gemelo.py` |
| D4<br>vie 11 – dom 13<br>5 h | Accesibilidad y diseño de todas las pantallas: Lighthouse, teclado, contraste, foco, texto alternativo y anchos de 360, 768 y 1366 píxeles. **PR dom 13, 18:00.** | `templates/`; `static/css/estilos.css` |
| D5<br>lun 14 – mié 16<br>4 h | Ejecutar CP-01, CP-04, CP-14 y CP-23. | `docs/v2/pruebas/resultados.md` |
| D6<br>jue 17 – vie 18<br>3 h | Corregir los defectos asignados de plantillas, estilos y gemelo. Capturas finales y una página breve de diseño. | `templates/`; `docs/v2/diseno/` |
| D7<br>sáb 19<br>3,5 h | Grabar el segmento del participante, editar el video de 5 a 10 minutos, publicarlo como no listado y enviar el enlace a Juan antes de las 22:00. | Video |

## Bryan Steeven Ayala Pabón — Programador 1

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| B1<br>mar 1 – jue 3<br>7 h | Configuración por entorno: DEBUG, cookies `Secure`, HSTS, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_SSL_REDIRECT` y `STATIC_ROOT`. Comprobar en PythonAnywhere si llega `X-Forwarded-Proto` y anotarlo en `despliegue.md`. `Usuario.es_msp`, `permisos.py` (`msp_requerido`) y el comando `crear_cuenta_msp`. En `Huerto`: provincias, latitud, longitud, `validacion_estado` y `configuracion_actualizada`. Modelo `RevisionHuerto`. Restricciones y migraciones. El MSP no crea ni se une a comunidades y entra al panel. Pruebas. **PR jue 3, 18:00.** | `huertos/settings.py`; `huertos/views.py`; `cuentas/`; `comunidades/`; `docs/v2/despliegue.md` |
| B2<br>vie 4 – dom 6<br>7 h | Aplicación `supervision`: panel con filtros y paginación, y ficha de solo lectura. Escribe él mismo `resumen_para_supervision` en `actividades/servicios.py`. Plantillas completas, menú MSP y pruebas (403 para otros perfiles; la ficha no contiene datos personales; `assertNumQueries`). **PR dom 6, 17:00.** | `supervision/` (incluidas sus pruebas); `actividades/servicios.py` (una función nueva); `templates/supervision/` |
| B3<br>lun 7 – mié 9<br>6 h | Validar y rechazar con confirmación, motivo y comprobación de revisión desactualizada. Vuelta a pendiente en `configurar_huerto`. Estado y motivo en «Mi huerto» y aviso en el configurador. Pruebas. **PR mié 9, 20:00.** | `supervision/`; `comunidades/servicios.py`, `views.py`; `templates/comunidades/`; `templates/actividades/_estado_validacion.html` |
| B4<br>jue 10 – sáb 12<br>5 h | Moderación del foro sobre los modelos de M1: reportar, reportes pendientes, ocultar y restaurar (con los métodos `ocultar()` y `restaurar()` del modelo, que guardan el historial) y descartar. Plantillas, menú MSP y pruebas. **PR sáb 12, 17:00.** | `foro/moderacion.py`; `foro/views.py`, `urls.py`, `tests.py`; `templates/foro/` |
| B5<br>lun 14 – mié 16<br>3 h | Ejecutar CP-07, CP-08, CP-13 y CP-21. | `docs/v2/pruebas/resultados.md` |
| B6<br>jue 17 – vie 18<br>2 h | Corregir los defectos asignados de cuentas, comunidades, supervisión y moderación hasta el viernes a las 12:00. | Módulos a su cargo |
| Video<br>sáb 19<br>0,5 h | Grabar el segmento del MSP. | — |

## Fernando Alonso Carrera Zambrano — Programador 2

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| F1<br>mar 1 – mié 2<br>3 h | `procesar_imagen`: tamaño, tipo real, dimensiones, reducción, orientación, quitar metadatos y nombre `uuid4`. Pillow en `requirements.txt`, `MEDIA_ROOT` y `MEDIA_URL` en `settings.py`, y servir los archivos subidos en desarrollo. Pruebas con imágenes generadas. **PR mié 2, 20:00.** | `huertos/imagenes.py`; `huertos/settings.py`; `huertos/urls.py`; `huertos/tests.py`; `requirements.txt` |
| F2<br>jue 3 – sáb 5<br>6 h | Ubicación: `validar_coordenadas`, campos en el formulario del configurador (después de B1), Leaflet 1.9.4 local, `ubicacion.js` con clic y «Usar mi ubicación», funcionamiento sin JavaScript y pruebas. **PR sáb 5, 20:00.** | `comunidades/ubicacion.py`, `forms.py`, `tests.py`; `static/vendor/leaflet/`; `static/js/ubicacion.js`; `templates/comunidades/configurar_huerto.html` |
| F3<br>dom 6 – mié 9<br>7 h | Aplicación `mapa`: visibilidad por perfil, redondeo, sin dirección ni contacto, `json_script`, `mapa.js`, leyenda, lista accesible, menú y pruebas (contenido del HTML y `assertNumQueries`). **PR mié 9, 20:00.** | `mapa/`; `static/js/mapa.js`; `templates/mapa/` |
| F4<br>jue 10 – sáb 12<br>6 h | Evidencias: campos de foto en `Actividad` con su migración, formulario de registro, vista en el historial y en la ficha MSP (`include`) y pruebas (la foto no cambia estados, plazos ni puntos). **PR sáb 12, 17:00.** | `actividades/`; `templates/actividades/`; una línea `include` en `supervision/ficha_huerto.html` |
| F5<br>lun 14 – mar 15<br>3 h | Ejecutar CP-09, CP-11, CP-15 y CP-22. | `docs/v2/pruebas/resultados.md` |
| F6<br>mar 15 – mié 16<br>3 h | Actualizar la arquitectura al código integrado: aplicaciones, modelos, servicios, imágenes compartidas, insignias, gemelo y catálogo MSP. | `docs/v2/02_Arquitectura_V2_Django.md` |
| F7<br>jue 17 – vie 18<br>2 h | Corregir los defectos asignados de imágenes, ubicación, mapa y evidencias hasta el viernes a las 12:00. | Módulos a su cargo |
| Video<br>sáb 19<br>0,5 h | Grabar el segmento del responsable. | — |

## Guillermo Javier Cevallos Herrera — Tester

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| G1<br>mar 1 – mié 2<br>2 h | `requirements-dev.txt` con coverage y Ruff en versiones exactas, y la configuración de Ruff. Medir la línea base de V1 (cobertura y hallazgos de Ruff) para compararla al final. **PR mié 2, 20:00.** | `codigo/requirements-dev.txt`; `codigo/pyproject.toml`; `docs/v2/pruebas/resultados.md` |
| G2<br>jue 3 – sáb 5<br>3 h | Ranking nacional (solo validados, empates) y ranking de la comunidad, con vista, plantilla, menú y pruebas (anulación y `assertNumQueries`). Usa `validacion_estado` de B1. **PR sáb 5, 20:00.** | `actividades/servicios.py`, `views.py`, `urls.py`, `tests_ranking.py`; `templates/actividades/ranking.html` |
| G3<br>dom 6 – mar 8<br>7 h | Casos de prueba: actualizar CP-01 a CP-10 y escribir CP-11 a CP-23 a partir del documento de historias (M0) y del alcance, con datos, pasos y resultado esperado. No necesita el código terminado. | `docs/v2/pruebas/resultados.md` |
| G4<br>mar 8 – jue 10<br>6 h | Insignias: funciones puras en `actividades/insignias.py`, sección en «Mi huerto» (`_insignias.html` con `include`) y en el ranking de la comunidad, y pruebas (cada insignia, sus límites y el efecto de una anulación). **PR jue 10, 20:00.** | `actividades/insignias.py`, `tests_insignias.py`; `templates/actividades/_insignias.html`; `ranking.html` |
| G5<br>vie 11 – dom 13<br>4 h | `crear_demo.py` V2: cuenta MSP, cinco huertos en cuatro provincias con coordenadas y los tres estados, actividades con foto, insignias, temas con respuesta automática, un reporte pendiente y una planta retirada. Contraseña tomada de `DEMO_PASSWORD`. `demo.md` con las cuentas, sin contraseñas. **PR dom 13, 12:00.** | `scripts/crear_demo.py`; `docs/v2/demo.md` |
| G6<br>lun 14 – mié 16<br>6 h | Publicar el lunes a las 09:00 el commit que se prueba. Ejecutar la suite completa con cobertura y Ruff, y los casos CP-02, CP-12, CP-18 y CP-20. Reunir los resultados de todos y asignar los defectos antes del miércoles 16 a las 22:00. | `docs/v2/pruebas/resultados.md` |
| G7<br>vie 18<br>2 h | Ejecutar de nuevo los casos afectados de 14:00 a 20:00, después del redespliegue. | `docs/v2/pruebas/resultados.md` |
| G8<br>sáb 19<br>2 h | Cerrar los resultados con las métricas finales frente a la línea base. Grabar el segmento de pruebas y ambiente de desarrollo. | `docs/v2/pruebas/resultados.md` |

## Casos de prueba y ejecutor

Todos los casos se ejecutan de nuevo. Nadie ejecuta un caso de su propio código.

| Caso | Comprobación | Ejecuta |
| --- | --- | --- |
| CP-01<br>HU-001, HU-002 | Lo de V1, más las tres aceptaciones y una cuenta de V1 redirigida a la pantalla de aceptación. | Doménica |
| CP-02<br>HU-003, HU-004 | Lo de V1, más la lista de provincias y que solo se eligen plantas activas. | Guillermo |
| CP-03<br>HU-005, HU-006 | Lo de V1, más que el catálogo muestra solo las plantas activas. | Juan |
| CP-04<br>HU-007 | Lo de V1, más la navegación por mes y año (de diciembre de 2026 a enero de 2027), los eventos de enero a marzo de 2027 y un mes fuera del período (abril de 2027). | Doménica |
| CP-05<br>HU-008, HU-010 | Sin cambios respecto de V1. | Matthew |
| CP-06<br>HU-008, HU-010 | Sin cambios respecto de V1. | Matthew |
| CP-07<br>HU-009, HU-010 | Lo de V1, más que el ranking y las insignias se recalculan al anular. | Bryan |
| CP-08<br>HU-011 | Sin cambios respecto de V1. | Bryan |
| CP-09<br>HU-012 | Sin cambios respecto de V1. | Fernando |
| CP-10<br>Todas | Recorrido completo en el despliegue con los tres perfiles e instalación limpia desde el README. | Juan |
| CP-11<br>HU-013, HU-014 | Cuenta MSP, panel, ficha sin datos personales y 403 para otros perfiles. | Fernando |
| CP-12<br>HU-015 | Validar y rechazar, revisión desactualizada, vuelta a pendiente e historial. | Guillermo |
| CP-13<br>HU-016, HU-017 | Ubicación por los tres medios, límites, sin JavaScript, y visibilidad y privacidad del mapa. | Bryan |
| CP-14<br>HU-018, RC-15 | Foro, imágenes válidas e inválidas, HTML escapado y respuesta automática con y sin planta. | Doménica |
| CP-15<br>HU-019 | Reportes y moderación del MSP. | Fernando |
| CP-16<br>HU-020, HU-021 | Rankings, las seis insignias y la página de fuentes. | Matthew |
| CP-17<br>RC-02 a RC-05, RC-13 | Mensajes, confirmaciones, Lighthouse ≥ 90, teclado y tres anchos de pantalla. | Juan |
| CP-18<br>RC-08 a RC-10 | `check --deploy`, HTTPS, cookies, cambio manual de identificadores entre perfiles, CSRF y autor y fecha. | Guillermo |
| CP-19<br>RC-06, RC-07, RC-16 | Verificación diaria del enlace, respaldo y restauración, y despliegue reproducible. | Juan |
| CP-20<br>RC-11, RC-12, RC-14 | Todas las pruebas, cobertura ≥ 80 %, Ruff, `assertNumQueries` y cuatro navegadores. | Guillermo |
| CP-21<br>HU-022 | Crear, editar, retirar y reactivar plantas, sus validaciones y 403 para otros perfiles. | Bryan |
| CP-22<br>HU-023 | Gemelo con distintas combinaciones de suelo, cerca, diseños y estados, más la descripción textual. | Fernando |
| CP-23<br>HU-024 | Foto de evidencia válida e inválida, visible en el historial y en la ficha MSP, sin cambiar los puntos. | Doménica |

## Ejecución y correcciones

- **Severidad:**
  - Alta: impide el recorrido, expone datos ajenos o altera puntos, estados o validación.
  - Media: una función falla pero hay una alternativa.
  - Baja: problema visual o de texto.

  Se corrigen todas las altas, las medias que alcancen y las bajas si el cambio es mínimo.
- **Registro:** cada defecto se anota en `resultados.md` con el caso, los pasos, lo observado, la severidad y el responsable. No se usa otra hoja.
- **Fechas:** las correcciones terminan el viernes 18 a las 12:00. Juan redespliega a las 14:00 y Guillermo ejecuta de nuevo los casos afectados hasta las 20:00. Un defecto alto que siga abierto se declara en el informe como limitación; no se inventa un aprobado.

## Video (sábado 19)

| Contenido | Graba | Duración |
| --- | --- | --- |
| Participante: registro con aceptaciones, «Mi huerto» con gemelo e insignias, actividad con foto, rankings y foro con respuesta automática | Doménica | 1 min 30 s |
| Responsable: configurar y ubicar el huerto, ver la validación y el mapa | Fernando | 1 min 15 s |
| MSP: panel, ficha, validar, catálogo y moderación | Bryan | 2 min |
| Documentación: alcance, historias y requisitos de calidad | Matthew | 1 min |
| Ambiente de desarrollo, pruebas, cobertura y Ruff | Guillermo | 1 min 15 s |
| Despliegue y README | Juan | 45 s |

Duración total: unos 7 minutos 45 segundos.

## Riesgos

| Riesgo | Respuesta |
| --- | --- |
| Una función no llega a su hito | Juan reasigna la función completa a quien tenga menos carga, no una parte. Las insignias son lo único que se puede recortar (H4). |
| El catálogo MSP es la función más grande | Se divide en dos PR (M3a el miércoles 9 y M3b el sábado 12) para integrar lo que esté listo. |
| La aplicación gratuita se desactiva al mes | Juan la renovó el 30 de noviembre y la renueva el 21 de diciembre y a mediados de enero. Si se desactiva, se reactiva con el mismo botón sin perder archivos ni base. |
| Conflictos de migraciones o plantillas | Reglas 3 y 4. |

## Respuesta a la retroalimentación de proceso de V1

| Recomendación | Cómo se aplica |
| --- | --- |
| Involucramiento equitativo | Los seis programan una función completa, ejecutan casos de otros y graban su parte del video. |
| Gestión del tiempo | Tareas de 1 a 3 días con PR y hora de entrega, hitos cada 2 o 3 días y una semana completa para pruebas y documentación. |
| Mejorar las pruebas | Casos escritos antes de terminar el código, una prueba automática por regla nueva, cobertura y Ruff medidos, casos de calidad y ejecutor distinto del autor. |
| Coordinación de formatos e integración | Una función por persona, cinco dependencias de orden publicadas, migraciones en orden fijo e integración por una sola persona. |

## Informe y uso de IA

El informe reúne lo que ya está en `docs/v2/` (alcance, arquitectura, plan, despliegue y resultados) y el documento de historias de usuario. Nadie redacta secciones aparte: cada persona solo envía su declaración de uso de IA (qué herramienta usó, para qué y cómo lo verificó) y una línea de aprendizaje.

Quien entrega código debe poder explicar qué recibe, qué valida, qué guarda y qué permiso exige, y haberlo ejecutado. La salida de una IA no sustituye las fuentes del dominio ni las pruebas.

## Condiciones para la entrega

- HU-001 a HU-024 implementadas y desplegadas, con todo V1 operativo.
- CP-01 a CP-23 ejecutados con resultados reales y sin defectos altos abiertos.
- Métricas de calidad registradas frente a la línea base.
- Repositorio con `codigo/`, `docs/v2/`, la etiqueta `v1.0` y el README.
- Enlace HTTPS con el escenario ficticio y una cuenta MSP de demostración.
- Video de 5 a 10 minutos.
- Informe `Proyecto-Version2-NovaAlexandria.pdf` con la declaración de IA, los aprendizajes, los enlaces a GitHub, al producto y al video, y las referencias.

## Referencias del curso

- Proyecto: consigna «Proyecto: Producto Completo Versión 2» y retroalimentación específica de la entrega V1, aula virtual de Calidad de Software, ISWD652, período 2026B.
- Retroalimentación general versión 1, proyecto «Huertos medicinales comunitarios».
- Dominio: Ministerio de Salud Pública del Ecuador, Lineamientos para la implementación de huertos medicinales en establecimientos del primer nivel de atención, 2017.
- Calidad: ISO/IEC 25010:2023.
