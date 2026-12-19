# Arquitectura de la versión 2

Una aplicación Django con páginas HTML, SQLite y despliegue en PythonAnywhere

Documento 2.2 | 15 de diciembre de 2026 (actualizado al código integrado en H5)

## Organización y tecnologías

Se mantiene una sola aplicación web en un repositorio. Django recibe los formularios, consulta o guarda en SQLite y devuelve HTML. Los cuatro módulos de V1 se conservan y se añaden tres: `supervision`, `mapa` y `foro`. Las reglas siguen en el `servicios.py` de cada módulo y las vistas solo coordinan la petición y la respuesta.

Navegador -> PythonAnywhere (HTTPS) -> Django -> SQLite y archivos subidos

El navegador también descarga el fondo del mapa desde OpenStreetMap.

| Pieza | Selección | Cambio respecto de V1 |
| --- | --- | --- |
| Lenguaje | Python 3.13.14 en desarrollo y 3.13.1 en PythonAnywhere (imagen `innit`). La diferencia es solo de parche y las pruebas se ejecutan también en el servidor. | Se añade el servidor. |
| Framework | Django 5.2.18 LTS, fijado en `requirements.txt`. | Sin cambio. |
| Imágenes | Pillow 13.0.0, fijado exactamente en `codigo/requirements.txt` (F1). Un solo módulo (`huertos/imagenes.py`) procesa las fotos del foro, de las evidencias y del catálogo. | Nuevo. |
| Interfaz | Plantillas Django, Bootstrap 5.3.8 local y `estilos.css`. JavaScript solo en dos pantallas (configurador y mapa) y siempre como mejora: sin JavaScript la pantalla sigue funcionando. El gemelo digital es un SVG en perspectiva isométrica generado en el servidor. | Antes no había JavaScript ni SVG. |
| Mapa | Leaflet 1.9.4 guardado en `static/vendor/leaflet/`. Fondo de OpenStreetMap (`https://tile.openstreetmap.org/{z}/{x}/{y}.png`) con `referrerPolicy: 'strict-origin-when-cross-origin'` y atribución visible. | Nuevo. |
| Base de datos | SQLite con el ORM y las migraciones de Django. Transacciones `IMMEDIATE` y espera de 5 s. | Sin cambio. |
| Pruebas | Django `TestCase`. Un `tests.py` por aplicación y archivos `tests_<función>.py` cuando una función nueva prueba en una aplicación ajena. Cobertura con coverage.py 7.18.0. | Se mide la cobertura. |
| Análisis estático | Ruff 0.17.6 con la configuración de `codigo/pyproject.toml`. Coverage y Ruff se fijan en `codigo/requirements-dev.txt`. | Nuevo. |
| Despliegue | PythonAnywhere, plan gratuito, con HTTPS en <https://huertosnova.pythonanywhere.com>. Detalle en `docs/v2/despliegue.md`. | Antes solo había ejecución local. |
| Control de versiones | Git y GitHub (NovaAlexandriaEPN). La etiqueta `v1.0` conserva el código de V1 y el código de V2 está en `codigo/`. | Carpeta `codigo/`. |

## Los siete módulos

| Módulo | Contenido | Depende de |
| --- | --- | --- |
| huertos (proyecto) | Configuración por entorno, rutas globales, `imagenes.py` (procesamiento compartido de imágenes) y `provincias.py` (catálogo compartido de las 24 provincias del Ecuador). | — |
| cuentas | Usuario, registro, sesión, perfil, perfil MSP, tres aceptaciones con su versión, permisos por perfil, middleware de aceptaciones pendientes y ayuda de pruebas (`pruebas.py`). | Django auth |
| catalogo | Plantas, guías, opciones, materiales, eventos lunares hasta marzo de 2027, página de fuentes y gestión de plantas por el MSP. | cuentas |
| comunidades | Comunidad, miembros, huerto, provincias, coordenadas, estado de validación, historial de revisiones, vuelta a pendiente, selección de plantas activas y materiales. | cuentas y catalogo |
| actividades | Registro con foto de evidencia, historial, anulación, puntos, progreso, maestro, rankings, insignias, gemelo digital y resumen de lectura para supervisión. | cuentas, catalogo y comunidades |
| supervision (nuevo) | Panel MSP, ficha de solo lectura y revisión (validar o rechazar). | cuentas, comunidades y actividades |
| mapa (nuevo) | Datos visibles por perfil y página del mapa. No tiene modelos. | cuentas y comunidades |
| foro (nuevo) | Temas, respuestas, imágenes, respuesta automática, reportes y moderación. | cuentas y catalogo |

**Regla de dependencias:** se conserva la de V1, es decir, los módulos inferiores no importan a los superiores. Ni `huertos/imagenes.py` ni `huertos/provincias.py` importan módulos del dominio, así que cualquier aplicación puede usarlos sin crear dependencias circulares.

