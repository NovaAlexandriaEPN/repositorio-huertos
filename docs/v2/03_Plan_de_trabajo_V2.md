# Plan de trabajo de la versión 2

Equipo de seis integrantes; código congelado el 10 de diciembre y entrega el 15 de diciembre

Documento 2.0 | 28 de noviembre de 2026

## Objetivo y dedicación estimada

El objetivo es terminar el producto V2 y desplegarlo el 10 de diciembre a las 23:59. Del 11 al 14 de diciembre se hacen la ejecución formal de todos los casos, las correcciones, la documentación, el video y el informe. La entrega es el martes 15 de diciembre de 2026; la hora se confirma con la profesora (J0).

El domingo 29 de noviembre no se planifica trabajo por las votaciones y los viajes. Entre semana las tareas son bloques de 2 a 3 horas. El esfuerzo grande se concentra en los fines de semana del 5–6 y del 12–13 de diciembre.

Las estimaciones sirven para detectar sobrecarga; no son cuotas ni un registro de horas. Cada persona conserva su rol y, además, programa y ejecuta casos de prueba.

| Integrante y rol | 28 nov – 10 dic | 11 – 15 dic | Total previsto |
| --- | --- | --- | --- |
| Juan, gestor | 21 h | 8 h | 29 h |
| Matthew, analista | 23 h | 5 h | 28 h |
| Doménica, diseñadora | 19 h | 8 h | 27 h |
| Bryan, programador 1 | 24 h | 5 h | 29 h |
| Fernando, programador 2 | 24 h | 5 h | 29 h |
| Guillermo, tester | 19 h | 10 h | 29 h |

El total orientativo es de 171 horas: unas 28,5 por persona en 16 días útiles, es decir, 1 h 47 min diarios en promedio. Los fines de semana pesan más que los días laborables. Si alguien no puede trabajar un día, avisa ese mismo día y Juan redistribuye antes del siguiente hito.

## Respuesta a la retroalimentación de proceso de V1

| Recomendación de la profesora | Cómo se aplica en V2 |
| --- | --- |
| Involucramiento equitativo en todas las actividades técnicas | Los seis programan una parte del producto y ejecutan casos de prueba. Nadie ejecuta los casos de su propio código. Los seis aparecen en el video. |
| Gestión del tiempo sin picos ni inactividad | Hay tareas de 2 a 3 h entre semana y hitos cada 2 o 3 días (H1 a H5). Los picos se limitan a los fines de semana del 5–6 y del 12–13. Un control de 20 minutos el miércoles 2 detecta retrasos a tiempo. |
| Mejorar el proceso de pruebas | Los casos se diseñan antes de terminar el código (hasta el 4 de diciembre). Cada regla nueva tiene una prueba automática. Se miden cobertura y Ruff, se automatiza la matriz de acceso y se añaden casos de calidad. Los defectos se clasifican por severidad y se vuelven a probar. |
| Coordinación oportuna de formatos e integración | Una reunión de contratos el 1 de diciembre fija funciones y variables de plantilla. Hay componentes de plantilla compartidos y un solo responsable de las migraciones de cada aplicación. El orden de integración es fijo y la plantilla del informe tiene secciones asignadas desde el 9 de diciembre. |

## Decisiones del 28 de noviembre

| ID | Decisión | Responsable |
| --- | --- | --- |
| D-01 | Nombre del producto. Se proponen hasta tres, se vota en la reunión y se registra en el alcance. | Juan y Doménica |
| D-02 | El código de V2 vive en `codigo/` y el de V1 queda en la etiqueta `v1.0` y su *release* de GitHub. La reorganización se hace el sábado 28 después de la reunión, antes de que alguien cree ramas de V2. | Juan |
| D-03 | Se despliega en PythonAnywhere (plan gratuito) con una cuenta del equipo. El acceso se comparte con Bryan para emergencias. | Juan |
| D-04 | Confirmar con la profesora la hora límite de entrega del martes 15. | Juan |

## Hitos e integración

| Hito y fecha | Entrega comprobable |
| --- | --- |
| H0<br>sáb 28 nov, 22:00 | Documentos V2 aprobados, nombre elegido, etiqueta `v1.0` creada y código movido a `codigo/` en `main`. |
| H1<br>mar 1 dic, 22:00 | Configuración por entorno, Pillow, perfil MSP, comando, migraciones de huerto (provincias, coordenadas, validación, revisiones), rankings y `resumen_para_supervision` integrados. Historias y requisitos de calidad cerrados. Herramientas de calidad y línea base listas. V1 desplegada con enlace funcionando. |
| H2<br>vie 4 dic, 22:00 | Panel y ficha MSP, ubicación en el configurador, foro de texto, página de fuentes y componentes de plantilla integrados. Casos CP-01 a CP-20 diseñados. Redespliegue. |
| H3<br>dom 6 dic, 22:00 | Revisión de huertos y vuelta a pendiente, mapa, aceptaciones, reportes y moderación integrados, y diseño final de las pantallas de H2. Redespliegue con respaldo. |
| H4<br>mié 9 dic, 22:00 | Imágenes del foro, matriz de acceso, escenario de demostración V2, refactorización con Ruff, accesibilidad y diseño final de las pantallas de H3. README y documentos técnicos actualizados. |
| H5<br>jue 10 dic, 23:59 | **Congelación del código.** Despliegue final con base nueva, catálogo, escenario ficticio y cuenta MSP. Después de H5 solo se corrigen defectos registrados. |
| H6<br>sáb 12 dic, 20:00 | Primera ejecución completa de CP-01 a CP-20, con defectos registrados y asignados. |
| H7<br>dom 13 dic | 12:00 fin de correcciones; 13:00 redespliegue; 16:00 casos afectados ejecutados de nuevo; 23:00 video publicado. |
| H8<br>lun 14 dic, 22:00 | Informe final en PDF con todos los enlaces comprobados. |
| H9<br>mar 15 dic | Entrega por la mañana, sin cambios de código. |

