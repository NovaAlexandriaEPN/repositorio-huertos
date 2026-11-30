# Arquitectura de la versión 2

Una aplicación Django con páginas HTML, SQLite y despliegue en PythonAnywhere

Documento 2.0 | 28 de noviembre de 2026

## Organización y tecnologías

Se mantiene una sola aplicación web en un repositorio. Django recibe los formularios, consulta o guarda en SQLite y devuelve HTML. Los cuatro módulos de V1 se conservan y se añaden tres: `supervision`, `mapa` y `foro`. Las reglas siguen en el `servicios.py` de cada módulo y las vistas solo coordinan la petición y la respuesta.

Navegador -> PythonAnywhere (HTTPS) -> Django -> SQLite y archivos subidos

El navegador también descarga el fondo del mapa desde OpenStreetMap.

| Pieza | Selección | Cambio respecto de V1 |
| --- | --- | --- |
| Lenguaje | Python 3.13.14 en desarrollo. En el servidor se usa el 3.13 que ofrezca PythonAnywhere; si no lo ofrece, la versión más cercana, que se anota en el README y con la que se repiten las pruebas. | Se añade el servidor. |
| Framework | Django 5.2.18 LTS, fijado en `requirements.txt`. | Sin cambio. |
| Imágenes | Pillow, versión vigente fijada exactamente en `requirements.txt` el 30 de noviembre. Valida, reduce y limpia las imágenes del foro. | Nuevo. |
| Interfaz | Plantillas Django, Bootstrap 5.3.8 local y `estilos.css`. JavaScript solo en dos pantallas (configurador y mapa) y siempre como mejora: sin JavaScript, la pantalla sigue funcionando. | Antes no había JavaScript. |
| Mapa | Leaflet 1.9.4 guardado en `static/vendor/leaflet/`. Fondo de teselas de OpenStreetMap con atribución visible. | Nuevo. |
| Base de datos | SQLite con el ORM y las migraciones de Django. Transacciones `IMMEDIATE` y espera de 5 s. | Sin cambio. |
| Pruebas | Django `TestCase`, con un `tests.py` por aplicación y `huertos/tests.py` para la matriz de acceso. Cobertura con coverage.py. | Se añaden la medición de cobertura y la matriz de acceso. |
| Análisis estático | Ruff con la configuración de `codigo/pyproject.toml`. Coverage y Ruff se fijan en `requirements-dev.txt`. | Nuevo. |
| Despliegue | PythonAnywhere, plan gratuito, con HTTPS en `<cuenta>.pythonanywhere.com`. | Antes solo había ejecución local. |
| Control de versiones | Git y GitHub (NovaAlexandriaEPN). La etiqueta `v1.0` conserva el código de V1 y el código de V2 está en `codigo/`. | Carpeta `codigo/`. |

## Los siete módulos

| Módulo | Contenido | Depende de |
| --- | --- | --- |
| cuentas | Usuario, registro, sesión, perfil, perfil MSP, tres aceptaciones con su versión, permisos por perfil y middleware de aceptaciones pendientes. | Django auth |
| catalogo | 18 plantas, 13 guías, opciones, materiales, eventos lunares hasta marzo de 2027 y la página de fuentes. | Ningún módulo del dominio |
| comunidades | Comunidad, miembros, huerto, provincias, coordenadas, estado de validación, historial de revisiones, vuelta a pendiente, selección de plantas y materiales. | cuentas y catalogo |
| actividades | Registro, historial, anulación, puntos, progreso, maestro, rankings y el resumen de lectura para supervisión. | cuentas, catalogo y comunidades |
| supervision (nuevo) | Panel MSP, ficha de solo lectura y revisión (validar o rechazar). | cuentas, comunidades y actividades |
| mapa (nuevo) | Datos visibles por perfil y página del mapa. No tiene modelos. | cuentas, comunidades y actividades |
| foro (nuevo) | Temas, respuestas, imágenes, reportes y moderación. | cuentas y catalogo |

**Regla de dependencias:** se conserva la de V1, es decir, los módulos inferiores no importan a los superiores.

- `comunidades` no importa `supervision`. El estado de validación y el historial de revisiones viven en `comunidades`, porque describen al huerto.
- `supervision` escribe los estados validado y rechazado llamando a una función de `comunidades.servicios`.
- `comunidades` solo escribe el estado pendiente, al detectar un cambio.
- `foro` no importa `comunidades`, porque el foro es común y no depende de la comunidad del autor.
- Ningún módulo importa `mapa` ni `supervision`.

## Formularios, vistas y errores