- `catalogo` usa `cuentas` solo para el permiso MSP y el autor de la última edición.
- `comunidades` no importa `supervision`. El estado de validación y el historial de revisiones viven en `comunidades`, porque describen al huerto. `supervision` escribe los estados validado y rechazado llamando a `comunidades.servicios.registrar_revision`, y `comunidades` solo escribe el estado pendiente al detectar un cambio.
- `foro` no importa `comunidades`, porque el foro es común y no depende de la comunidad del autor.
- Ningún módulo importa `mapa` ni `supervision`.

## Formularios, vistas y plantillas

- Se mantiene el patrón de V1: `forms.py` valida los campos, `servicios.py` resuelve permisos y reglas, y la vista redirige o vuelve a mostrar el formulario con `componentes/errores.html`. No se usan vistas genéricas.
- `base.html` muestra el nombre «Huertos» y un menú según el perfil:
  - para participante y responsable, el de V1 más mapa, rankings, foro y fuentes;
  - para el MSP: panel, catálogo, mapa, reportes del foro, foro, rankings, guía, calendario y fuentes.

  Cada responsable de una función añade su propio enlace.
- Doménica mantiene estos componentes genéricos en `templates/componentes/`: `confirmacion.html` (resumen y botones de confirmar o volver), `paginacion.html`, `imagen.html` (imagen con texto alternativo y descripción), `etiqueta_estado.html` (texto y color) y `texto_legal.html` (lectura de los textos legales con su versión).
- `base.html` ofrece los bloques opcionales `extra_head` y `extra_scripts` para que únicamente las pantallas que usan mapa (`configurar_huerto.html` y `mapa.html`) carguen Leaflet y su script.
- Cuando una función añade una sección a una pantalla de otra persona, la sección vive en su propio archivo (`actividades/_gemelo.html`, `actividades/_insignias.html`, `actividades/_estado_validacion.html`, `actividades/_evidencia.html`, `catalogo/_etiqueta_retirada.html`, `foro/_respuesta_automatica.html`, `foro/_moderacion.html`) y se agrega con un `{% include %}`.
- `403.html`, `404.html` y `500.html` no muestran detalles técnicos. Django las usa solas cuando DEBUG está desactivado. `500.html` no usa consultas ni el menú, para mostrarse aunque falle la base.
- El JavaScript vive en `static/js/ubicacion.js` y `static/js/mapa.js`, sin JavaScript dentro del HTML. Los datos del mapa llegan con el filtro `json_script` de Django, que los escapa.
- El JavaScript no decide permisos ni estados: solo dibuja marcadores y copia coordenadas a los campos del formulario.

## Modelo de datos

Hay diecisiete modelos del dominio: los doce de V1, uno nuevo en `comunidades` y cuatro en `foro`. Además, `Usuario`, `Planta`, `Huerto` y `Actividad` reciben campos nuevos. Las insignias y los rankings no tienen modelo: se calculan.

| Módulo | Modelo | Contenido (cambios en negrita) |
| --- | --- | --- |
| cuentas | Usuario | Lo de V1. **`es_msp`** (no editable, solo por comando). **Versión y fecha de los términos y de las reglas del foro.** El consentimiento de datos existente pasa a guardar la versión 2.0. |
| catalogo | Planta | Lo de V1. **`activa` (por defecto verdadero); `imagen_archivo` (foto subida, opcional) y `imagen_descripcion`; `actualizada_por` y `actualizada_fecha`.** `imagen_ruta` sigue sirviendo las 18 fotos iniciales desde `static/`. Si hay foto subida, se muestra esa. |
| comunidades | Huerto | Lo de V1. **`provincia` con la lista de 24 provincias; `latitud` y `longitud` decimales opcionales (9 dígitos, 6 decimales); `validacion_estado` (pendiente, validado o rechazado; por defecto pendiente); `configuracion_actualizada` (fecha y hora del último cambio real).** |
| comunidades | RevisionHuerto (nuevo) | Huerto, estado resultante, motivo, autor y fecha. Solo se añaden registros: nunca se editan ni se borran. |
| actividades | Actividad | Lo de V1. **`evidencia` (foto opcional) y `evidencia_descripcion`.** |
| foro | Publicacion (abstracto) | Autor, texto, fecha, imagen opcional, descripción de la imagen, `oculto`; motivo, autor y fecha del último ocultamiento (`motivo_ocultamiento`, `ocultado_por`, `ocultado_en`) y de la última restauración (`motivo_restauracion`, `restaurado_por`, `restaurado_en`). Métodos `ocultar(autor, motivo)` y `restaurar(autor, motivo)`. No crea tabla. |
| foro | Tema (nuevo) | Publicacion, título y planta opcional del catálogo. |
| foro | Respuesta (nuevo) | Publicacion, tema y **`automatica`**. Una respuesta automática no tiene autor ni texto: muestra los datos vigentes de la planta del tema. |
| foro | Reporte (nuevo) | Cuenta que reporta, tema o respuesta, motivo, detalle, fecha, estado (pendiente, atendido o descartado), quién lo resolvió y cuándo. |
| foro | Moderacion (nuevo) | Historial de moderación: tema o respuesta, acción (ocultar o restaurar), motivo, autor y fecha. Solo se añaden registros: nunca se editan ni se borran. |