**Orden de integración en cada hito** (lo hace Juan): Bryan, después Fernando, Matthew, Guillermo, Juan y al final Doménica. Antes de integrar cada PR, Juan ejecuta `manage.py test`. Si una PR rompe las pruebas, vuelve a su autor y se integra la siguiente.

## Propiedad de archivos

Cada aplicación tiene un solo responsable de sus modelos y migraciones. Quien necesite cambiar un modelo ajeno lo pide a ese responsable o lo acuerda por escrito antes. Los cambios sobre una misma aplicación se integran en orden y nunca en paralelo.

| Archivo o carpeta | Coordina | Contribuciones acordadas |
| --- | --- | --- |
| `codigo/huertos/` (configuración); `requirements.txt` | Bryan | Guillermo: `requirements-dev.txt`, `pyproject.toml` y `huertos/tests.py`. Fernando: ruta de `MEDIA` en desarrollo. |
| `codigo/cuentas/` | Bryan | Matthew: textos legales en `aviso.py`, campos y migración de aceptaciones (después de H1), `middleware.py` y pantalla de aceptación. |
| `codigo/catalogo/` | Matthew | Juan: `fuentes_del_producto()`, vista y ruta de fuentes. |
| `codigo/comunidades/` | Bryan | Fernando: `ubicacion.py` y los campos de coordenadas del formulario del configurador. |
| `codigo/actividades/` | Fernando | Bryan solo consume `resumen_para_supervision`. |
| `codigo/supervision/` | Bryan | — |
| `codigo/mapa/` | Fernando | — |
| `codigo/foro/` | Matthew | Guillermo: `moderacion.py` y sus vistas. Fernando: `imagenes.py` y su uso en los formularios. Los modelos los crea solo Matthew (también `Reporte` y los campos de imagen). |
| `codigo/templates/`; `codigo/static/` (salvo `js/` y `vendor/leaflet/`) | Doménica | Cada programador entrega una plantilla mínima funcional con su vista, que usa los componentes compartidos. Doménica la lleva al diseño final después de integrada. |
| `codigo/static/js/`; `codigo/static/vendor/leaflet/` | Fernando | Doménica revisa la apariencia del mapa y la leyenda. |
| `codigo/scripts/crear_demo.py`; `docs/v2/demo.md` | Guillermo | Juan usa el guion del video. |
| `docs/v2/pruebas/` | Guillermo | Cada ejecutor registra sus resultados. Doménica añade las mediciones de Lighthouse en `calidad.md`. |
| `README.md`; `docs/v2/despliegue.md`; informe | Juan | Cada integrante entrega su sección del informe y su declaración de uso de IA antes del domingo 13 a las 22:00. |
| `docs/v2/01_Alcance...` | Matthew | — |
| `docs/v2/02_Arquitectura...` | Bryan | Fernando (mapa, imágenes, rankings), Matthew (foro) y Guillermo (pruebas). |
| `docs/v2/03_Plan...` | Juan | — |

## Contratos del martes 1 de diciembre (20:00, 30 minutos)

Los dirige Juan y se anotan como comentario en la PR de H1. Son estos acuerdos, firmas y nombres de variables:

- **Bryan y Fernando:** `resumen_para_supervision(huerto)` devuelve el mismo diccionario que `obtener_resumen_huerto`, sin los datos del usuario actual. `validar_coordenadas(latitud, longitud)` lanza `ValidationError` con las claves `latitud` y `longitud`. Nombres exactos de los campos `latitud`, `longitud`, `validacion_estado` y `configuracion_actualizada`.
- **Matthew, Guillermo y Fernando:** modelos del foro con sus campos y opciones de motivo de reporte, firma de `procesar_imagen(archivo) -> ContentFile` y nombres de los formularios `TemaForm` y `RespuestaForm`.
- **Doménica con todos:** variables de contexto de cada pantalla nueva y uso de los componentes `estado_validacion`, `publicacion`, `paginacion` y `confirmacion`.
- **Matthew y Bryan:** nombres de los campos de aceptación en `Usuario`, y que la migración de Matthew se crea después de integrar H1.

## Calendario por día

Las tareas indicadas se detallan en la sección de cada integrante.

