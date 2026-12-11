# Huertos - Nova Alexandria - Versión 2

Aplicación web educativa para fomentar huertos medicinales comunitarios en Ecuador.

- Las comunidades configuran y ubican su huerto, lo ven dibujado como gemelo digital y eligen plantas del catálogo.
- Registran las actividades del ciclo con foto de evidencia, según los saberes ancestrales y el calendario lunar.
- Ganan puntos, niveles, insignias y un lugar en los rankings.
- El Ministerio de Salud Pública (MSP) valida los huertos, gestiona el catálogo general de plantas y modera un foro común, en el que cada tema sobre una planta recibe una respuesta automática con su ficha.

Proyecto de **Calidad de Software (ISWD652, período 2026B)**.

- EPN - 2026B
- GR1SW
- Integrantes: Domenica Astudillo, Bryan Ayala, Fernando Carrera, Guillermo Cevallos, Juan Chugá, Matthew Redin

| Enlace | Dirección |
|---|---|
| Producto desplegado | <https://huertosnova.pythonanywhere.com> |
| Repositorio | <https://github.com/NovaAlexandriaEPN/repositorio-huertos> |
| Documentación V2 | [`docs/v2/`](docs/v2/) |
| Código de la versión 1 | Etiqueta [`v1.0`](https://github.com/NovaAlexandriaEPN/repositorio-huertos/tree/v1.0) |
| Carpeta compartida del equipo | [Documentación en OneDrive](https://epnecuador-my.sharepoint.com/:f:/r/personal/juan_chuga_epn_edu_ec/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Fjuan%5Fchuga%5Fepn%5Fedu%5Fec%2FDocuments%2FCalidad%20de%20Software&share=cgpAPIBlWcTlRoYB2Hgn%2DozUEgUC0pr97Omw7s%5F5ECGaECVdCA) |

> **Todos los comandos de `manage.py` se ejecutan dentro de la carpeta `codigo/`**, con el
> Python del entorno virtual de la raíz: `& ..\.venv\Scripts\python.exe manage.py ...`.

---

## Estado actual del proyecto

Estado al 10 de diciembre de 2026. `main` integra los hitos H1 a H4 del
[plan de trabajo V2](docs/v2/03_Plan_de_trabajo_V2.md):

- **H1–H2:**
  - perfil MSP y su comando;
  - aceptación de términos, aviso de datos y reglas del foro;
  - ubicación del huerto con mapa;
  - foro con imágenes;
  - rankings;
  - panel y ficha del MSP;
  - calendario lunar hasta marzo de 2027.
- **H3:**
  - validación de huertos por el MSP y vuelta a pendiente;
  - mapa del Ecuador;
  - respuesta automática con la ficha;
  - gestión del catálogo por el MSP.
- **H4:**
  - gemelo digital;
  - insignias;
  - fotos de evidencia en las actividades;
  - reportes y moderación del foro;
  - página de fuentes.

Medidas sobre `main`:

| Medida | Valor | Línea base V1 |
|---|---|---|
| Pruebas automáticas | 597 correctas | 188 |
| Cobertura de líneas (coverage.py) | 97,2 % | 92,3 % |
| Hallazgos de Ruff en todo el código | 122, todos en 8 archivos que vienen de V1 | 182 |
| Catálogo cargado | 18 fichas, 13 guías, 23 opciones, 18 materiales y 29 eventos lunares (101 registros) | 89 registros |

**Pendiente:**
- para H5 (13 de diciembre, congelación del código): escenario de demostración V2 (G5) y
  revisión de accesibilidad y diseño (D4);
- del 14 al 16 de diciembre: ejecución formal de los casos CP-01 a CP-23.

Las pruebas automáticas son comprobaciones de desarrollo y no reemplazan los casos formales.

### Capturas

Tomadas en local con datos ficticios.

| Mi huerto con el estado de validación | Gemelo digital del huerto |
|---|---|
| ![Mi huerto con la validación del MSP](docs/v2/capturas/mi_huerto.jpg) | ![Gemelo digital con suelo, cerca, zona en tierra y plantas](docs/v2/capturas/gemelo.jpg) |
| **Mapa de huertos del Ecuador** | **Respuesta automática del foro** |
| ![Mapa con OpenStreetMap y el huerto validado](docs/v2/capturas/mapa.jpg) | ![Respuesta automática con usos, contraindicaciones y fuentes de la menta](docs/v2/capturas/foro_respuesta_automatica.jpg) |
| **Panel de huertos del MSP** | |
| ![Panel del MSP con filtros y estado de cada huerto](docs/v2/capturas/panel_msp.jpg) | |

---

## Contenido

1. [Tecnologías y versiones](#1-tecnologías-y-versiones)
2. [Requisitos previos](#2-requisitos-previos)
3. [Instalación paso a paso](#3-instalación-paso-a-paso)
4. [Uso diario](#4-uso-diario)
5. [Pruebas y medición de calidad](#5-pruebas-y-medición-de-calidad)
6. [Arquitectura](#6-arquitectura)
7. [Estructura del proyecto](#7-estructura-del-proyecto)
8. [Reglas de trabajo con Git](#8-reglas-de-trabajo-con-git)
9. [Base de datos de demostración](#9-base-de-datos-de-demostración)
10. [Documentación](#10-documentación)

---

## 1. Tecnologías y versiones

| Pieza | Versión | Notas |
|---|---|---|
| Python | **3.13.14** en desarrollo, 3.13.1 en PythonAnywhere | Todo el equipo usa el mismo parche. La diferencia con el servidor es solo de parche. |
| Django | **5.2.18 (LTS)** | Fijado exactamente en `codigo/requirements.txt`. |
| Pillow | **13.0.0** | Valida, reduce y limpia las fotos del foro, de las evidencias y del catálogo. |
| Base de datos | SQLite | Incluida en Python. Transacciones `IMMEDIATE`, espera de 5 s. |
| tzdata | 2026.5 | Zona horaria `America/Guayaquil` en Windows. |
| Interfaz | Plantillas Django + Bootstrap 5.3.8 + CSS local | JavaScript solo en el configurador y el mapa, siempre como mejora. |
| Mapa | Leaflet 1.9.4 local + teselas de OpenStreetMap | El fondo del mapa necesita internet; sin él queda la lista de huertos. |
| Pruebas | Django `TestCase` + `manage.py test` | `tests.py` por aplicación y `tests_<función>.py` para funciones en aplicaciones ajenas. |
| Calidad | coverage.py **7.18.0** y Ruff **0.17.6** | Fijados en `codigo/requirements-dev.txt`; configuración en `codigo/pyproject.toml`. |
| Despliegue | PythonAnywhere (plan gratuito) | Detalle en [`docs/v2/despliegue.md`](docs/v2/despliegue.md). |
| Control de versiones | Git y GitHub | Organización NovaAlexandriaEPN. |

## 2. Requisitos previos

- Windows 10/11 con PowerShell.
- **Git** instalado (`git --version`).
- **Python 3.13.14**. Comprueba que el lanzador `py` lo encuentra:

  ```powershell
  py -0p
  py -3.13 --version
  ```

  Debe aparecer `Python 3.13.14`. Si no está instalado, descárgalo desde
  <https://www.python.org/downloads/windows/> (marca *Add python.exe to PATH*) o usa
  el administrador de instalaciones de Python con `py install 3.13`.

> Si tienes otra versión (por ejemplo 3.14) instalada, no importa: el entorno virtual se crea
> explícitamente con `py -3.13`.

## 3. Instalación paso a paso

Todos los comandos se ejecutan en **PowerShell**. Los pasos 3.2 a 3.4 se ejecutan en la raíz del
repositorio y, desde el 3.5, dentro de `codigo/`.

### 3.1 Clonar el repositorio

```powershell
git clone https://github.com/NovaAlexandriaEPN/repositorio-huertos.git
Set-Location -LiteralPath .\repositorio-huertos
```

### 3.2 Crear el entorno virtual

```powershell
py -3.13 -m venv .venv
& .\.venv\Scripts\python.exe --version
```

Debe mostrar `Python 3.13.14`. Los comandos de esta guía llaman directamente al Python de
`.venv`; no necesitan activar el entorno ni cambiar la política de ejecución de PowerShell.

### 3.3 Instalar dependencias

`requirements-dev.txt` incluye las dependencias del producto (`requirements.txt`: Django,
Pillow, tzdata y asgiref) y añade coverage y Ruff para medir la calidad:

```powershell
& .\.venv\Scripts\python.exe -m pip install -r codigo\requirements-dev.txt
& .\.venv\Scripts\python.exe -m pip check
```

`pip check` debe decir `No broken requirements found.`. En el servidor solo se instala
`requirements.txt`.

### 3.4 Clave secreta (`DJANGO_SECRET_KEY`)

`codigo/huertos/settings.py` lee la clave de la variable de entorno `DJANGO_SECRET_KEY` y se
niega a arrancar sin ella. **Cada integrante genera su propia clave local, la conserva y nunca
la sube a Git.** Esto se hace **una sola vez** por computador y **antes de `migrate`**.

```powershell
# Reutilizar la clave del usuario de Windows si ya existe.
$claveHuertosLocal = [Environment]::GetEnvironmentVariable('DJANGO_SECRET_KEY', 'User')
if ([string]::IsNullOrWhiteSpace($claveHuertosLocal)) {
    $claveHuertosLocal = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo generar la clave local.' }
    [Environment]::SetEnvironmentVariable('DJANGO_SECRET_KEY', $claveHuertosLocal, 'User')
}
$env:DJANGO_SECRET_KEY = $claveHuertosLocal
Remove-Variable claveHuertosLocal
```

Comprueba que está cargada en esta terminal:

```powershell
[bool]$env:DJANGO_SECRET_KEY  # Debe mostrar True, sin imprimir la clave.
```

> No cambies la clave después de crear datos: las sesiones iniciadas dejarían de ser válidas.

### 3.5 Crear la base de datos y cargar el catálogo

Desde aquí, los comandos se ejecutan dentro de `codigo/`. Por eso el Python del entorno se llama
con `..\.venv`:

```powershell
Set-Location .\codigo
& ..\.venv\Scripts\python.exe manage.py check
& ..\.venv\Scripts\python.exe manage.py migrate
& ..\.venv\Scripts\python.exe manage.py cargar_catalogo
```

`migrate` crea las tablas de las siete aplicaciones. En una base nueva, `cargar_catalogo` crea
101 registros: 18 fichas, 13 guías, 23 opciones del huerto, 18 materiales y 29 eventos lunares
(de septiembre de 2026 a marzo de 2027). Muestra una línea por modelo, por ejemplo:

```text
Planta: entregados 18, nuevos 18, ya existían 0 (0 con contenido distinto), en la base 18.
```

- **nuevos**: códigos que no existían y se crearon ahora.
- **ya existían**: códigos que se conservaron sin modificar.
- **con contenido distinto**: códigos existentes cuyo contenido no coincide con el archivo
  Python. No se sobrescriben: así se conservan las ediciones que el MSP hace en el catálogo.
  Para ver cuáles son, ejecuta `& ..\.venv\Scripts\python.exe manage.py cargar_catalogo -v 2`.

Repetir la carga no duplica registros ni toca cuentas, comunidades, huertos o actividades. Git
actualiza los archivos, pero no el contenido de SQLite: con una base de una versión anterior,
ejecuta `migrate` y `cargar_catalogo` después de cada `git pull`.

### 3.6 Levantar el servidor

```powershell
& ..\.venv\Scripts\python.exe manage.py runserver
```

Abrir <http://127.0.0.1:8000/>. Sin sesión lleva al inicio de sesión; el enlace «Crear cuenta»
permite registrarse aceptando los términos, el aviso de datos y las reglas del foro. Detener el
servidor con `Ctrl + C`.

En desarrollo (`DJANGO_DEBUG=1`, el valor por defecto) Django sirve también las fotos subidas
desde `codigo/media/`.

### 3.7 Abrir la aplicación desde otro dispositivo de la red

El celular u otro computador deben estar conectados a **la misma red** que el computador que
ejecuta el servidor. Ejecuta este bloque cada vez que cambies de red: detecta las direcciones IP
de la red actual, las permite en Django y muestra la dirección que debes abrir.

```powershell
# 1. Permitir en Django las direcciones IPv4 de este computador en la red actual.
$ipsHuertos = Get-NetIPAddress -AddressFamily IPv4 -AddressState Preferred |
    Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' }
$env:DJANGO_ALLOWED_HOSTS = $ipsHuertos.IPAddress -join ','

# 2. Elegir la conexión con salida a la red, para mostrar la dirección correcta.
$rutaHuertos = Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue |
    Sort-Object { $_.RouteMetric + (Get-NetIPInterface -InterfaceIndex $_.ifIndex -AddressFamily IPv4).InterfaceMetric } |
    Select-Object -First 1
$ipRedHuertos = ($ipsHuertos | Where-Object InterfaceIndex -eq $rutaHuertos.ifIndex | Select-Object -First 1).IPAddress
if ($ipRedHuertos) { "Abre en el celular: http://${ipRedHuertos}:8000/" } else { 'No se detectó una red conectada.' }

# 3. Escuchar en todas las interfaces, no solo en 127.0.0.1.
& ..\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

Abre en el celular la dirección que muestra el bloque, por ejemplo `http://192.168.100.70:8000/`.
`DJANGO_ALLOWED_HOSTS` solo dura mientras esté abierta esta terminal. «Usar mi ubicación» del
configurador necesita HTTPS o `localhost`, así que en el celular por la red local se ubica el
huerto con un clic en el mapa o escribiendo las coordenadas.

Si el celular no carga la página:

- **Firewall de Windows.** La primera vez que el servidor escucha en `0.0.0.0`, Windows pregunta si
  Python puede comunicarse en la red: permítelo en **redes privadas**.
- **Perfil de red.** En el perfil **Público**, Windows bloquea las conexiones entrantes. Revisa el
  perfil con `Get-NetConnectionProfile` y, si es una red de confianza, cámbialo a **Privado**.
- **Red que aísla dispositivos.** Algunas redes institucionales o públicas no permiten que los
  dispositivos se vean entre sí. En ese caso, conecta el computador a la zona Wi-Fi del celular.

> Con `0.0.0.0`, cualquier persona en la misma red puede abrir la aplicación, que corre en modo
> depuración. Úsalo solo en redes de confianza y detén el servidor con `Ctrl + C` al terminar.

## 4. Uso diario

Cada vez que abras una terminal nueva, en la raíz del repositorio:

```powershell
git branch --show-current
git pull --ff-only
$env:DJANGO_SECRET_KEY = [Environment]::GetEnvironmentVariable('DJANGO_SECRET_KEY', 'User')
if (-not $env:DJANGO_SECRET_KEY) { throw 'Configura la clave siguiendo la sección 3.4.' }
& .\.venv\Scripts\python.exe -m pip install -r codigo\requirements-dev.txt   # si cambiaron las dependencias
Set-Location .\codigo
& ..\.venv\Scripts\python.exe manage.py migrate                             # si hay migraciones nuevas
& ..\.venv\Scripts\python.exe manage.py cargar_catalogo                     # si cambiaron los datos fijos
& ..\.venv\Scripts\python.exe manage.py runserver
```

`--ff-only` detiene la actualización si las ramas han divergido y necesitan una integración.

### Variables de entorno

| Variable | Obligatoria | Valor por defecto | Uso |
|---|---|---|---|
| `DJANGO_SECRET_KEY` | Sí | - | Clave secreta (sección 3.4). Sin ella la aplicación no arranca. |
| `DJANGO_DEBUG` | No | `1` | `0` desactiva la depuración y activa cookies `Secure`, HSTS y las páginas de error propias. |
| `DJANGO_ALLOWED_HOSTS` | No | vacío | Hosts extra separados por comas (`localhost` y `127.0.0.1` ya están). |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | No | vacío | Orígenes HTTPS de confianza para los formularios, en el despliegue. |
| `DJANGO_SSL_REDIRECT` | No | `0` | `1` redirige a HTTPS desde Django; en PythonAnywhere queda en `0` porque lo hace *Force HTTPS*. |

## 5. Pruebas y medición de calidad

### 5.1 Comprobaciones previas

Dentro de `codigo/`:

```powershell
& ..\.venv\Scripts\python.exe manage.py check                       # configuración
& ..\.venv\Scripts\python.exe -m pip check                          # dependencias
& ..\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run   # que no falten migraciones
```

`makemigrations --check` debe decir `No changes detected`: si un cambio de modelo no trae su
migración, falla.

### 5.2 Pruebas automáticas

```powershell
& ..\.venv\Scripts\python.exe manage.py test                 # todas (597 al 10 de diciembre)
& ..\.venv\Scripts\python.exe manage.py test foro            # una aplicación
& ..\.venv\Scripts\python.exe manage.py test foro.tests_automatica   # un archivo
& ..\.venv\Scripts\python.exe manage.py test -v 2            # con el nombre de cada prueba
```

Las pruebas usan una base temporal y no modifican `db.sqlite3`. Para escribir pruebas nuevas:

- **Funciones en aplicaciones ajenas.** Si tu función añade pruebas en una aplicación de otra
  persona, van en su propio archivo `tests_<función>.py` (por ejemplo
  `actividades/tests_insignias.py`). Django los encuentra solo.
- **Cuentas que inician sesión.** Desde J4, una cuenta con sesión que no aceptó las versiones
  vigentes de los textos legales va a la pantalla de aceptación. Si una prueba crea cuentas con
  `create_user` e inicia sesión, márcalas con `con_aceptaciones_vigentes()` de
  `cuentas/pruebas.py`:

  ```python
  from cuentas.pruebas import con_aceptaciones_vigentes

  usuario = con_aceptaciones_vigentes(Usuario.objects.create_user(...))
  ```

- **Consultas a la base.** Las listas que crecen (panel, mapa, rankings, foro, fuentes) se
  prueban con `assertNumQueries` o `CaptureQueriesContext`, con 2 y con 10 registros (RC-14).

### 5.3 Cobertura

```powershell
& ..\.venv\Scripts\python.exe -m coverage run manage.py test
& ..\.venv\Scripts\python.exe -m coverage report
```

La configuración está en `codigo/pyproject.toml`: mide las aplicaciones del dominio y omite
migraciones, `manage.py`, `wsgi.py`, `asgi.py` y `scripts/`. El informe muestra las líneas sin
cubrir de cada archivo. La meta es ≥ 80 % por aplicación (RC-12). Los archivos `.coverage` y
`htmlcov/` no se suben a Git.

### 5.4 Ruff

```powershell
& ..\.venv\Scripts\python.exe -m ruff check .                      # todo el código
& ..\.venv\Scripts\python.exe -m ruff check foro\servicios.py      # solo lo que tocaste
& ..\.venv\Scripts\python.exe -m ruff check foro\servicios.py --fix # corrige lo automático
```

Reglas en `codigo/pyproject.toml`: errores de estilo y de código, orden de imports, nombres,
modernización, reglas de Django y docstring obligatorio en las funciones públicas de los
`servicios.py`. Líneas de hasta 120 caracteres; se excluyen las migraciones. **Cada PR deja sin
hallazgos los archivos que toca.**

### 5.5 Seguridad del despliegue

```powershell
$env:DJANGO_DEBUG = '0'; & ..\.venv\Scripts\python.exe manage.py check --deploy; Remove-Item Env:DJANGO_DEBUG
```

Con la clave real solo deben quedar W005, W008 y W021, justificadas por el dominio compartido de
PythonAnywhere en [`docs/v2/despliegue.md`](docs/v2/despliegue.md#9-seguridad-y-advertencias-de-check---deploy).
Con una clave local corta puede aparecer también W009.

### 5.6 Pruebas manuales

Los 23 casos CP-01 a CP-23, con datos, pasos y resultado esperado, están en
[`docs/v2/pruebas/resultados.md`](docs/v2/pruebas/resultados.md). Cada ejecutor registra el
resultado obtenido (aprobado, fallido o bloqueado), la evidencia y los defectos con su severidad.
Nadie ejecuta los casos de su propio código.

## 6. Arquitectura

Es una sola aplicación Django en un repositorio. El navegador envía peticiones y formularios,
Django los procesa, consulta o guarda en SQLite y devuelve páginas HTML generadas en el servidor.

| Módulo | Responsabilidad | Depende de |
|---|---|---|
| `cuentas` | Usuario, registro, sesión, perfil y consentimiento | Autenticación de Django |
| `catalogo` | Plantas, guías, opciones, materiales y eventos lunares | Ningún módulo del dominio |
| `comunidades` | Comunidad, miembros, huerto, selección de plantas y materiales disponibles | `cuentas` y `catalogo` |
| `actividades` | Registro, historial, anulación, puntos, progreso y maestro | Los tres anteriores |

**Los módulos inferiores no importan `actividades`.** Una solicitud sigue este recorrido:
`urls.py` elige la vista, el formulario valida los campos básicos, `servicios.py` resuelve
permisos y reglas y guarda con el ORM, y la vista redirige o muestra los errores. Los cálculos
de nivel y porcentaje están en `actividades/reglas.py`, sin acceso a la base de datos.

Reglas que conviene tener presentes al modificar el código:

- Puntos, nivel, estado y progreso no se guardan como totales: se calculan desde las actividades
  activas. Cada actividad conserva sus puntos, así que cambiar el catálogo no altera el historial.
- El sistema exige 15 días entre preparación y siembra, y 10 entre el inicio del secado y el
  empaquetado. Las horas y fases lunares son recomendaciones y no bloquean el registro.
- Todas las pantallas requieren sesión, salvo registro e inicio de sesión. Las escrituras usan
  POST con CSRF, y el servidor comprueba comunidad y permiso en cada lectura y escritura.
- La fecha de nacimiento y el género solo los consulta su titular.
- Una cuenta pertenece a una sola comunidad y cada comunidad tiene un solo huerto.

Los diagramas de arquitectura, datos y estados de una planta están en `docs/v1/diseno/`.

### Interfaz

Las pantallas usan plantillas de Django, Bootstrap 5.3.8 local y una hoja de estilos propia, sin
JavaScript ni recursos de internet. Las capturas se tomaron con la base de demostración.

![Mi huerto de Huerto Medicinal Los Aromos](docs/v1/diseno/mi_huerto_aplicacion.png)

*Mi huerto: avance del huerto, puntos y nivel, accesos del responsable, tarjetas de cada planta
con su estado y porcentaje, y siguientes acciones.*

![Ficha del romero en el catálogo](docs/v1/diseno/ficha_planta_aplicacion.png)

*Ficha de planta: foto local con autor, licencia y fuente, identificación, distribución en Ecuador
y clasificación ancestral.*

El detalle del diseño está en [`docs/v1/diseno/README.md`](docs/v1/diseno/README.md).

## 7. Estructura del proyecto

```text
repositorio-huertos/
|-- README.md; .gitignore
|-- .venv/                     # entorno virtual local (fuera de Git)
|-- codigo/                    # código de la versión 2 (V1: etiqueta v1.0)
|   |-- manage.py; requirements.txt
|   |-- huertos/               # settings.py, urls.py, views.py, wsgi.py, asgi.py
|   |-- cuentas/               # models, forms, servicios, views, urls, tests, aviso
|   |-- catalogo/              # models, servicios, views, urls, tests
|   |   |-- datos/             # fichas, guías, opciones, materiales y luna (Python)
|   |   |-- management/commands/cargar_catalogo.py
|   |   `-- templatetags/presentacion.py
|   |-- comunidades/           # models, forms, servicios, views, urls, tests, checks
|   |-- actividades/           # models, forms, servicios, views, urls, tests
|   |   `-- reglas.py          # nivel y porcentaje sin consultas
|   |-- templates/             # base.html, base_acceso.html, componentes/ y una carpeta por módulo
|   |-- static/                # vendor/bootstrap/, css/estilos.css, img/plantas/
|   |-- scripts/               # preparación del escenario ficticio de demostración
|   |   `-- crear_demo.py
|   `-- db.sqlite3; copias/    # base local y respaldos (fuera de Git)
`-- docs/
    |-- v1/                    # alcance, arquitectura, plan y guion de demo
    |   |-- aportes/           # textos de cada integrante para el informe
    |   |-- diseno/            # diseño de la interfaz, bocetos, capturas y diagramas
    |   |-- implementacion/    # guías de implementación y revisión de integración
    |   `-- pruebas/           # casos de prueba y resultados
    `-- v2/                    # alcance, arquitectura y plan de la versión 2
```

Cada aplicación incluye además `__init__.py`, `apps.py` y `migrations/`.

## 8. Reglas de trabajo con Git

- Cada integrante trabaja en su rama; las funcionalidades no se desarrollan directamente en
  `main`. Los cambios llegan a `main` mediante pull request.
- Antes de guardar o publicar trabajo, comprueba la rama con `git branch --show-current`.
- Para traer lo último de `main` a tu rama:

  ```powershell
  git fetch origin
  git merge origin/main
  ```

- **Nunca** se suben: `.venv/`, `db.sqlite3`, copias de la base de demo, claves ni archivos `.env`
  (ya están en `.gitignore`).
- Cada cambio de modelo incluye **su migración**. Los cambios de modelos y migraciones se
  coordinan con el responsable del módulo antes de integrarlos.
- Para cambios que afecten modelos compartidos, servicios, permisos o contratos entre módulos,
  se pide una revisión breve antes de integrar.
- Si `requirements.txt` cambia, avisa al grupo. Para fijar una dependencia nueva:
  `& .\.venv\Scripts\python.exe -m pip install <paquete>` y luego
  `& .\.venv\Scripts\python.exe -m pip freeze > codigo\requirements.txt` (desde la raíz del repositorio).

| Archivo o carpeta | Coordina |
|---|---|
| `huertos/`, `cuentas/`, `requirements.txt` | Bryan |
| `catalogo/` | Matthew |
| `comunidades/` | Bryan (materiales: Juan) |
| `actividades/` | Fernando (`reglas.py`: Guillermo) |
| `templates/`, `static/`, `docs/v1/diseno/` | Doménica |
| `docs/v1/pruebas/resultados.md`, `docs/v1/demo.md` | Guillermo / Juan |
| `README.md` e informe V1 | Juan |

## 9. Base de datos de demostración

### 9.1. Respaldar la base de datos de trabajo

Antes de ejecutar cambios importantes en el proyecto o preparar el escenario de demostración, se recomienda crear una copia de seguridad de la base de datos de trabajo (db.sqlite3). Esto permite recuperar la información registrada en caso de que ocurra algún problema durante las pruebas.

Para crear el respaldo desde PowerShell, primero detenga el servidor Django y ejecute los siguientes comandos dentro de la carpeta `codigo/`:

```powershell
New-Item -ItemType Directory -Force -Path .\copias
Copy-Item .\db.sqlite3 ".\copias\db_respaldo_$(Get-Date -Format 'yyyyMMdd_HHmmss').sqlite3"
```

El respaldo se guardará dentro de la carpeta codigo/copias/, con la fecha y hora en el nombre del archivo. Por ejemplo:

```text
copias/
├── db_respaldo_20261102_193000.sqlite3
└── demo_huertos.sqlite3
```

**Recomendaciones:**

- Realizar un respaldo antes de ejecutar scripts que modifiquen los datos o preparar el escenario de demostración.

- No modificar ni eliminar los respaldos originales hasta comprobar que la base de trabajo funciona correctamente.

- La carpeta copias/ está excluida de Git, por lo que los respaldos permanecen únicamente en el equipo de cada integrante.

- No subir a Git bases de datos que contengan información personal o real del proyecto.

### 9.2. Preparar la base de datos de demostración

El proyecto incluye un escenario ficticio para presentar las funcionalidades de la versión 1. Este contiene dos comunidades, cuatro cuentas, dos huertos, actividades registradas de un ciclo avanzado y un participante nombrado Maestro.

La preparación se realiza mediante codigo/scripts/crear_demo.py. Cada integrante puede generar el escenario en su propia base de datos siguiendo estos pasos, dentro de la carpeta `codigo/`:

Instalar las dependencias y configurar DJANGO_SECRET_KEY según las secciones anteriores.

Aplicar las migraciones.

Cargar el catálogo.

Ejecutar el script de demostración.

```powershell
& ..\.venv\Scripts\python.exe manage.py migrate
& ..\.venv\Scripts\python.exe manage.py cargar_catalogo

& ..\.venv\Scripts\python.exe manage.py shell -c "import runpy; runpy.run_path('scripts/crear_demo.py', run_name='__main__')"
```

El script crea los datos ficticios en codigo/db.sqlite3 y genera una copia de respaldo en codigo/copias/demo_huertos.sqlite3.

**Importante:**

- Ejecutar el script una sola vez sobre una base preparada que no tenga las cuentas ficticias.

- Si las cuentas ya existen, el script se detiene para evitar duplicar el escenario.

- La base de demostración y sus copias se mantienen fuera de Git.

- Se recomienda respaldar la base de trabajo antes de preparar el escenario.

- El recorrido de demostración puede modificar los datos, por lo que se recomienda trabajar sobre una copia.

Para consultar las cuentas y el recorrido de demostración, revisar [`docs/v1/demo.md`](docs/v1/demo.md).

## 10. Documentación

| Documento | Contenido |
|---|---|
| [Alcance V2](docs/v2/01_Alcance_V2_Huertos_Medicinales.md) | Funciones de la versión 2, requisitos de calidad e historias de usuario |
| [Arquitectura V2](docs/v2/02_Arquitectura_V2_Django.md) | Módulos, modelo de datos, permisos y despliegue de la versión 2 |
| [Plan de trabajo V2](docs/v2/03_Plan_de_trabajo_V2.md) | Tareas por integrante, fechas, hitos y casos de prueba |
| [Alcance](docs/v1/01_Alcance_V1_Huertos_Medicinales.md) | Funciones de la versión 1 e historias de usuario |
| [Arquitectura](docs/v1/02_Arquitectura_V1_Django.md) | Organización técnica, modelo de datos y reglas |
| [Plan de trabajo](docs/v1/03_Plan_de_trabajo_V1.md) | Tareas, fechas y responsables |
| [Casos de prueba y resultados](docs/v1/pruebas/resultados.md) | Casos CP-01 a CP-10 |
| [Guion de la demo](docs/v1/demo.md) | Recorrido y datos necesarios |
| [Diseño de la interfaz](docs/v1/diseno/README.md) | Pantallas, recorrido, bocetos y guía de estilo |
| [Revisión de integración](docs/v1/implementacion/integracion_equipo.md) | Historias revisadas y actualización de bases |
| [Guías de implementación](docs/v1/implementacion/) | Explicación de cuentas, comunidades, materiales y pruebas |
| [Aportes al informe](docs/v1/aportes/) | Textos de catálogo, diseño y actividades para el informe V1 |