Los demás modelos de V1 (TipoActividad, Material, OpcionHuerto, EventoLunar, Comunidad, Miembro, PlantaHuerto y MarcaMaterial) no cambian.

**Orden de las migraciones** (una sola persona por aplicación en cada momento):

| Aplicación | Migraciones de V2 |
| --- | --- |
| `cuentas` | `0002_usuario_es_msp` (Bryan, B1) y `0003_aceptacion_terminos_y_reglas_foro` (Juan, J4) |
| `comunidades` | `0003_revisionhuerto_huerto_configuracion_actualizada_and_more` (Bryan, B1) |
| `foro` | `0001_initial`, `0002_ocultamiento_y_restauracion` y `0003_historial_de_moderacion` (Matthew, M1) |
| `catalogo` | `0004_gestion_msp` (Matthew, M3a) |
| `actividades` | `0003_evidencia_fotografica` (Fernando, F4) |

## Restricciones nuevas

- **Huerto:**
  - latitud y longitud son ambas nulas o ambas informadas, dentro del rango −5,1 a 1,7 y −92,1 a −75,1;
  - `validacion_estado` solo toma los tres valores definidos.

  Ambas son `CheckConstraint`, además de la validación del formulario.
- **RevisionHuerto:**
  - el motivo es obligatorio cuando el estado es rechazado;
  - autor y fecha siempre se informan;
  - la referencia al huerto y al autor usa `PROTECT`.
- **Planta:**
  - el nombre común es único sin distinguir mayúsculas (`catalogo_planta_nombre_unico` sobre `Lower('nombre_comun')`), complementado en `catalogo/servicios.py` para evitar duplicados equivalentes por tildes, `ñ/n` o signos;
  - el código se genera con `slugify` del nombre común y no cambia;
  - la última edición guarda juntos autor y fecha (`catalogo_planta_actualizacion_completa`); la ficha pública muestra solo la fecha y el autor figura en la lista de gestión del MSP;
  - si hay `imagen_archivo`, autor, fuente, licencia y descripción de la imagen son obligatorios (`catalogo_planta_foto_con_creditos`).
- **Actividad:** `evidencia` y `evidencia_descripcion` (ambos `editable=False`) deben guardarse juntas (`actividad_evidencia_con_descripcion`), de modo que la foto no puede añadirse ni cambiarse después del registro.
- **Respuesta:** `automatica = True` exige autor vacío y texto vacío, y `automatica = False` exige autor y texto (`CheckConstraint`). Solo puede existir una respuesta automática por tema (restricción única condicional).
- **Reporte:**
  - tiene exactamente uno de tema o respuesta;
  - una cuenta no repite un reporte de la misma publicación, mediante restricciones únicas condicionales para (usuario, tema) y (usuario, respuesta), como en V1.
- **Publicación oculta:** motivo, autor y fecha se informan juntos (`CheckConstraint`).
- **Imágenes y evidencias:** la descripción es obligatoria cuando hay imagen.
- **Autores:** los autores de publicaciones, revisiones, reportes y ediciones del catálogo usan `PROTECT`, para que la historia no se pierda.
- **Archivos subidos:**
  - se guardan bajo `media/foro/`, `media/actividades/` y `media/catalogo/`, en subcarpetas `AAAA/MM/`;
  - el nombre es `uuid4` con extensión `.jpg` o `.png`; el nombre original nunca se usa.

## Datos fijos en el código

Se conserva el enfoque de V1. Estos son los cambios:

- `catalogo/datos/luna.py` reúne **29 eventos lunares** de USNO (de septiembre de 2026 a marzo de 2027, añadidos en J7b). `cargar_catalogo` carga en total 101 registros iniciales (18 fichas, 13 guías, 23 opciones, 18 materiales y 29 eventos lunares) por código estable sin tocar lo existente. El calendario no tiene años fijos: `periodo_calendario()` deduce el período de los eventos cargados y la vista recibe `?anio=&mes=` (J7a).
- `huertos/provincias.py` define las 24 provincias del Ecuador (`Provincia` y `PROVINCIAS`) como opciones compartidas de Django, sin importar módulos del dominio. Las usan `catalogo` (provincias de cada ficha) y `comunidades` (provincia del huerto, que además las reexporta en `comunidades/provincias.py`).
- `cuentas/aviso.py` reúne los tres textos legales con su versión: aviso de datos 2.0, términos 1.0 y reglas del foro 1.0. Cambiar un texto exige subir su versión, lo que obliga a aceptarlo de nuevo.
- **Plantas:** los archivos de `catalogo/datos/` siguen siendo la carga inicial. Después, el MSP es la fuente de verdad. `cargar_catalogo` nunca sobrescribe una planta existente: informa las editadas como «con contenido distinto» y no toca las creadas por el MSP.
- Guías, opciones, materiales y eventos lunares siguen siendo de solo lectura.