| Fecha | Juan | Matthew | Doménica | Bryan | Fernando | Guillermo |
| --- | --- | --- | --- | --- | --- | --- |
| sáb 28 nov | J0 reunión y decisiones; J1 reorganización a `codigo/` | Reunión | Reunión; D1 nombre | Reunión | Reunión | Reunión |
| dom 29 nov | — | — | — | — | — | — |
| lun 30 nov | J2 PythonAnywhere | M1 historias y RC | D1 identidad | B1 configuración y perfil MSP | F1 rankings | G1 herramientas |
| mar 1 dic | J2 V1 desplegada; J3 contratos 20:00; integra H1 22:00 | M1 textos legales | D1 bocetos; contratos | B1 migraciones; PR 18:00 | F1 resumen para MSP; PR 18:00 | G1 línea base; PR 18:00 |
| mié 2 dic | J4 control 21:00; J5 fuentes | M2a modelos del foro; PR 20:00 | D2 base y menú | B2 panel MSP | F2 `validar_coordenadas` | G2 CP-01 a CP-10 |
| jue 3 dic | J5 fuentes | M2b servicios del foro | D2 componentes | B2 ficha MSP | F2 Leaflet en el configurador | G2 CP-11 a CP-16 |
| vie 4 dic | J5 PR 18:00; J6 integra H2 22:00 | M2b PR 20:00 | D2 PR 18:00 | B2 PR 20:00 | F2 PR 20:00 | G2 CP-17 a CP-20 |
| sáb 5 dic | Revisa PR y apoya | M3 aceptaciones | D3 diseño de H2 | B3 revisar huerto | F3 servicio del mapa | G3 reportes |
| dom 6 dic | J7 integra H3 18:00–22:00 | M3 PR 17:00 | D3 PR 17:00 | B3 vuelta a pendiente; PR 17:00 | F3 `mapa.js`; PR 17:00 | G3 moderación; PR 17:00 |
| lun 7 dic | J8 README | M4 refactorización | D4 diseño de H3 | B4 correcciones | F4 `imagenes.py` | G4 matriz de acceso |
| mar 8 dic | J8 despliegue.md | M4 luna 2027 | D4 Lighthouse | B4 `check --deploy` | F4 imágenes en el foro | G4 `crear_demo.py` |
| mié 9 dic | J8 plantilla del informe; integra H4 22:00 | M4 alcance y requisitos | D4 responsive; PR 18:00 | B4 arquitectura; PR 18:00 | F4 PR 20:00 | G4 `demo.md`; PR 18:00 |
| jue 10 dic | J9 congelación y despliegue final | Corrige lo asignado | Corrige lo asignado | Corrige lo asignado | Corrige lo asignado | G4 prueba de humo con Juan |
| vie 11 dic | J10 CP-09; verificación diaria | M5 CP-03, CP-04 | D5 CP-01 | B5 CP-07 | F5 CP-11 | G5 publica el commit 18:00; CP-02 |
| sáb 12 dic | J10 CP-10 | M5 CP-06, CP-16 | D5 CP-14, CP-17 | B5 CP-08, CP-13 | F5 CP-15 | G5 CP-05, CP-12, CP-18, CP-20 |
| dom 13 dic | J10 redespliegue 13:00; CP-19; graba | Graba | D6 graba y edita 19:00–23:00 | Corrige ≤ 12:00; graba | Corrige ≤ 12:00; graba | G5 casos afectados 13:00–16:00; graba |
| lun 14 dic | J11 informe y PDF | M6 revisa su sección | D7 sección de diseño | B6 revisa su sección | F6 revisa su sección | G6 sección de pruebas |
| mar 15 dic | J12 entrega | — | — | — | — | — |

## Juan Camilo Chugá Rosero

Gestor del proyecto. Coordina, integra, despliega y cierra el informe. Además programa la página de fuentes y ejecuta los casos de recorrido y disponibilidad.

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| J0<br>sáb 28 nov<br>1,5 h | Reunión virtual de 30 minutos: aprobar los tres documentos V2, decidir D-01 a D-04 y repartir. Escribir a la profesora para confirmar la hora de entrega. Crear la etiqueta `v1.0` y el *release* sobre el último commit de V1. | `docs/v2/` |
| J1<br>sáb 28 nov, después de la reunión<br>1 h | Reorganización: mover con `git mv` el proyecto Django a `codigo/`, ajustar `.gitignore` (añadir `media/`) y las rutas del README. PR integrada el mismo día. Avisar al grupo que las ramas de V2 se crean desde ese `main`. | `codigo/`; `.gitignore`; `README.md` |
| J2<br>lun 30 nov – mar 1 dic<br>4 h | Crear la cuenta del equipo en PythonAnywhere y clonar el repositorio. Crear el entorno virtual con Python 3.13 (si no existe, la versión más cercana, anotada). Configurar el archivo WSGI con las variables, los mapeos `/static/` y `/media/` y *Force HTTPS*. Ejecutar `migrate` y `cargar_catalogo` y comprobar en un celular. Escribir los pasos, el redespliegue y el respaldo. **Enlace al grupo el martes 1 antes de las 22:00.** | `docs/v2/despliegue.md` |
| J3<br>mar 1 dic, 20:00 y 22:00<br>1 h | Dirigir la reunión de contratos y anotarlos. Integrar H1 en orden: Bryan B1, Fernando F1 y Guillermo G1. Ejecutar las pruebas. | PR de H1 |
| J4<br>mié 2 dic, 21:00<br>0,5 h | Control de 20 minutos: cada persona dice qué terminó, qué falta para H2 y qué la bloquea. Redistribuir si alguien va atrasado. | Este plan (estado de las tareas) |
| J5<br>mié 2 – vie 4 dic<br>3 h | Página de fuentes: `fuentes_del_producto()` agrupada por sección, vista, ruta, plantilla mínima y pruebas (todas las fichas y guías aparecen y los enlaces existen). Coordinar con Matthew, responsable de `catalogo`. PR el viernes 4 a las 18:00. | `catalogo/servicios.py`; `catalogo/views.py`; `catalogo/urls.py`; `catalogo/tests.py`; `templates/catalogo/fuentes.html` |
| J6<br>vie 4 dic, 22:00<br>1 h | Integrar H2 en orden: B2, F2, M2b, J5 y D2. Ejecutar las pruebas y redesplegar con respaldo previo. | PR de H2; servidor |
| J7<br>dom 6 dic, 18:00–22:00<br>3 h | Integrar H3 en orden: B3, F3, M3, G3 y D3. Resolver conflictos con cada autor, ejecutar las pruebas, respaldar, redesplegar y hacer la prueba de humo. | PR de H3; servidor |
| J8<br>lun 7 – mié 9 dic<br>4 h | README V2 para desarrolladores: estructura `codigo/`, instalación, herramientas de desarrollo, cuenta MSP, escenario de demostración, pruebas, calidad, despliegue y reglas de Git. Completar `despliegue.md`. Preparar el informe en la plantilla de Word con secciones asignadas. Integrar H4 el miércoles 9 a las 22:00. | `README.md`; `docs/v2/despliegue.md`; informe |
| J9<br>jue 10 dic<br>2 h | Congelación a las 23:59. Despliegue final con base nueva: `migrate`, `cargar_catalogo`, `crear_cuenta_msp` y `crear_demo.py` con `DEMO_PASSWORD`. Respaldo y prueba de humo con Guillermo. Comunicar el commit desplegado. | Servidor; `docs/v2/despliegue.md` |
| J10<br>vie 11 – dom 13 dic<br>3,5 h | Ejecutar CP-09 y CP-10: recorrido completo en el despliegue e instalación limpia desde el README en otro computador. Ejecutar CP-19: verificación diaria del enlace del 11 al 15, más un respaldo y una restauración. Redesplegar las correcciones el domingo 13 a las 13:00 y grabar el segmento de despliegue del video. | `docs/v2/pruebas/resultados.md` |
| J11<br>lun 14 dic<br>4 h | Consolidar el informe: secciones, declaración de uso de IA (por herramienta y para qué), resumen de aprendizajes, enlaces a GitHub, al producto y al video, y referencias. Exportar `Proyecto-Version2-NovaAlexandria.pdf` y abrir los tres enlaces en una ventana privada. | `docs/v2/Proyecto-Version2-NovaAlexandria.pdf` |
| J12<br>mar 15 dic<br>0,5 h | Verificar el enlace del producto y subir el PDF al aula virtual por la mañana. Pulsar *Run until 1 month from today* en la pestaña **Web** para que el producto siga activo hasta mediados de enero. Repetirlo a inicios de enero si la evaluación sigue abierta. | Aula virtual; PythonAnywhere |