- Se mantiene el patrón de V1: `forms.py` valida los campos, `servicios.py` resuelve permisos y reglas, y la vista redirige o vuelve a mostrar el formulario con `componentes/errores.html`.
- Los nuevos módulos usan el mismo patrón y no usan vistas genéricas.
- `base.html` muestra el nombre del producto y un menú según el perfil:
  - para participante y responsable, el de V1 más mapa, rankings, foro y fuentes;
  - para el MSP: panel, mapa, reportes del foro, foro, rankings, catálogo, guía, calendario y fuentes.
- Se añaden componentes reutilizables en `templates/componentes/`:
  - `estado_validacion.html`: etiqueta con texto y color;
  - `publicacion.html`: autor, etiqueta MSP, texto, imagen con texto alternativo y aviso de moderación;
  - `paginacion.html`;
  - `confirmacion.html`: resumen y botones de confirmar o volver.
- Se añaden las páginas `403.html`, `404.html` y `500.html`, sin detalles técnicos. `500.html` no usa consultas ni el menú, para que se muestre aunque falle la base.
- El JavaScript vive en `static/js/ubicacion.js` y `static/js/mapa.js`. No hay JavaScript dentro del HTML: los datos del mapa llegan con el filtro `json_script` de Django, que los escapa.
- El JavaScript no decide permisos ni estados; solo dibuja marcadores y copia coordenadas a los campos del formulario.

## Modelo de datos

Hay dieciséis modelos del dominio: los doce de V1, uno nuevo en `comunidades` y tres en `foro`. Además, `Usuario` y `Huerto` reciben campos nuevos.

| Módulo | Modelo | Contenido (cambios en negrita) |
| --- | --- | --- |
| cuentas | Usuario | Lo de V1. **`es_msp`** (no editable, solo por comando). **Versión y fecha de los términos y de las reglas del foro.** El consentimiento de datos existente pasa a guardar la versión 2.0. |
| comunidades | Huerto | Lo de V1. **`provincia` con la lista de 24 provincias; `latitud` y `longitud` decimales opcionales (9 dígitos, 6 decimales); `validacion_estado` (pendiente, validado o rechazado; por defecto pendiente); `configuracion_actualizada` (fecha y hora del último cambio real).** |
| comunidades | RevisionHuerto (nuevo) | Huerto, estado resultante, motivo, autor y fecha. Solo se añaden registros: nunca se editan ni se borran. |
| foro | Publicacion (abstracto) | Autor, texto, fecha, imagen opcional, descripción de la imagen, oculto, motivo, autor y fecha del ocultamiento. No crea tabla. |
| foro | Tema (nuevo) | Publicacion, título y planta opcional del catálogo. |
| foro | Respuesta (nuevo) | Publicacion y tema. |
| foro | Reporte (nuevo) | Cuenta que reporta, tema o respuesta, motivo, detalle, fecha, estado (pendiente, atendido o descartado), quién lo resolvió y cuándo. |

Los demás modelos de V1 (Planta, TipoActividad, Material, OpcionHuerto, EventoLunar, Comunidad, Miembro, PlantaHuerto, MarcaMaterial y Actividad) no cambian.

## Restricciones nuevas

- **Huerto:**
  - latitud y longitud son ambas nulas o ambas informadas, dentro del rango −5,1 a 1,7 y −92,1 a −75,1;
  - `validacion_estado` solo toma los tres valores definidos.

  Ambas son restricciones de base de datos (`CheckConstraint`) además de la validación del formulario.
- **RevisionHuerto:**
  - el motivo es obligatorio cuando el estado es rechazado;
  - autor y fecha siempre se informan;
  - la referencia al huerto y al autor usa `PROTECT`.
- **Reporte:**
  - tiene exactamente uno de tema o respuesta;
  - una cuenta no repite un reporte de la misma publicación, mediante restricciones únicas condicionales para (usuario, tema) y (usuario, respuesta), como en V1.
- **Publicación oculta:** motivo, autor y fecha se informan juntos (`CheckConstraint`).
- **Autores:** los autores de publicaciones, revisiones y reportes usan `PROTECT`, para que la historia no se pierda al intentar borrar una cuenta.
- **Archivos de imagen:**
  - se guardan bajo `media/foro/AAAA/MM/` con un nombre `uuid4` y extensión `.jpg` o `.png`;
  - el nombre original nunca se usa.

## Datos fijos en el código

Se conserva el enfoque de V1. Los cambios son tres:

- `catalogo/datos/luna.py` añade los eventos principales de USNO de enero a marzo de 2027. `cargar_catalogo` los crea por código estable sin tocar lo existente.
- `comunidades/provincias.py` define las 24 provincias como opciones de Django, con código y nombre.
- `cuentas/aviso.py` reúne los tres textos legales con su versión: aviso de datos 2.0, términos 1.0 y reglas del foro 1.0. Cambiar un texto exige subir su versión, lo que obliga a aceptarlo de nuevo.

## Servicios de cada módulo

| Archivo | Funciones que concentra |
| --- | --- |
| cuentas/servicios.py | Lo de V1, más guardar las tres aceptaciones y consultar las que están pendientes para una cuenta. |
| cuentas/permisos.py (nuevo) | `es_msp(usuario)` y el decorador `msp_requerido`, que lanza `PermissionDenied` (403). |
| cuentas/middleware.py (nuevo) | `AceptacionesPendientesMiddleware`: si faltan aceptaciones vigentes, redirige a la pantalla de aceptación. Solo deja pasar esa pantalla, los textos legales, el cierre de sesión y los archivos estáticos y subidos. |
| cuentas/management/commands/crear_cuenta_msp.py (nuevo) | Crea una cuenta MSP. Pide la contraseña sin mostrarla y la valida con los validadores de Django. No acepta la contraseña como argumento. |
| catalogo/servicios.py | Lo de V1, más `fuentes_del_producto()`, que agrupa las fuentes de fichas, fotos, guías, calendario, MSP y mapa. |
| comunidades/ubicacion.py (nuevo) | `validar_coordenadas(latitud, longitud)`: función pura, sin base de datos, que exige ambas o ninguna y el rango del Ecuador. |
| comunidades/servicios.py | Lo de V1. `configurar_huerto` compara los campos de configuración antes y después: si hubo un cambio real, actualiza `configuracion_actualizada` y, si el huerto no estaba pendiente, lo deja pendiente y crea la revisión. Nuevas `registrar_revision(...)`, que solo usa `supervision`, y `rechazar_si_es_msp(actor)`, para que el MSP no cree ni se una a comunidades. |
| actividades/servicios.py | Lo de V1. Nuevas `ranking_nacional()` y `ranking_de_comunidad(usuario)` con `annotate(Sum(...))` sobre las actividades activas. Nueva `resumen_para_supervision(huerto)`, que reutiliza el cálculo de `obtener_resumen_huerto` sin exigir membresía y solo la llama `supervision` después de `msp_requerido`. |
| supervision/servicios.py (nuevo) | `listar_huertos(msp, provincia, estado, pagina)`, `ficha_huerto(msp, huerto_id)` y `revisar_huerto(msp, huerto_id, decision, motivo, configuracion_vista)`. |
| mapa/servicios.py (nuevo) | `huertos_para_mapa(usuario)`: aplica la visibilidad por perfil, quita dirección y contacto, redondea las coordenadas ajenas a 2 decimales y devuelve una lista de diccionarios lista para `json_script`. |
| foro/servicios.py (nuevo) | `crear_tema`, `responder`, `listar_temas(pagina)` y `obtener_tema(usuario, tema_id)`, que aplica las reglas de lo oculto. |
| foro/imagenes.py (nuevo) | `procesar_imagen(archivo)`: valida tamaño, tipo real y dimensiones; reduce, quita metadatos, vuelve a codificar y devuelve un archivo con nombre `uuid4`. |
| foro/moderacion.py (nuevo) | `reportar`, `reportes_pendientes`, `ocultar`, `restaurar` y `descartar_reportes`. Todas exigen MSP, salvo `reportar`. |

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
- La vista del mapa nunca coloca en el HTML la dirección, el contacto ni los nombres de personas. Las coordenadas ajenas ya llegan redondeadas desde `huertos_para_mapa`. Las pruebas comprueban el contenido de la respuesta, no solo la pantalla.

## Foro, imágenes y moderación

- El texto se muestra con el autoescape de Django y el filtro `linebreaksbr`. No se usa `safe` ni se interpreta formato.
- `procesar_imagen`:
  1. Rechaza archivos de más de 2 MB antes de abrirlos.
  2. Abre la imagen con Pillow y la verifica.
  3. Exige formato JPEG o PNG y como máximo 4000 × 4000 píxeles, para evitar imágenes gigantes.
  4. Corrige la orientación, reduce a 1600 píxeles en el lado mayor y guarda una copia nueva sin metadatos.

  Un archivo con extensión `.jpg` que no es una imagen se rechaza con un mensaje claro.