## Servicios de cada módulo

| Archivo | Funciones que concentra | Responsable |
| --- | --- | --- |
| huertos/imagenes.py (nuevo) | `procesar_imagen(archivo, carpeta) -> ContentFile`: valida tamaño (≤ 2 MB), tipo real (JPEG o PNG) y dimensiones (≤ 4000 px); corrige la orientación, reduce a 1600 px, quita los metadatos y pone un nombre `uuid4` bajo `<carpeta>/AAAA/MM/`. Lanza `ValidationError` con un mensaje claro. | Fernando |
| huertos/provincias.py (nuevo) | `Provincia` (`TextChoices`) y `PROVINCIAS`: catálogo compartido de las 24 provincias del Ecuador usado por `catalogo` y `comunidades`. | Matthew (reubicado desde B1) |
| cuentas/servicios.py | Lo de V1, más guardar las tres aceptaciones y consultar las que están pendientes para una cuenta. | Bryan y Juan |
| cuentas/permisos.py (nuevo) | `es_msp(usuario)` y el decorador `msp_requerido`, que lanza `PermissionDenied` (403). | Bryan |
| cuentas/middleware.py (nuevo) | `AceptacionesPendientesMiddleware`: si faltan aceptaciones vigentes, redirige a la pantalla de aceptación. Solo deja pasar esa pantalla, los textos legales, el cierre de sesión y los archivos estáticos y subidos. | Juan |
| cuentas/management/commands/crear_cuenta_msp.py (nuevo) | Crea una cuenta MSP. Pide la contraseña sin mostrarla, la valida con los validadores de Django y no la acepta como argumento. | Bryan |
| catalogo/servicios.py | Lo de V1. `plantas_activas()` para las listas de elección. `fuentes_del_producto()` agrupa las fuentes de fichas, fotos, guías, calendario, MSP y mapa. Para el MSP: `crear_planta`, `editar_planta`, `retirar_planta` y `reactivar_planta`, que guardan autor y fecha de la edición. | Matthew; fuentes: Juan |
| comunidades/ubicacion.py (nuevo) | `validar_coordenadas(latitud, longitud)`: función pura, sin base de datos, que exige ambas o ninguna y el rango del Ecuador. | Fernando |
| comunidades/servicios.py | Lo de V1. `configurar_huerto` compara los campos de configuración antes y después: si hubo un cambio real, actualiza `configuracion_actualizada` y, si el huerto no estaba pendiente, lo deja pendiente y crea la revisión. `registrar_revision(...)` solo la usa `supervision`. `rechazar_si_es_msp(actor)` impide que el MSP cree o se una a comunidades. La elección de plantas usa `plantas_activas()`. | Bryan |
| actividades/servicios.py | Lo de V1, más la foto de evidencia en `registrar_actividad`. `ranking_nacional()` y `ranking_de_comunidad(usuario)` usan `annotate(Sum(...))` sobre las actividades activas. `resumen_para_supervision(huerto)` reutiliza el cálculo de `obtener_resumen_huerto` sin exigir membresía, y solo lo llama `supervision` después de `msp_requerido`. | Fernando; rankings: Guillermo; resumen: Bryan |
| actividades/insignias.py (nuevo) | Seis funciones puras (`primera_siembra`, `cuidador_constante`, `guardian_del_saber`, `primera_cosecha`, `empaque_listo`, `manos_versatiles`), `calcular_insignias(conteos)` y las consultas agregadas en una sola query (`conteos_por_persona`, `insignias_de_miembros`, `insignias_de`) que devuelven cada insignia como obtenida o pendiente con lo que falta. | Guillermo |
| actividades/templatetags/gemelo.py (nuevo) | `inclusion_tag` `{% gemelo huerto tarjetas %}` que recibe el huerto y sus tarjetas ya calculadas y proyecta en perspectiva isométrica el terreno (suelo y textura), cerca, fuente de agua, zonas por diseño e íconos de planta para `_gemelo.html`. No hace consultas propias. | Doménica |
| supervision/servicios.py (nuevo) | `marca_configuracion(huerto)`, `listar_huertos(msp, provincia, estado, pagina)`, `ficha_huerto(msp, huerto_id)` y `revisar_huerto(msp, huerto_id, decision, motivo, configuracion_vista)`. | Bryan |
| mapa/servicios.py (nuevo) | `huertos_para_mapa(usuario)`: aplica la visibilidad por perfil, quita dirección y contacto, redondea las coordenadas ajenas a 2 decimales y devuelve una lista de diccionarios lista para `json_script`, con número constante de consultas. | Fernando |
| foro/servicios.py (nuevo) | `crear_tema`, `responder`, `listar_temas(pagina)` y `obtener_tema(usuario, tema_id)`, que aplica las reglas de lo oculto. | Matthew |
| foro/automatica.py (nuevo) | `crear_respuesta_automatica(tema)`, que `crear_tema` llama dentro de su transacción cuando el tema tiene planta. | Juan |
| foro/moderacion.py (nuevo) | `obtener_publicacion`, `reportar`, `listar_reportes_pendientes`, `ocultar_publicacion`, `restaurar_publicacion` y `descartar_reportes` (sus formularios están en `foro/forms.py`). Todas exigen MSP, salvo `reportar`. `ocultar_publicacion` y `restaurar_publicacion` llaman a los métodos `ocultar()` y `restaurar()` del modelo y atienden los reportes pendientes. | Bryan |