## Matthew Vladimir Redín Espinel

Analista. Cierra los requisitos y los textos legales, programa el foro de texto y las aceptaciones, y mantiene el alcance.

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| M1<br>lun 30 nov – mar 1 dic<br>4 h | Revisar con el equipo HU-001, HU-004, HU-013 a HU-021 y RC-01 a RC-16, y ajustar los criterios del alcance. Redactar los textos de términos y condiciones 1.0, aviso de datos 2.0 y reglas del foro 1.0, con su versión. | `docs/v2/01_Alcance_V2_Huertos_Medicinales.md`; `cuentas/aviso.py` |
| M2a<br>mié 2 dic<br>2 h | Crear la aplicación `foro` con todos sus modelos: `Publicacion` abstracto, `Tema`, `Respuesta` y `Reporte`, incluidos los campos de imagen y moderación y las restricciones. Migración 0001. **PR el miércoles 2 a las 20:00**, que es el contrato para Guillermo y Fernando. | `foro/models.py`; `foro/migrations/`; `foro/apps.py`; `huertos/settings.py` (registrar la aplicación) |
| M2b<br>jue 3 – vie 4 dic<br>7 h | Foro de texto: `TemaForm` y `RespuestaForm` con longitudes. Servicios `crear_tema`, `responder`, `listar_temas` (20 por página, orden por última actividad visible) y `obtener_tema` (reglas de lo oculto). Vistas, rutas, plantillas mínimas con los componentes, aviso médico y pruebas, incluidas HTML escapado y `assertNumQueries`. PR el viernes 4 a las 20:00. | `foro/forms.py`; `foro/servicios.py`; `foro/views.py`; `foro/urls.py`; `foro/tests.py`; `templates/foro/lista.html`, `tema.html`, `nuevo_tema.html` |
| M3<br>sáb 5 – dom 6 dic<br>5 h | Aceptaciones: campos y migración en `Usuario`, tres casillas en `RegistroForm`, servicio de guardado y de consulta de pendientes, `AceptacionesPendientesMiddleware`, pantalla de aceptación y textos en el perfil. Pruebas: registro sin cada casilla, cuenta de V1 redirigida y rutas permitidas. PR el domingo 6 a las 17:00. | `cuentas/models.py`; `cuentas/migrations/`; `cuentas/forms.py`; `cuentas/servicios.py`; `cuentas/middleware.py`; `cuentas/views.py`; `cuentas/urls.py`; `cuentas/tests.py`; `huertos/settings.py` |
| M4<br>lun 7 – mié 9 dic<br>5 h | Refactorizar `catalogo` y `foro` con Ruff y docstrings. Añadir los eventos lunares de enero a marzo de 2027 verificados en USNO. Actualizar el alcance con lo realmente implementado. Escribir la sección de requisitos del informe: historias, priorización ISO 25010 y requisitos RC. | `catalogo/`; `foro/`; `catalogo/datos/luna.py`; `docs/v2/01_Alcance_V2_Huertos_Medicinales.md`; informe |
| M5<br>vie 11 – dom 13 dic<br>4 h | Ejecutar CP-03, CP-04, CP-06 y CP-16. Corregir el contenido del catálogo si hace falta. Grabar el segmento de documentación del video el domingo 13. | `docs/v2/pruebas/resultados.md` |
| M6<br>lun 14 dic<br>1 h | Revisar su sección del informe y entregar su declaración de uso de IA (desde el domingo 13 a las 22:00). | Informe |

## Doménica Anabell Astudillo Ayala

