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

> [!WARNING]
> Las contraseñas de los usuarios de demostración solo se han compartido a la docente por medio del archivo `Passwords_V2` de la asignación. Esto se hizo por motivos de seguridad. Este archivo también será compartido con el equipo evaluador.

| Enlace | Dirección |
|---|---|
| Producto desplegado | <https://huertosnova.pythonanywhere.com> |
| Repositorio | <https://github.com/NovaAlexandriaEPN/repositorio-huertos> |
| Documentación V2 e informe completo | [`docs/v2/`](docs/v2/) |
| Código de la versión 1 | Etiqueta [`v1.0`](https://github.com/NovaAlexandriaEPN/repositorio-huertos/tree/v1.0) |
| Carpeta compartida del equipo | [Documentación en OneDrive](https://epnecuador-my.sharepoint.com/:f:/r/personal/juan_chuga_epn_edu_ec/_layouts/15/onedrive.aspx?id=%2Fpersonal%2Fjuan%5Fchuga%5Fepn%5Fedu%5Fec%2FDocuments%2FCalidad%20de%20Software&share=cgpAPIBlWcTlRoYB2Hgn%2DozUEgUC0pr97Omw7s%5F5ECGaECVdCA) |
| Página del cronograma del equipo | [Tablero de actividades](https://huertos.bryanayala.qzz.io/) |
| Video de demostración de la versión 2 | [Video de demostración](https://epnecuador-my.sharepoint.com/:v:/r/personal/juan_chuga_epn_edu_ec/_layouts/15/stream.aspx?id=%2Fpersonal%2Fjuan_chuga_epn_edu_ec%2FDocuments%2FCalidad%20de%20Software%2FProyecto%2FV2%2FVideo%2FVideo_V2_NovaAlexandria.mp4&share=cQoGWECk3dp3S7AyOj-axRYCEgUDU3-4q6RHBOkOT24dKcC5Ng&nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJTdHJlYW1XZWJBcHAiLCJyZWZlcnJhbFZpZXciOiJTaGFyZURpYWxvZy1MaW5rIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXcifX0%3D) 



> **Todos los comandos de `manage.py` se ejecutan dentro de la carpeta `codigo/`**, con el
> Python del entorno virtual de la raíz: `& ..\.venv\Scripts\python.exe manage.py ...`.

---

## Estado actual del proyecto

Estado al 13 de diciembre de 2026, día de la congelación del código (23:59). `main` integra los
hitos H1 a H5 del [plan de trabajo V2](docs/v2/03_Plan_de_trabajo_V2.md):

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
- **H5:**
  - escenario de demostración V2 con ocho cuentas y cinco huertos (G5);
  - accesibilidad y diseño: contraste, foco visible, teclado y pantallas de 360 px (D4);
  - Ruff sin hallazgos en todo el código.

Medidas sobre `main`:

| Medida | Valor | Línea base V1 |
|---|---|---|
| Pruebas automáticas | 597 correctas | 188 |
| Cobertura de líneas (coverage.py) | 94,8 % | 92,3 % |
| Hallazgos de Ruff en todo el código | 0 | 182 |
| Catálogo cargado | 18 fichas, 13 guías, 23 opciones, 18 materiales y 29 eventos lunares (101 registros) | 89 registros |

**Pendiente:** del 14 al 16 de diciembre se ejecutan formalmente los casos CP-01 a CP-23. Desde
la congelación solo entran correcciones de defectos.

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
6. [Cuenta MSP y demostración](#6-cuenta-msp-y-demostración)
7. [Despliegue](#7-despliegue)
8. [Arquitectura](#8-arquitectura)
9. [Estructura del proyecto](#9-estructura-del-proyecto)
10. [Reglas de trabajo con Git](#10-reglas-de-trabajo-con-git)
11. [Documentación](#11-documentación)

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
desde `codigo/media/`. Para una cuenta MSP, sigue la sección 6.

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
migraciones, los archivos de pruebas (tests.py, tests_*.py y cuentas/pruebas.py),
manage.py, wsgi.py, asgi.py y scripts/. El informe muestra las líneas sin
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

## 6. Cuenta MSP y demostración

### 6.1 Crear una cuenta MSP

No existe registro público de cuentas MSP: se crean con un comando, dentro de `codigo/`:

```powershell
& ..\.venv\Scripts\python.exe manage.py crear_cuenta_msp --username msp_quito --nombre "Supervisión MSP Quito"
```

- El comando pide la contraseña dos veces sin mostrarla y la valida con las reglas de Django. No
  acepta la contraseña como argumento, para que no quede en el historial de la terminal.
- `--fecha-nacimiento AAAA-MM-DD` es opcional; por defecto, 1990-01-01.
- La cuenta MSP no pertenece a una comunidad. Al entrar por primera vez acepta los términos y
  las reglas del foro, y después llega al panel de huertos (`/supervision/`).

### 6.2 Escenario de demostración

El escenario ficticio de la versión 2 se crea sobre una base nueva, preparada con `migrate` y
`cargar_catalogo` (3.5). La contraseña de todas sus cuentas se toma de la variable de entorno
`DEMO_PASSWORD`, que elige quien prepara la demostración y nunca se guarda en el repositorio.
Dentro de `codigo/`:

```powershell
$entrada = Read-Host "Contraseña de la demostración" -AsSecureString
$env:DEMO_PASSWORD = [System.Net.NetworkCredential]::new('', $entrada).Password
& ..\.venv\Scripts\python.exe manage.py shell -c "import runpy; runpy.run_path('scripts/crear_demo.py', run_name='__main__')"
```

- Crea ocho cuentas ficticias: la cuenta MSP `demo_msp`; las de Los Aromos
  (`demo_responsable_a` y `demo_participante_a`); las de La Esperanza (`demo_responsable_b` y
  `demo_participante_b`); y las responsables de Los Cedros, El Manantial y Tierra Viva
  (`demo_responsable_c`, `demo_responsable_d` y `demo_responsable_e`).
- Crea cinco huertos en cuatro provincias, con coordenadas y los tres estados de validación;
  actividades con foto; insignias; temas con respuesta automática; un reporte pendiente; y una
  planta retirada.
- Antes de crear nada comprueba la base, las migraciones, el catálogo y `DEMO_PASSWORD`. Se
  detiene sin tocar nada si las cuentas o comunidades ya existen.
- Guarda una copia en `codigo/copias/demo_huertos.sqlite3`. La base, sus copias y las fotos de
  `media/` nunca se suben a Git.
- Las cuentas, los datos de cada función y el recorrido sugerido están en
  [`docs/v2/demo.md`](docs/v2/demo.md).

### 6.3 Respaldar la base de trabajo

Antes de ejecutar scripts que cambian datos, dentro de `codigo/` y con el servidor detenido:

```powershell
New-Item -ItemType Directory -Force -Path .\copias
Copy-Item .\db.sqlite3 ".\copias\db_respaldo_$(Get-Date -Format 'yyyyMMdd_HHmmss').sqlite3"
```

## 7. Despliegue

El producto está publicado en <https://huertosnova.pythonanywhere.com> (PythonAnywhere, plan
gratuito, HTTPS).

[`docs/v2/despliegue.md`](docs/v2/despliegue.md) tiene la instalación en el servidor, las
variables de entorno, el redespliegue con respaldo previo, la restauración, la prueba de humo, las
advertencias de seguridad justificadas, el registro de despliegues y los problemas frecuentes.

El redespliegue después de integrar un hito, en la consola Bash del servidor:

```bash
workon huertos
cd ~/repositorio-huertos/codigo
cp db.sqlite3 copias/db-$(date +%Y%m%d-%H%M).sqlite3
git pull --ff-only
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_catalogo
python manage.py collectstatic --noinput
python manage.py check --deploy
```

`check --deploy` solo debe mostrar W005, W008 y W021 (sección 5.5). Después se pulsa **Reload**
en la pestaña **Web** y se hace la prueba de humo. La aplicación gratuita se renueva cada mes
con *Run until 1 month from today*.

## 8. Arquitectura

Es una sola aplicación Django. El navegador envía peticiones y formularios; Django los procesa,
consulta o guarda en SQLite y devuelve páginas HTML generadas en el servidor. El detalle está en
la [arquitectura V2](docs/v2/02_Arquitectura_V2_Django.md).

| Módulo | Responsabilidad | Depende de |
|---|---|---|
| `huertos` | Configuración por entorno, rutas globales, `imagenes.py` (procesamiento de fotos) y `provincias.py` (las 24 provincias), compartidos | - |
| `cuentas` | Usuario, registro, sesión, perfil, perfil MSP, aceptaciones y su middleware | Autenticación de Django |
| `catalogo` | Plantas, guías, opciones, materiales, eventos lunares, fuentes y gestión del catálogo por el MSP | `cuentas` |
| `comunidades` | Comunidad, miembros, huerto, provincias, ubicación, validación, selección de plantas y materiales | `cuentas`, `catalogo` |
| `actividades` | Registro con evidencia, historial, anulación, puntos, progreso, maestro, rankings, insignias y gemelo | Los tres anteriores |
| `supervision` | Panel MSP, ficha de solo lectura y revisión de huertos | `cuentas`, `comunidades`, `actividades` |
| `mapa` | Datos visibles por perfil y página del mapa (sin modelos) | `cuentas`, `comunidades`, `actividades` |
| `foro` | Temas, respuestas, imágenes, respuesta automática, reportes y moderación | `cuentas`, `catalogo` |

**Los módulos inferiores no importan a los superiores**, y ningún módulo importa `mapa` ni
`supervision`. Una solicitud sigue este recorrido: `urls.py` elige la vista; el middleware exige
sesión y las aceptaciones vigentes; el formulario valida los campos; `servicios.py` resuelve
permisos y reglas y guarda con el ORM; y la vista redirige o muestra los errores.

Reglas que conviene tener presentes al modificar el código:

- **Valores calculados.** Puntos, nivel, estado, progreso, rankings e insignias no se guardan
  como totales: se calculan desde las actividades activas, así una anulación los actualiza.
- **Plazos.** Entre preparación y siembra deben pasar 15 días, y 10 entre el inicio del secado y
  el empaquetado. Las horas y fases lunares son recomendaciones.
- **Validación del huerto.** Un cambio real en la configuración devuelve un huerto validado a
  pendiente. Solo los huertos validados aparecen ante otras comunidades en el mapa y el ranking
  nacional.
- **Permisos.** Todas las pantallas requieren sesión, salvo registro e inicio de sesión. Las
  escrituras usan POST con CSRF, y el servidor comprueba comunidad, perfil y permiso en cada
  lectura y escritura. Las rutas del MSP responden 403 a los demás perfiles.
- **Datos personales.** La fecha de nacimiento, el género y los talentos solo los ve su
  titular, ni siquiera el MSP. El mapa redondea las coordenadas de otras comunidades.
- **Moderación.** Nada se borra: el MSP oculta y restaura con `ocultar()` y `restaurar()` de los
  modelos del foro, que guardan el historial. Una planta retirada no se borra.
- **Fotos.** Toda foto subida pasa por `huertos/imagenes.py`: hasta 2 MB y 4000 px, JPG o PNG,
  reducida a 1600 px, sin metadatos y con nombre aleatorio.

## 9. Estructura del proyecto

```text
repositorio-huertos/
|-- README.md; .gitignore
|-- .venv/                     # entorno virtual local (fuera de Git)
|-- codigo/                    # código de la versión 2 (V1: etiqueta v1.0)
|   |-- manage.py; requirements.txt; requirements-dev.txt; pyproject.toml
|   |-- huertos/               # settings, urls, views, imagenes.py y provincias.py (compartidos)
|   |-- cuentas/               # usuario, aceptaciones, permisos.py, middleware.py, pruebas.py
|   |   `-- management/commands/crear_cuenta_msp.py
|   |-- catalogo/              # catálogo, guías, calendario, fuentes y gestión MSP
|   |   |-- datos/             # fichas, guías, opciones, materiales y luna (Python)
|   |   |-- management/commands/cargar_catalogo.py
|   |   `-- templatetags/presentacion.py
|   |-- comunidades/           # comunidad, huerto, ubicacion.py, revisiones de validación
|   |-- actividades/           # registro, evidencias, rankings, insignias.py
|   |   |-- reglas.py          # nivel y porcentaje sin consultas
|   |   `-- templatetags/gemelo.py
|   |-- supervision/           # panel, ficha y revisión del MSP
|   |-- mapa/                  # mapa del Ecuador (sin modelos)
|   |-- foro/                  # temas, respuestas, automatica.py, moderacion.py
|   |-- templates/             # base.html, base_acceso.html, 403/404/500, componentes/ y una carpeta por módulo
|   |-- static/                # vendor/bootstrap/, vendor/leaflet/, js/, css/, img/
|   |-- scripts/crear_demo.py  # escenario ficticio de demostración
|   |-- db.sqlite3; copias/; media/; staticfiles/   # locales, fuera de Git
`-- docs/
    |-- v1/                    # documentación de la versión 1 (sin cambios)
    `-- v2/
        |-- 01_Alcance_V2_Huertos_Medicinales.md
        |-- 02_Arquitectura_V2_Django.md
        |-- 03_Plan_de_trabajo_V2.md
        |-- despliegue.md
        |-- demo.md            # cuentas y recorrido de la demostración
        |-- capturas/          # capturas del README
        `-- pruebas/resultados.md
```

Cada aplicación incluye además `__init__.py`, `apps.py`, `migrations/`, `tests.py` y, cuando
corresponde, archivos `tests_<función>.py`.

## 10. Reglas de trabajo con Git

- **Ramas.** Cada integrante trabaja en su rama; nada se desarrolla directamente en `main`.
  Los cambios llegan a `main` por pull request, y Juan revisa e integra en los hitos.
- **Rama actual.** Antes de guardar o publicar trabajo, comprueba la rama con
  `git branch --show-current`.
- **Traer lo último de `main` a tu rama:**

  ```powershell
  git fetch origin
  git merge origin/main
  ```

- **Antes de cada PR**, dentro de `codigo/`: `manage.py test`,
  `makemigrations --check --dry-run` y Ruff sobre los archivos que tocaste, sin errores.
- **Lo que nunca se sube:** `.venv/`, `db.sqlite3`, copias de la base, `media/`, `staticfiles/`,
  `.coverage`, claves ni archivos `.env` (ya están en `.gitignore`).
- **Migraciones.**
  - Cada cambio de modelo incluye su migración.
  - Solo crea migraciones quien es responsable de esa aplicación en el
    [plan](docs/v2/03_Plan_de_trabajo_V2.md#reglas-para-trabajar-sin-depender-de-otros).
  - Antes de crear una, actualiza tu rama con `main`.
- **Pantallas de otra persona.** Si una función añade algo a una pantalla ajena, lo hace en su
  propio archivo (`_algo.html`) con una línea `{% include %}`.
- **Dependencias.** Si cambian, avisa al grupo. Para fijar una nueva, instálala y escribe su
  versión exacta en `codigo/requirements.txt` (producto) o en `codigo/requirements-dev.txt`
  (herramientas).

## 11. Documentación

| Documento | Contenido |
|---|---|
| [Alcance V2](docs/v2/01_Alcance_V2_Huertos_Medicinales.md) | Funciones de la versión 2, requisitos de calidad ISO 25010 e índice de historias |
| [Arquitectura V2](docs/v2/02_Arquitectura_V2_Django.md) | Módulos, modelo de datos, servicios, permisos y despliegue |
| [Plan de trabajo V2](docs/v2/03_Plan_de_trabajo_V2.md) | Tareas por integrante, hitos y casos de prueba con su ejecutor |
| [Despliegue](docs/v2/despliegue.md) | PythonAnywhere: instalación, redespliegue, respaldo y problemas frecuentes |
| [Casos de prueba V2](docs/v2/pruebas/resultados.md) | CP-01 a CP-23, línea base y resultados |
| [Demostración V2](docs/v2/demo.md) | Cuentas ficticias, datos de cada función y recorrido |
| [Capturas](docs/v2/capturas/) | Pantallas del README |
| [Alcance V1](docs/v1/01_Alcance_V1_Huertos_Medicinales.md) | Funciones de la versión 1 e historias HU-001 a HU-012 |
| [Arquitectura V1](docs/v1/02_Arquitectura_V1_Django.md) | Organización técnica de la versión 1 |
| [Plan de trabajo V1](docs/v1/03_Plan_de_trabajo_V1.md) | Tareas y fechas de la versión 1 |
| [Guion de la demo V1](docs/v1/demo.md) | Recorrido de la versión 1 (sin contraseñas) |
| [Diseño V1](docs/v1/diseno/README.md) | Pantallas, recorrido, bocetos y guía de estilo |

Las historias de usuario de la versión 2 (HU-001 a HU-024) están en el documento Word del
analista, en la carpeta compartida del equipo.