## Recorrido de una solicitud

`urls.py` elige la vista. El middleware de V1 exige sesión y el nuevo middleware exige las aceptaciones vigentes. La vista comprueba el perfil con `msp_requerido` cuando corresponde, y el formulario valida los campos. El servicio resuelve permisos, reglas y escrituras atómicas. La vista redirige tras un POST correcto o vuelve a mostrar la plantilla con los errores. Un acceso sin permiso responde con `403.html`; un objeto inexistente o de otra comunidad responde con `404.html`, para no revelar su existencia.

## Revisión del huerto y vuelta a pendiente

`revisar_huerto(msp, huerto_id, decision, motivo, configuracion_vista)` sigue estos pasos:

1. Exige que la cuenta sea MSP, que la decisión sea validado o rechazado y que haya motivo al rechazar.
2. Dentro de una transacción atómica, compara `configuracion_vista`, el valor oculto que llevó el formulario de la ficha, con `configuracion_actualizada`. Si no coinciden, rechaza la decisión con el mensaje «El huerto cambió mientras lo revisabas; vuelve a cargar la ficha».
3. Si coinciden, `comunidades.servicios.registrar_revision` cambia `validacion_estado` y crea la `RevisionHuerto` en la misma transacción.

Es el mismo patrón que `maestro_esperado` en V1.

`configurar_huerto` hace la comparación de campos dentro de su transacción. No cuentan como cambio ni el orden de las opciones múltiples ni los espacios al inicio o al final de los textos. La vuelta a pendiente registra como motivo «Cambio de configuración por el responsable» y como autor al responsable.

## Ubicación y privacidad del mapa

- `ubicacion.js` crea el mapa del configurador solo si existe el contenedor y hay conexión.
  - Un clic coloca el marcador y copia las coordenadas a los campos numéricos con 6 decimales.
  - «Usar mi ubicación» usa la API de geolocalización del navegador, que exige HTTPS (o localhost) y el permiso de la persona.
  - Si se niega el permiso o falla, se muestra un mensaje y se puede seguir con el clic o la escritura manual.
- `mapa.js` lee los datos del `json_script`, dibuja un marcador por huerto con su color y su texto de estado, y añade la leyenda. La lista accesible la genera el servidor en HTML, no el JavaScript.
- `ubicacion.js` y `mapa.js` cargan las teselas desde `https://tile.openstreetmap.org/{z}/{x}/{y}.png` (sin subdominios `{s}.`) con `referrerPolicy: 'strict-origin-when-cross-origin'`. Así OpenStreetMap recibe únicamente el origen del sitio (nunca la ruta ni parámetros) y se evita el bloqueo 403 en producción sin modificar `SECURE_REFERRER_POLICY` global.
- La vista del mapa nunca coloca en el HTML la dirección, el contacto ni los nombres de personas. Las coordenadas ajenas ya llegan redondeadas desde `huertos_para_mapa`. Las pruebas comprueban el contenido de la respuesta, no solo la pantalla.

## Foro, respuesta automática y moderación

- El texto se muestra con el autoescape de Django y el filtro `linebreaksbr`. No se usa `safe` ni se interpreta formato.
- **Respuesta automática:**
  - `crear_tema` llama a `foro/automatica.py`, que crea en la misma transacción una `Respuesta` con `automatica = True` cuando el tema tiene planta.
  - La plantilla de la respuesta lee los datos vigentes de la planta (nombres, usos, contraindicaciones, fuentes y enlace) y añade el aviso médico. Así nunca muestra una copia desactualizada.
  - No se llama a ningún servicio externo.
- **Moderación:**
  - no borra filas ni archivos;
  - `ocultar` y `restaurar` actualizan la publicación y atienden sus reportes pendientes en una sola transacción;
  - los métodos `ocultar()` y `restaurar()` de `Tema` y `Respuesta` son el único camino para cambiar lo oculto: exigen una cuenta activa del MSP y un motivo, rechazan ocultar lo oculto o restaurar lo visible, y crean la fila de `Moderacion` con el mismo autor, motivo y fecha;
  - así el historial conserva cada ocultamiento y cada restauración, aunque se repitan, y la publicación guarda el estado actual que muestran las pantallas (RC-10).