Diseñadora. Se encarga de la identidad, los bocetos, los componentes y el diseño final de todas las pantallas nuevas, la accesibilidad, las capturas y la edición del video.

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| D1<br>sáb 28 nov – mar 1 dic<br>4 h | Con Juan, proponer nombres (D-01). Logotipo sencillo en SVG y favicon. Bocetos de panel MSP, ficha, mapa con leyenda y lista, lista y tema del foro, y rankings. Presentar las variables de plantilla en la reunión de contratos. | `docs/v2/diseno/`; `static/img/marca/` |
| D2<br>mié 2 – vie 4 dic<br>4 h | `base.html` con el nombre y el menú por perfil (también MSP). Componentes `estado_validacion`, `publicacion` (con imagen y texto alternativo), `paginacion` y `confirmacion`. Estilos de etiquetas de estado, tarjetas del foro y tablas de ranking. PR el viernes 4 a las 18:00, antes de que los programadores integren sus plantillas mínimas. | `templates/base.html`; `templates/componentes/`; `static/css/estilos.css` |
| D3<br>sáb 5 – dom 6 dic<br>5 h | Diseño final de las pantallas integradas en H1 y H2: panel y ficha MSP, bloque de ubicación del configurador (mapa, campos numéricos, botón y aviso de vuelta a pendiente), lista, tema y nuevo tema del foro, fuentes y rankings. PR el domingo 6 a las 17:00. | `templates/supervision/`; `templates/comunidades/configurar_huerto.html`; `templates/foro/`; `templates/catalogo/fuentes.html`; `templates/actividades/ranking.html` |
| D4<br>lun 7 – mié 9 dic<br>6 h | Diseño final de las pantallas de H3: revisión del huerto, mapa, reportes y moderación, aceptación, registro con tres casillas, estado en Mi huerto, y 403, 404 y 500. Medir Lighthouse en las ocho pantallas de RC-05 y corregir contraste, etiquetas, foco y texto alternativo. Revisar a 360, 768 y 1366 píxeles. Con Fernando, ajustar el campo de imagen y su descripción. PR el miércoles 9 a las 18:00. | `templates/`; `static/css/estilos.css`; `docs/v2/pruebas/calidad.md` |
| D5<br>vie 11 – sáb 12 dic<br>4 h | Ejecutar CP-01, CP-14 y CP-17 (con celular). Tomar las capturas finales para el diseño y el informe. | `docs/v2/pruebas/resultados.md`; `docs/v2/diseno/` |
| D6<br>dom 13 dic<br>3 h | Grabar el segmento del perfil participante. Recibir los segmentos de los demás hasta las 19:00, editar el video de 5 a 10 minutos, publicarlo como no listado y enviar el enlace a Juan antes de las 23:00. | Video |
| D7<br>lun 14 dic<br>1 h | Escribir la sección de diseño del informe y entregar su declaración de uso de IA. | Informe; `docs/v2/diseno/` |

## Bryan Steeven Ayala Pabón

Programador 1. Se encarga de la configuración de producción, el perfil MSP, el modelo del huerto y toda la supervisión.

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| B1<br>lun 30 nov – mar 1 dic<br>7 h | Configuración por entorno: variables `DJANGO_DEBUG`, `DJANGO_CSRF_TRUSTED_ORIGINS` y `DJANGO_SSL_REDIRECT`, cookies `Secure`, HSTS, `STATIC_ROOT`, `MEDIA_ROOT` y `MEDIA_URL`; comprobar con Juan si PythonAnywhere envía `X-Forwarded-Proto`. Añadir Pillow a `requirements.txt`. En `cuentas`: campo `es_msp`, `permisos.py` y el comando `crear_cuenta_msp`. En `comunidades`: `provincias.py`, campos nuevos de `Huerto`, modelo `RevisionHuerto`, restricciones y una sola migración. Bloquear al MSP para crear o unirse a comunidades y enviarlo al panel al entrar. Pruebas. **PR el martes 1 a las 18:00.** | `huertos/settings.py`; `huertos/views.py`; `requirements.txt`; `cuentas/models.py`; `cuentas/migrations/`; `cuentas/permisos.py`; `cuentas/management/commands/crear_cuenta_msp.py`; `comunidades/models.py`; `comunidades/provincias.py`; `comunidades/migrations/`; `comunidades/servicios.py`; `cuentas/tests.py`; `comunidades/tests.py` |
| B2<br>mié 2 – vie 4 dic<br>7 h | Aplicación `supervision`: panel con filtros por provincia y estado, 20 por página y `select_related` (con prueba `assertNumQueries`), y ficha de solo lectura que usa `resumen_para_supervision`. `msp_requerido` en todas las vistas, plantillas mínimas y pruebas (otros perfiles reciben 403 y la ficha no contiene nacimiento, género ni talentos). PR el viernes 4 a las 20:00. | `supervision/`; `templates/supervision/panel.html`, `ficha_huerto.html`; `huertos/urls.py`; `huertos/settings.py` (registrar la aplicación) |
| B3<br>sáb 5 – dom 6 dic<br>6 h | `revisar_huerto` con confirmación, motivo, `configuracion_vista` y `registrar_revision`. Vuelta a pendiente en `configurar_huerto` comparando los campos. Estado y motivo en Mi huerto y aviso en el configurador. Manejadores 403, 404 y 500. Pruebas: rechazo sin motivo, revisión desactualizada, guardar sin cambios, cambio real e historial. PR el domingo 6 a las 17:00. | `supervision/`; `comunidades/servicios.py`; `comunidades/views.py`; `comunidades/tests.py`; `templates/supervision/revisar.html`; `huertos/urls.py` |
| B4<br>lun 7 – mié 9 dic<br>4 h | Corregir lo que falle en la integración de H3. Refactorizar `cuentas`, `comunidades` y `supervision` con Ruff y docstrings. Ejecutar con Juan `check --deploy` en el servidor y justificar las advertencias que queden. Actualizar la arquitectura: módulos, modelos, permisos, configuración y despliegue. PR el miércoles 9 a las 18:00. | `cuentas/`; `comunidades/`; `supervision/`; `docs/v2/02_Arquitectura_V2_Django.md`; `docs/v2/despliegue.md` |
| B5<br>vie 11 – dom 13 dic<br>4 h | Ejecutar CP-07, CP-08 y CP-13. Corregir los defectos asignados en cuentas, comunidades y supervisión hasta el domingo 13 a las 12:00. Grabar el segmento del perfil MSP. | `docs/v2/pruebas/resultados.md`; módulos a su cargo |
| B6<br>lun 14 dic<br>1 h | Revisar su sección del informe (arquitectura y supervisión) y entregar su declaración de uso de IA. | Informe |

## Fernando Alonso Carrera Zambrano