- En desarrollo, `huertos/urls.py` sirve `MEDIA_URL` solo si `DEBUG` está activo. En el despliegue, PythonAnywhere sirve `/media/` como archivos estáticos.
- La moderación no borra filas ni archivos. `ocultar` y `restaurar` actualizan la publicación y atienden sus reportes pendientes en una sola transacción.

## Permisos por perfil

| Acción | Anónimo | Participante | Responsable | MSP |
| --- | --- | --- | --- | --- |
| Registro e inicio de sesión | Sí | — | — | — |
| Funciones de V1 de su comunidad | No | Sí (V1) | Sí (V1) | No |
| Configurar y ubicar el huerto | No | No | Sí | No |
| Panel, ficha y revisión de huertos | No | No (403) | No (403) | Sí |
| Mapa | No | Validados y el suyo | Validados y el suyo | Todos |
| Rankings | No | Sí | Sí | Nacional |
| Foro: leer, publicar y reportar | No | Sí | Sí | Sí |
| Foro: ocultar, restaurar y descartar | No | No (403) | No (403) | Sí |
| Catálogo, guía, calendario y fuentes | No | Sí | Sí | Sí |
| Crear o unirse a una comunidad | No | Si no tiene | — | No |

`huertos/tests.py` recorre todas las rutas de V2 con los cuatro perfiles y comprueba la respuesta esperada: redirección al acceso, 200, 403 o 404.

## Configuración por entorno

`settings.py` lee todo lo que cambia entre el computador y el servidor desde variables de entorno. Nada secreto entra en Git.

| Variable | Desarrollo | Despliegue | Uso |
| --- | --- | --- | --- |
| `DJANGO_SECRET_KEY` | Clave local (README) | Clave propia del servidor | Firma de sesiones y CSRF. |
| `DJANGO_DEBUG` | `1` | `0` | Con `0` se activan las cookies `Secure`, HSTS de 3600 s y las páginas de error propias. |
| `DJANGO_ALLOWED_HOSTS` | Vacío o las IP de la red | `<cuenta>.pythonanywhere.com` | Hosts permitidos. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Vacío | `https://<cuenta>.pythonanywhere.com` | Origen de los formularios en HTTPS. |
| `DJANGO_SSL_REDIRECT` | `0` | `1` solo si el servidor informa el protocolo | Si PythonAnywhere no envía `X-Forwarded-Proto`, la redirección a HTTPS se hace con su opción *Force HTTPS* y esta variable queda en `0`. Bryan lo comprueba el 1 de diciembre. |
| `DEMO_PASSWORD` | Opcional | Solo al ejecutar `crear_demo.py` | Contraseña de las cuentas ficticias del despliegue. No se guarda en el repositorio; se comunica en el informe. |

Se añaden `STATIC_ROOT = staticfiles/` para `collectstatic`, y `MEDIA_ROOT = media/` con `MEDIA_URL = /media/`. `media/` se añade a `.gitignore`.

`manage.py check --deploy` debe quedar sin advertencias. Las que dependen del dominio compartido `pythonanywhere.com` se justifican en `docs/v2/despliegue.md`: HSTS para subdominios, *preload* y, si corresponde, la redirección hecha por la plataforma.

## Despliegue en PythonAnywhere

- **Estructura:** el repositorio se clona en `/home/<cuenta>/repositorio-huertos` y el proyecto Django está en `codigo/`. El entorno virtual usa la versión de Python acordada. El archivo WSGI de PythonAnywhere define las variables de entorno.
- **Archivos estáticos y subidos:** se mapea `/static/` a `codigo/staticfiles` y `/media/` a `codigo/media`, y se activa *Force HTTPS*.
- **Redespliegue** (Juan, documentado en `docs/v2/despliegue.md`):
  1. Copiar `db.sqlite3` a `copias/db-AAAAMMDD-HHMM.sqlite3`.
  2. `git pull --ff-only`.
  3. `pip install -r requirements.txt`.
  4. `migrate`.
  5. `cargar_catalogo`.
  6. `collectstatic --noinput`.
  7. *Reload* de la aplicación web.
  8. Prueba de humo: acceso, Mi huerto, mapa, foro y panel MSP.
- **Restauración:** consiste en copiar de vuelta la base respaldada y hacer *Reload*. Se prueba una vez (CP-19).
- **Límites del plan gratuito:**
  - 512 MB de disco, por lo que las imágenes se reducen;
  - CPU diaria limitada;
  - la aplicación se renueva cada mes con el botón *Run until 1 month from today* de la pestaña **Web**; Juan la renueva el 15 de diciembre y de nuevo a inicios de enero mientras dure la evaluación;
  - los archivos de `/media/` son públicos para quien conozca su dirección.