## Imágenes compartidas

- `procesar_imagen`:
  1. Rechaza archivos de más de 2 MB antes de abrirlos.
  2. Abre la imagen con Pillow y la verifica.
  3. Exige formato JPEG o PNG y como máximo 4000 × 4000 píxeles, para evitar imágenes gigantes.
  4. Corrige la orientación, reduce a 1600 píxeles en el lado mayor y guarda una copia nueva sin metadatos.

  Un archivo con extensión `.jpg` que no es una imagen se rechaza con un mensaje claro.
- La usan tres formularios, cada uno con su carpeta: tema y respuesta del foro (`foro/`), registro de actividad (`actividades/`) y ficha de planta del MSP (`catalogo/`).
- En desarrollo, `huertos/urls.py` sirve `MEDIA_URL` solo si DEBUG está activo. En el despliegue, PythonAnywhere sirve `/media/` como archivos estáticos.

## Gemelo digital

- Es un SVG en perspectiva isométrica generado en el servidor (`actividades/templatetags/gemelo.py` y `templates/actividades/_gemelo.html`) con los datos que ya calcula `obtener_resumen_huerto` (tarjetas con estado) y la configuración del huerto. No guarda datos nuevos ni hace consultas adicionales.
- Proyecta el plano del terreno (`x = u - v`, `y = (u + v) / 2 - h`) de atrás hacia adelante: fondo y textura inclinada (`patternTransform`) según el suelo, borde con altura según la cerca, fuente de agua al fondo, una zona por cada diseño elegido (repartiendo las plantas en orden) y un ícono por planta con forma, color y texto de estado.
- Contiene `role="img"`, `<title>` y `<desc>` con un resumen textual completo (suelo, cerca, diseños, agua y cada planta con su estado), más una leyenda en HTML. En pantallas pequeñas (360 px) se envuelve en `.gemelo-marco` con desplazamiento interno para evitar desborde horizontal de la página.
- Se incluye en «Mi huerto» y en la ficha MSP. No usa JavaScript ni animaciones.

## Insignias y rankings

- Las insignias se calculan en `actividades/insignias.py` a partir de las actividades activas de cada persona. No se guardan, así que una anulación las actualiza sin código adicional.
- Las insignias no modifican puntos, niveles ni el nombramiento de maestro.
- Los rankings agregan los puntos otorgados de las actividades activas con una sola consulta por ranking. El nacional filtra los huertos con `validacion_estado = validado`.

## Permisos por perfil

| Acción | Anónimo | Participante | Responsable | MSP |
| --- | --- | --- | --- | --- |
| Registro e inicio de sesión | Sí | — | — | — |
| Funciones de V1 de su comunidad | No | Sí (V1) | Sí (V1) | No |
| Foto de evidencia en una actividad propia | No | Sí | Sí | No |
| Gemelo e insignias | No | De su comunidad | De su comunidad | Gemelo en la ficha |
| Configurar y ubicar el huerto | No | No | Sí | No |
| Panel, ficha y revisión de huertos | No | No (403) | No (403) | Sí |
| Gestionar el catálogo general | No | No (403) | No (403) | Sí |
| Mapa | No | Validados y el suyo | Validados y el suyo | Todos |
| Rankings | No | Sí | Sí | Nacional |
| Foro: leer, publicar y reportar | No | Sí | Sí | Sí |
| Foro: ocultar, restaurar y descartar | No | No (403) | No (403) | Sí |
| Consultar catálogo, guía, calendario y fuentes | No | Sí | Sí | Sí |
| Crear o unirse a una comunidad | No | Si no tiene | — | No |

Cada responsable de una función prueba en su archivo de pruebas las respuestas por perfil de sus rutas: redirección al acceso, 200, 403 o 404. CP-18 lo comprueba de forma manual sobre todas las rutas.

## Configuración por entorno

`settings.py` lee todo lo que cambia entre el computador y el servidor desde variables de entorno. Nada secreto entra en Git.

| Variable | Desarrollo | Despliegue | Uso |
| --- | --- | --- | --- |
| `DJANGO_SECRET_KEY` | Clave local (README) | Clave propia del servidor | Firma de sesiones y CSRF. |
| `DJANGO_DEBUG` | `1` | `0` | Con `0` se activan las cookies `Secure`, HSTS de 3600 s y las páginas de error propias. |
| `DJANGO_ALLOWED_HOSTS` | Vacío o las IP de la red | `huertosnova.pythonanywhere.com` | Hosts permitidos. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Vacío | `https://huertosnova.pythonanywhere.com` | Origen de los formularios en HTTPS. |
| `DJANGO_SSL_REDIRECT` | `0` | `0` | Comprobado en PythonAnywhere (B1-02): la plataforma no envía `X-Forwarded-Proto` (`None`), por lo que la redirección HTTP → HTTPS la hace *Force HTTPS* y esta variable queda en `0` para evitar bucles. |
| `DEMO_PASSWORD` | Opcional | Solo al ejecutar `crear_demo.py` | Contraseña de las cuentas ficticias del despliegue. No se guarda en el repositorio. |