Programador 2. Se encarga de los rankings, la ubicación, el mapa y las imágenes del foro.

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| F1<br>lun 30 nov – mar 1 dic<br>4 h | `ranking_nacional()` (solo huertos validados, `annotate(Sum)`, empates con posición compartida) y `ranking_de_comunidad(usuario)`, con vista, ruta, plantilla mínima y pruebas (empates, anulación y `assertNumQueries`). `resumen_para_supervision(huerto)` reutilizando el cálculo actual. **PR el martes 1 a las 18:00.** | `actividades/servicios.py`; `actividades/views.py`; `actividades/urls.py`; `actividades/tests.py`; `templates/actividades/ranking.html` |
| F2<br>mié 2 – vie 4 dic<br>6 h | `validar_coordenadas` y sus pruebas de límites. Campos de latitud y longitud en el formulario del configurador, coordinados con Bryan. Leaflet 1.9.4 local. `ubicacion.js` con clic, «Usar mi ubicación», mensajes de error y copia a los campos. Comprobar que el formulario funciona sin JavaScript. PR el viernes 4 a las 20:00. | `comunidades/ubicacion.py`; `comunidades/forms.py`; `comunidades/tests.py`; `static/vendor/leaflet/`; `static/js/ubicacion.js` |
| F3<br>sáb 5 – dom 6 dic<br>7 h | Aplicación `mapa`: `huertos_para_mapa(usuario)` con visibilidad por perfil, redondeo y sin dirección ni contacto. Vista con `json_script`, `mapa.js` (marcadores, color y texto por estado, leyenda), lista accesible en la plantilla mínima y pruebas: el HTML de un participante no contiene dirección, contacto ni coordenadas exactas ajenas, y `assertNumQueries`. PR el domingo 6 a las 17:00. | `mapa/`; `static/js/mapa.js`; `templates/mapa/mapa.html`; `huertos/urls.py`; `huertos/settings.py` (registrar la aplicación) |
| F4<br>lun 7 – mié 9 dic<br>7 h | `procesar_imagen` (2 MB, tipo real, 4000 px, reducción a 1600, orientación, sin metadatos y nombre `uuid4`). Uso en `TemaForm` y `RespuestaForm`, con descripción obligatoria. Servir `MEDIA` en desarrollo. Pruebas con imágenes generadas: válidas, demasiado grandes, archivo falso renombrado y comprobación de que se quitan los metadatos. Refactorizar `actividades` y `mapa` con Ruff. Escribir en la arquitectura las secciones del mapa, las imágenes y los rankings. **PR el miércoles 9 a las 20:00. Si no está integrado a las 22:00, las imágenes quedan fuera de V2 y se declara.** | `foro/imagenes.py`; `foro/forms.py`; `foro/tests.py`; `huertos/urls.py`; `actividades/`; `mapa/`; `docs/v2/02_Arquitectura_V2_Django.md` |
| F5<br>vie 11 – dom 13 dic<br>4 h | Ejecutar CP-11 y CP-15. Corregir los defectos asignados en actividades, mapa e imágenes hasta el domingo 13 a las 12:00. Grabar el segmento del perfil responsable (incluye ubicar el huerto y ver la validación). | `docs/v2/pruebas/resultados.md`; módulos a su cargo |
| F6<br>lun 14 dic<br>1 h | Revisar su sección del informe y entregar su declaración de uso de IA. | Informe |

## Guillermo Javier Cevallos Herrera

Tester. Se encarga de las herramientas de calidad, el diseño y la coordinación de los veinte casos, la moderación del foro, la matriz de acceso y el escenario de demostración.

| Tarea y fecha | Producto | Archivos |
| --- | --- | --- |
| G1<br>lun 30 nov – mar 1 dic<br>3 h | `requirements-dev.txt` con coverage y Ruff en versiones exactas, y la configuración de Ruff. Medir la línea base de V1 (cobertura y hallazgos de Ruff por módulo) y registrarla para compararla al final. PR el martes 1 a las 18:00. | `codigo/requirements-dev.txt`; `codigo/pyproject.toml`; `docs/v2/pruebas/calidad.md` |
| G2<br>mié 2 – vie 4 dic<br>6 h | Actualizar CP-01 a CP-10 para V2 (aceptaciones, provincias, recorrido en el despliegue) y redactar CP-11 a CP-20 con datos, pasos y resultado esperado, sin resultados. Revisar los criterios con el autor de cada función. Terminar el viernes 4. | `docs/v2/pruebas/resultados.md` |
| G3<br>sáb 5 – dom 6 dic<br>5 h | Sobre el foro de H2: `reportar` (uno por cuenta y publicación), `reportes_pendientes`, `ocultar`, `restaurar` y `descartar_reportes` con confirmación, motivo, autor y fecha. Vistas y rutas solo para MSP, plantillas mínimas y pruebas (reporte repetido, otros perfiles reciben 403, publicación oculta visible solo para el MSP y su autor). PR el domingo 6 a las 17:00. | `foro/moderacion.py`; `foro/forms.py`; `foro/views.py`; `foro/urls.py`; `foro/tests.py`; `templates/foro/reportar.html`, `reportes.html`, `moderar.html` |
| G4<br>lun 7 – jue 10 dic<br>5 h | `huertos/tests.py` con la matriz de acceso de los cuatro perfiles sobre todas las rutas. `crear_demo.py` V2: una cuenta MSP, cinco huertos en cuatro provincias con coordenadas y los tres estados, temas, respuestas, una imagen generada y un reporte pendiente, con la contraseña tomada de `DEMO_PASSWORD`. Actualizar `demo.md` con las cuentas (sin contraseñas) y el recorrido del video. PR el miércoles 9 a las 18:00. Prueba de humo con Juan el jueves 10. | `huertos/tests.py`; `scripts/crear_demo.py`; `docs/v2/demo.md` |
| G5<br>vie 11 – dom 13 dic<br>8 h | Publicar el viernes 11 a las 18:00 el commit que se prueba. Ejecutar CP-02, CP-05, CP-12, CP-18 y CP-20 (pruebas completas, cobertura y Ruff sobre el commit congelado, navegadores). Reunir los resultados de todos, clasificar los defectos por severidad y asignarlos antes del sábado 12 a las 20:00. Ejecutar de nuevo los casos afectados el domingo 13 de 13:00 a 16:00. Grabar el segmento del ambiente de desarrollo y pruebas. | `docs/v2/pruebas/resultados.md`; `docs/v2/pruebas/calidad.md` |
| G6<br>lun 14 dic<br>2 h | Escribir la sección de pruebas del informe: tabla de resultados, métricas de calidad frente a la línea base y defectos con su estado. Entregar su declaración de uso de IA. | Informe |