## Pruebas y medición de calidad

- Django `TestCase` y `manage.py test` comprueban las reglas: permisos por perfil, coordenadas, vuelta a pendiente, revisión desactualizada, visibilidad del mapa, redondeo, rankings con empates y anulaciones, foro, imágenes válidas e inválidas generadas con Pillow dentro de la prueba, reportes únicos y moderación.
- Las comprobaciones de escalabilidad usan `assertNumQueries` en el panel, el mapa, los rankings y la lista del foro, con 2 y con 10 registros.
- La cobertura se mide con coverage.py sobre las siete aplicaciones (meta ≥ 80 % de líneas). Ruff se ejecuta sin errores.
- La accesibilidad se mide con Lighthouse en Chrome sobre las ocho pantallas de RC-05.
- Los veinte casos manuales (CP-01 a CP-20) y sus resultados están en `docs/v2/pruebas/resultados.md`. Las métricas de calidad están en `docs/v2/pruebas/calidad.md`.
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
|-- .gitignore                # añade media/
|-- codigo/                   # código de la versión 2 (V1: etiqueta v1.0)
|   |-- manage.py; requirements.txt; requirements-dev.txt; pyproject.toml
|   |-- huertos/              # settings, urls, views, wsgi, asgi, tests (matriz de acceso)
|   |-- cuentas/              # models, forms, servicios, views, urls, tests, aviso
|   |   |-- permisos.py; middleware.py
|   |   `-- management/commands/crear_cuenta_msp.py
|   |-- catalogo/             # V1 + fuentes; datos/luna.py hasta marzo de 2027
|   |-- comunidades/          # V1 + provincias.py, ubicacion.py, RevisionHuerto
|   |-- actividades/          # V1 + rankings y resumen_para_supervision
|   |-- supervision/          # forms, servicios, views, urls, tests
|   |-- mapa/                 # servicios, views, urls, tests (sin modelos)
|   |-- foro/                 # models, forms, servicios, imagenes, moderacion, views, urls, tests
|   |-- templates/
|   |   |-- base.html; base_acceso.html; 403.html; 404.html; 500.html
|   |   |-- componentes/      # V1 + estado_validacion, publicacion, paginacion, confirmacion
|   |   |-- cuentas/          # V1 + aceptar_condiciones.html; registro con tres casillas
|   |   |-- catalogo/         # V1 + fuentes.html
|   |   |-- comunidades/      # V1; configurar_huerto con bloque de ubicación
|   |   |-- actividades/      # V1 + ranking.html
|   |   |-- supervision/panel.html; ficha_huerto.html; revisar.html
|   |   |-- mapa/mapa.html
|   |   `-- foro/lista.html; tema.html; nuevo_tema.html; reportar.html; reportes.html; moderar.html
|   |-- static/
|   |   |-- vendor/bootstrap/; vendor/leaflet/   # Leaflet 1.9.4 local
|   |   |-- js/ubicacion.js; js/mapa.js
|   |   |-- css/estilos.css; img/plantas/; img/marca/  # logotipo y favicon
|   `-- scripts/crear_demo.py  # escenario ficticio V2
`-- docs/
    |-- v1/                   # sin cambios
    `-- v2/
        |-- 01_Alcance_V2_Huertos_Medicinales.md
        |-- 02_Arquitectura_V2_Django.md
        |-- 03_Plan_de_trabajo_V2.md
        |-- despliegue.md     # pasos, redespliegue, respaldo y advertencias justificadas
        |-- demo.md           # escenario ficticio y recorrido del video
        |-- diseno/           # bocetos, guía de estilo y capturas V2
        |-- pruebas/resultados.md; pruebas/calidad.md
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
- Django, transacciones y SQLite: https://docs.djangoproject.com/en/5.2/topics/db/transactions/ ; https://docs.djangoproject.com/en/5.2/ref/databases/#sqlite-notes
- PythonAnywhere, desplegar un proyecto Django: https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/
- Leaflet 1.9.4: https://leafletjs.com/reference.html
- OpenStreetMap, política de teselas: https://operations.osmfoundation.org/policies/tiles/
- MDN, API de geolocalización: https://developer.mozilla.org/es/docs/Web/API/Geolocation_API
- Pillow: https://pillow.readthedocs.io/
- coverage.py: https://coverage.readthedocs.io/ ; Ruff: https://docs.astral.sh/ruff/
- Eventos lunares, USNO: https://aa.usno.navy.mil/data/MoonPhases