Se añaden `STATIC_ROOT = staticfiles/` para `collectstatic` (Bryan), y `MEDIA_ROOT = media/` con `MEDIA_URL = /media/` (Fernando). `media/` ya está en `.gitignore`.

`manage.py check --deploy` debe quedar sin advertencias. Las que dependen del dominio compartido `pythonanywhere.com` se justifican en `docs/v2/despliegue.md`: HSTS para subdominios, *preload* y, si corresponde, la redirección hecha por la plataforma.

## Despliegue en PythonAnywhere

El procedimiento completo está en `docs/v2/despliegue.md`. En resumen:

- **Estructura:** el repositorio está en `/home/huertosnova/repositorio-huertos` y el proyecto Django en `codigo/`. El entorno virtual es `huertos`. El archivo WSGI de PythonAnywhere define las variables de entorno.
- **Archivos estáticos y subidos:** se mapea `/static/` a `codigo/staticfiles` (generado con `collectstatic`) y `/media/` a `codigo/media`. *Force HTTPS* está activado.
- **Redespliegue:** respaldo de la base, `git pull --ff-only`, `pip install`, `migrate`, `cargar_catalogo`, `collectstatic`, *Reload* y prueba de humo.
- **Límites del plan gratuito:**
  - 512 MB de disco, por lo que las imágenes se reducen;
  - CPU diaria limitada;
  - la aplicación se renueva cada mes con el botón *Run until 1 month from today* de la pestaña **Web**; Juan la renueva el 21 de diciembre y a mediados de enero mientras dure la evaluación;
  - los archivos de `/media/` son públicos para quien conozca su dirección.

## Pruebas y medición de calidad

- Django `TestCase` y `manage.py test` comprueban las reglas:
  - permisos por perfil;
  - coordenadas, vuelta a pendiente y revisión desactualizada;
  - visibilidad del mapa y redondeo;
  - rankings con empates y anulaciones;
  - cada insignia y sus límites;
  - gemelo con distintas configuraciones;
  - foro y respuesta automática con y sin planta;
  - imágenes válidas e inválidas, generadas con Pillow dentro de la prueba;
  - evidencias que no cambian los puntos;
  - catálogo MSP (nombre único, retiro y plantas activas);
  - reportes únicos y moderación.
- Las comprobaciones de escalabilidad usan `assertNumQueries` en el panel, el mapa, los rankings y la lista del foro, con 2 y con 10 registros.
- Al cierre de H5 (`e5ace29`), la suite automática alcanza **597 pruebas correctas** (ejecutadas también en el servidor con Python 3.13.1), **94,8 % de cobertura de líneas** en las aplicaciones del dominio (meta ≥ 80 %, excluyendo archivos de prueba y migraciones según `codigo/pyproject.toml`) y **0 hallazgos de Ruff**.
- La accesibilidad se mide con Lighthouse en Chrome sobre las ocho pantallas de RC-05.
- Los 23 casos manuales (CP-01 a CP-23), sus resultados y las métricas frente a la línea base de V1 están en `docs/v2/pruebas/resultados.md`.
- V2 deja atrás la regla de V1 de no medir cobertura ni usar análisis estático. Se sigue sin exigir integración continua, pruebas de carga ni pruebas de penetración.

```text
Set-Location codigo
& ..\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& ..\.venv\Scripts\python.exe manage.py test
& ..\.venv\Scripts\python.exe -m coverage run manage.py test
& ..\.venv\Scripts\python.exe -m coverage report
& ..\.venv\Scripts\python.exe -m ruff check .
```

## Estructura de ficheros

Cada aplicación incluye `__init__.py`, `apps.py` y `migrations/`. En el árbol, models/forms/servicios/views/urls/tests significan archivos `.py`.