## Casos de prueba y ejecutor

La consigna pide ejecutar de nuevo todos los casos. CP-01 a CP-10 se conservan, actualizados para V2. CP-11 a CP-16 son funcionales nuevos y CP-17 a CP-20 son de calidad. Ningún integrante ejecuta un caso de código que escribió; quien lo programó corrige y reproduce cuando hace falta.

| Caso e historias o requisitos | Comprobación | Ejecuta |
| --- | --- | --- |
| CP-01<br>HU-001, HU-002 | Lo de V1, más las tres casillas (falta cada una), versiones y fechas guardadas, cuenta de V1 redirigida a la aceptación y textos en el perfil. | Doménica |
| CP-02<br>HU-003, HU-004 | Lo de V1, más la provincia de la lista y la provincia manipulada en el formulario rechazada. | Guillermo |
| CP-03<br>HU-005, HU-006 | Sin cambios respecto de V1. | Matthew |
| CP-04<br>HU-007 | Lo de V1, más los eventos de enero a marzo de 2027. | Matthew |
| CP-05<br>HU-008, HU-010 | Sin cambios respecto de V1. | Guillermo |
| CP-06<br>HU-008, HU-010 | Sin cambios respecto de V1. | Matthew |
| CP-07<br>HU-009, HU-010 | Lo de V1, más el ranking actualizado tras anular. | Bryan |
| CP-08<br>HU-011 | Sin cambios respecto de V1. | Bryan |
| CP-09<br>HU-012 | Sin cambios respecto de V1. | Juan |
| CP-10<br>Todas | Recorrido completo en el despliegue con los tres perfiles, más la instalación limpia desde el README en otro equipo, el reinicio y la persistencia. | Juan |
| CP-11<br>HU-013, HU-014 | Cuenta MSP solo por comando, sin comunidad ni actividades. Panel con filtros y paginación. Ficha sin nacimiento, género ni talentos. 403 para otros perfiles. | Fernando |
| CP-12<br>HU-015, HU-004 | Validar y rechazar con confirmación y motivo. Revisión desactualizada rechazada. Vuelta a pendiente con cambio real y no al guardar sin cambios. Historial con autor y fecha. El responsable ve el estado. | Guillermo |
| CP-13<br>HU-016, HU-017 | Ubicación por clic, por «Usar mi ubicación» y manual. Fuera del Ecuador y una sola coordenada rechazadas. Funciona sin JavaScript. El mapa muestra a cada perfil lo que le corresponde, con coordenadas ajenas redondeadas, sin dirección ni contacto, con lista equivalente y estados con texto. | Bryan |
| CP-14<br>HU-018, RC-15 | Longitudes, HTML escapado y paginación. Imagen válida, mayor de 2 MB, mayor de 4000 px y archivo falso. Metadatos eliminados. Descripción obligatoria. Aviso médico visible. | Doménica |
| CP-15<br>HU-019, RC-15 | Reporte único con motivo. Ocultar, restaurar y descartar por el MSP con confirmación. Vista de lo oculto para otros, para el autor y para el MSP. 403 para otros perfiles. | Fernando |
| CP-16<br>HU-020, HU-021 | Ranking nacional solo con huertos validados, empates y sin nombres ajenos. Ranking interno. Página de fuentes completa con enlaces válidos. | Matthew |
| CP-17<br>RC-02 a RC-05, RC-13 | Mensajes de error y confirmaciones. Lighthouse ≥ 90 en ocho pantallas. Recorrido con teclado. Pantallas a 360, 768 y 1366 píxeles en el celular y el computador. | Doménica |
| CP-18<br>RC-08 a RC-10 | `check --deploy`, HTTPS, cookies `Secure`, ausencia de trazas con DEBUG desactivado, cambio manual de identificadores entre comunidades y perfiles, CSRF y autor y fecha en las acciones del MSP. | Guillermo |
| CP-19<br>RC-06, RC-07, RC-16 | Verificación diaria del enlace del 11 al 15. Respaldo y restauración de la base. Despliegue reproducible desde `despliegue.md`. | Juan |
| CP-20<br>RC-11, RC-12, RC-14 | Todas las pruebas pasan. Cobertura ≥ 80 %. Ruff sin errores. `assertNumQueries` en verde. Chrome, Firefox, Edge y un navegador de celular. | Guillermo |

## Ejecución y correcciones (11 a 14 de diciembre)

- **Severidad:**
  - Alta: impide el recorrido, expone datos ajenos o altera puntos, estados o validación.
  - Media: una función falla pero hay una alternativa.
  - Baja: problema visual o de texto.

  Se corrigen todas las altas y las medias que alcancen. Las bajas se corrigen si el cambio es mínimo; si no, se declaran.
- **Registro de un defecto:** caso, pasos para reproducirlo, resultado observado, captura cuando ayuda, severidad y responsable. Se anota en `resultados.md`, no en otra hoja.
- **Fin de correcciones:** el domingo 13 a las 12:00. Juan redespliega a las 13:00 y Guillermo ejecuta de nuevo los casos afectados hasta las 16:00. Un defecto alto que siga abierto a las 16:00 se declara en el informe como limitación; no se inventa un aprobado.
- **Lunes 14:** no se cambia código, salvo un defecto alto nuevo aprobado por Juan y Guillermo, que exige un redespliegue con respaldo.

## Video (domingo 13 de diciembre)

La duración total es de 5 a 10 minutos. Cada persona graba su segmento sobre el despliegue con el escenario ficticio y lo envía a Doménica antes de las 19:00.