```text
repositorio-huertos/
|-- README.md                 # dirigido a desarrolladores, V2
|-- .gitignore                # incluye media/, copias/, staticfiles/ y .coverage
|-- codigo/                   # código de la versión 2 (V1: etiqueta v1.0)
|   |-- manage.py; requirements.txt; requirements-dev.txt; pyproject.toml
|   |-- huertos/              # settings, urls, views, wsgi, asgi, imagenes, provincias
|   |   `-- tests.py; tests_componentes.py; tests_configuracion.py; tests_errores.py
|   |-- cuentas/              # models, forms, servicios, views, urls, aviso, pruebas
|   |   |-- permisos.py; middleware.py; tests.py; tests_msp.py; tests_aceptaciones.py
|   |   `-- management/commands/crear_cuenta_msp.py
|   |-- catalogo/             # V1 + forms y vistas del MSP, fuentes; datos/luna.py (29 eventos)
|   |   `-- tests.py; tests_calendario.py; tests_fuentes.py; tests_gestion.py; tests_m3b.py
|   |-- comunidades/          # V1 + provincias.py, ubicacion.py, RevisionHuerto
|   |   `-- tests.py; tests_ubicacion.py
|   |-- actividades/          # V1 + evidencias, rankings, insignias.py, resumen_para_supervision
|   |   |-- templatetags/gemelo.py
|   |   `-- tests.py; tests_ranking.py; tests_insignias.py; tests_gemelo.py; tests_evidencias.py
|   |-- supervision/          # forms, servicios, views, urls, tests
|   |-- mapa/                 # servicios, views, urls, tests (sin modelos)
|   |-- foro/                 # models, forms, servicios, automatica, moderacion, views, urls
|   |   `-- tests.py; tests_automatica.py; tests_moderacion.py; tests_plantas_retiradas.py
|   |-- templates/
|   |   |-- base.html; base_acceso.html; 403.html; 404.html; 500.html
|   |   |-- componentes/      # V1 + confirmacion, paginacion, imagen, etiqueta_estado, texto_legal
|   |   |-- cuentas/          # V1 + aceptar_condiciones.html; registro con tres casillas
|   |   |-- catalogo/         # V1 + fuentes.html, gestion_plantas.html, formulario_planta.html,
|   |   |                     #   confirmar_estado.html y parciales (_campo_planta, _casillas_planta, _etiqueta_retirada)
|   |   |-- comunidades/      # V1; configurar_huerto con bloque de ubicación
|   |   |-- actividades/      # V1 + ranking.html, _gemelo.html, _insignias.html,
|   |   |                     #   _estado_validacion.html, _evidencia.html
|   |   |-- supervision/      # panel.html; ficha_huerto.html; revisar.html
|   |   |-- mapa/mapa.html
|   |   `-- foro/             # lista, tema, nuevo_tema, reportar, reportes, confirmar_moderacion
|   |                         #   y parciales (_aviso, _publicacion, _respuesta_automatica, _moderacion)
|   |-- static/
|   |   |-- vendor/bootstrap/; vendor/leaflet/   # Leaflet 1.9.4 local
|   |   |-- js/ubicacion.js; js/mapa.js
|   |   `-- css/estilos.css; img/plantas/; img/marca/  # logotipo, isotipo y favicon
|   |-- scripts/crear_demo.py # escenario ficticio V2
|   `-- media/                # fotos subidas (fuera de Git)
`-- docs/
    |-- v1/                   # sin cambios
    `-- v2/
        |-- 01_Alcance_V2_Huertos_Medicinales.md
        |-- 02_Arquitectura_V2_Django.md
        |-- 03_Plan_de_trabajo_V2.md
        |-- despliegue.md     # pasos, redespliegue, respaldo y advertencias justificadas
        |-- demo.md           # escenario ficticio (cuentas sin contraseñas)
        |-- capturas/         # capturas de referencia de la aplicación
        |-- diseno/           # capturas y una página breve de diseño
        |-- pruebas/resultados.md
        `-- Proyecto-Version2-NovaAlexandria.pdf
```

## Puesta en marcha local

Se mantiene el procedimiento de V1, ejecutado dentro de `codigo/`. Las variables de entorno y la clave local no cambian. El README explica además Pillow, las herramientas de desarrollo, la cuenta MSP y el escenario de demostración.

```text
py -3.13 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r codigo\requirements.txt
# Definir DJANGO_SECRET_KEY como indica el README, antes de migrate.
Set-Location codigo
& ..\.venv\Scripts\python.exe manage.py migrate
& ..\.venv\Scripts\python.exe manage.py cargar_catalogo
& ..\.venv\Scripts\python.exe manage.py crear_cuenta_msp
& ..\.venv\Scripts\python.exe manage.py runserver
```

## Referencias técnicas

- Django, lista de despliegue: https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
- Django, subida de archivos: https://docs.djangoproject.com/en/5.2/topics/http/file-uploads/
- Django, `json_script`: https://docs.djangoproject.com/en/5.2/ref/templates/builtins/#json-script
- Django, etiquetas de plantilla propias: https://docs.djangoproject.com/en/5.2/howto/custom-template-tags/
- Django, transacciones y SQLite: https://docs.djangoproject.com/en/5.2/topics/db/transactions/ ; https://docs.djangoproject.com/en/5.2/ref/databases/#sqlite-notes
- PythonAnywhere, desplegar un proyecto Django: https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/
- Leaflet 1.9.4: https://leafletjs.com/reference.html
- OpenStreetMap, política de teselas: https://operations.osmfoundation.org/policies/tiles/
- MDN, API de geolocalización: https://developer.mozilla.org/es/docs/Web/API/Geolocation_API
- Pillow: https://pillow.readthedocs.io/
- coverage.py: https://coverage.readthedocs.io/ ; Ruff: https://docs.astral.sh/ruff/
- Eventos lunares, USNO: https://aa.usno.navy.mil/data/MoonPhases