| Parte | Contenido | Graba | Duración |
| --- | --- | --- | --- |
| 1 | Registro con las tres aceptaciones, Mi huerto, actividades, rankings y foro con imagen y reporte (perfil participante) | Doménica | 1 min 30 s |
| 1 | Configurar y ubicar el huerto, ver la validación, anular y nombrar maestro (perfil responsable) | Fernando | 1 min 30 s |
| 1 | Panel, ficha, validar y rechazar, mapa completo y moderación (perfil MSP) | Bryan | 1 min 30 s |
| 2 | Alcance, historias, priorización ISO 25010 y requisitos de calidad | Matthew | 1 min 15 s |
| 2 | Repositorio, ramas, estructura `codigo/`, pruebas automáticas, cobertura, Ruff y resultados | Guillermo | 1 min 30 s |
| 2 | Despliegue, respaldo y README | Juan | 1 min |

## Reglas de trabajo

- **Ramas:** cada integrante trabaja en su rama personal, como en V1, y abre una PR por tarea. Las ramas se crean desde `main` después de H0.
- **Revisión cruzada:** cada PR la revisa brevemente una persona distinta de su autor: Bryan y Fernando entre sí, Matthew y Guillermo entre sí, las plantillas de Doménica el autor de la vista, y las PR de Juan Matthew. Juan integra.
- **Contenido de cada PR:** dice qué funciona, qué falta y cómo comprobarlo, y pasa `manage.py test` y Ruff sobre los archivos que toca.
- **Migraciones:** solo las crea el responsable de cada aplicación. Antes de crear una, hay que actualizar la rama con `main`.
- **Retrasos:** la persona avisa el mismo día en el grupo del equipo. Juan reparte una parte concreta (pantalla, prueba, datos o documentación) a quien tenga menos carga. Se simplifica la presentación antes de quitar una función.
- **Congelación:** después del jueves 10 a las 23:59 solo entran correcciones de defectos registrados.

## Riesgos y respuesta

| Riesgo | Respuesta |
| --- | --- |
| PythonAnywhere no ofrece Python 3.13 o falla la configuración | Se detecta el martes 1 (J2). Se usa la versión más cercana y se ejecutan las pruebas con ella. Si el despliegue no funciona el miércoles 2, Juan y Bryan dedican el jueves 3 a resolverlo con la guía oficial antes de seguir con sus otras tareas: la consigna exige el enlace. |
| H3 no queda integrado el domingo 6 | El lunes 7 se integra lo pendiente antes de empezar H4. Las imágenes (F4) se mueven al martes 8 y miércoles 9 sin mover la congelación. |
| Las imágenes del foro no están listas el miércoles 9 a las 22:00 | Quedan fuera de V2 y se declara en el alcance y en el informe. El foro de texto sigue completo. |
| Conflictos de migraciones o de plantillas | Un solo responsable por aplicación, orden fijo de integración y plantillas mínimas con componentes compartidos. |
| Una persona no puede trabajar varios días | Juan redistribuye en el control del miércoles 2 o en el hito siguiente, empezando por la documentación y las plantillas, que son las partes más fáciles de traspasar. |
| El calendario lunar sin datos durante la evaluación | Se amplían los eventos hasta marzo de 2027 (M4). |
| La aplicación gratuita se desactiva al mes y la evaluación llega a enero | Juan la renueva el 30 de noviembre, el 15 de diciembre y a inicios de enero, con recordatorios en su calendario. Si se desactiva, se reactiva con el mismo botón: archivos y base se conservan. |
| Sobrecarga del despliegue gratuito (CPU o disco) | Las imágenes se reducen, solo hay datos ficticios y se respalda antes de cada redespliegue. |

## Informe y uso de IA

El informe usa la plantilla oficial de Word, que Juan prepara con secciones asignadas el miércoles 9. Cada integrante entrega su sección y su declaración de uso de IA antes del domingo 13 a las 22:00, y Juan consolida para que nadie sobrescriba el archivo de otro.

La declaración indica qué herramienta de IA se usó, para qué tarea y cómo se verificó el resultado. Se pueden usar herramientas de IA para código, pruebas y redacción, pero quien entrega código debe poder explicar qué recibe, qué valida, qué guarda y qué permiso exige, y haberlo ejecutado. Las respuestas de IA no sustituyen la consulta de fuentes del dominio ni la ejecución de las pruebas.

## Condiciones para la entrega

- HU-001 a HU-021 implementadas y desplegadas: perfil MSP, panel, ficha, validación, ubicación, mapa, foro con imágenes y moderación, rankings, aceptaciones, fuentes y nombre. Todo V1 sigue operativo.
- CP-01 a CP-20 ejecutados con resultados reales y sin defectos altos abiertos. Una limitación no resuelta se declara.
- Métricas de calidad registradas frente a la línea base: cobertura, Ruff, Lighthouse, `check --deploy` y consultas acotadas.
- Repositorio con el código V2 en `codigo/`, la documentación V2 en `docs/v2/`, la etiqueta `v1.0` y el README para desarrolladores.
- Enlace HTTPS funcionando con el escenario ficticio, una cuenta MSP de demostración y el respaldo de la base.
- Video de 5 a 10 minutos con los tres perfiles, la documentación y el ambiente de desarrollo.
- Informe `Proyecto-Version2-NovaAlexandria.pdf` con la declaración de IA, los aprendizajes y los enlaces a GitHub, al producto y al video, más las referencias.

## Referencias del curso

- Proyecto: consigna «Proyecto: Producto Completo Versión 2» y retroalimentación específica de la entrega V1, aula virtual de Calidad de Software, ISWD652, período 2026B.
- Retroalimentación general versión 1, proyecto «Huertos medicinales comunitarios».
- Dominio: Ministerio de Salud Pública del Ecuador, Lineamientos para la implementación de huertos medicinales en establecimientos del primer nivel de atención, 2017.
- Calidad: ISO/IEC 25010:2023.
