# Despliegue de la versión 2

Huertos en PythonAnywhere

Documento 1.1 | 13 de diciembre de 2026 (despliegue final, J9) | Responsable: Juan Chugá

Este documento explica cómo está publicada la aplicación, cómo se vuelve a desplegar después de integrar cambios, cómo se respalda y restaura la base de datos y qué hacer ante los errores más comunes. Está dirigido a quien despliega (Juan) y a quien lo reemplaza en una emergencia (Bryan).

> **Nunca se escriben en este documento ni en el repositorio** la contraseña de la cuenta, la clave secreta de Django ni las contraseñas de las cuentas de demostración.

## 1. Cuenta y enlace

| Dato | Valor |
| --- | --- |
| Servicio | PythonAnywhere, plan gratuito (Beginner) |
| Cuenta | `huertosnova` |
| Enlace público | <https://huertosnova.pythonanywhere.com> |
| Correo de la cuenta | Correo del titular (Juan) |
| Acceso | Juan (titular) y Bryan (emergencias).|
| Primer despliegue | 30-11-2026 13:09 |
| Commit del primer despliegue | 933e807 (Merge pull request #29 from NovaAlexandriaEPN/juanChuga) |
| Despliegue final | 13-12-2026, commit e74a222, con base nueva (sección 5.1) |
| Vigencia de la aplicación web | Un mes. Se renueva cada mes con **Run until 1 month from today** en la pestaña **Web**, donde aparece la fecha de vencimiento vigente. Debe cubrir la entrega del 21 de diciembre de 2026. |

## 2. Entorno del servidor

| Pieza | Valor |
| --- | --- |
| Imagen del sistema | `innit` (Account → System image) |
| Python | 3.13.1 en el servidor (la última de 3.13 que ofrece PythonAnywhere). En desarrollo se usa 3.13.14; la diferencia es solo de parche. Las pruebas se ejecutan también en el servidor (sección 8). |
| Entorno virtual | `huertos`, en `/home/huertosnova/.virtualenvs/huertos` |
| Repositorio | `/home/huertosnova/repositorio-huertos` (con guion, como lo crea `git clone`) |
| Proyecto Django | `/home/huertosnova/repositorio-huertos/codigo` |
| Base de datos | `/home/huertosnova/repositorio-huertos/codigo/db.sqlite3` (fuera de Git) |
| Respaldos | `/home/huertosnova/repositorio-huertos/codigo/copias/` (fuera de Git) |
| Archivos subidos | `/home/huertosnova/repositorio-huertos/codigo/media/` (fuera de Git) |
| Archivo WSGI | `/var/www/huertosnova_pythonanywhere_com_wsgi.py` (fuera del repositorio) |

## 3. Instalación inicial

Se hace una sola vez. Todos los comandos se escriben en una consola **Bash** de PythonAnywhere (Consoles → Bash).

### 3.1 Clonar y crear el entorno

```bash
git clone https://github.com/NovaAlexandriaEPN/repositorio-huertos.git
mkvirtualenv --python=/usr/bin/python3.13 huertos
pip install -r ~/repositorio-huertos/codigo/requirements.txt
pip check
```

Clonar después de que `main` tenga la carpeta `codigo/`. Un clon anterior se actualiza con `git pull --ff-only`.

### 3.2 Variables de entorno para la consola

Generar una clave propia del servidor, distinta de las claves locales:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Guardar las variables en `~/.virtualenvs/huertos/bin/postactivate`, que se cargan cada vez que se ejecuta `workon huertos`:

```bash
export DJANGO_SECRET_KEY='<clave generada>'
export DJANGO_DEBUG='0'
export DJANGO_ALLOWED_HOSTS='huertosnova.pythonanywhere.com'
export DJANGO_CSRF_TRUSTED_ORIGINS='https://huertosnova.pythonanywhere.com'
export DJANGO_SSL_REDIRECT='0'
```

Comprobar sin imprimir la clave:

```bash
deactivate
workon huertos
python -c "import os; print(bool(os.environ.get('DJANGO_SECRET_KEY')))"
```

### 3.3 Base de datos y catálogo

```bash
cd ~/repositorio-huertos/codigo
python manage.py check
python manage.py migrate
python manage.py cargar_catalogo
python manage.py collectstatic --noinput
mkdir -p media copias
```

`collectstatic` copia los estilos y scripts a `staticfiles/`, la carpeta que la sección 3.4 sirve en `/static/`. Sin este paso, el primer **Reload** muestra la página sin estilos.

### 3.4 Aplicación web

En la pestaña **Web**:

1. **Add a new web app** → **Next** → **Manual configuration** (no la opción «Django») → **Python 3.13** → **Next**.
2. **Code**: *Source code* y *Working directory* = `/home/huertosnova/repositorio-huertos/codigo`.
3. **Virtualenv**: `huertos`.
4. **Static files**:

   | URL | Directory |
   | --- | --- |
   | `/static/` | `/home/huertosnova/repositorio-huertos/codigo/staticfiles` |
   | `/media/` | `/home/huertosnova/repositorio-huertos/codigo/media` |

   `settings.py` define `STATIC_ROOT = staticfiles`, así que cada redespliegue ejecuta `collectstatic` (sección 5).
5. **Security**: activar **Force HTTPS**.
6. Pulsar **Reload** y después **Run until 1 month from today**.

### 3.5 Archivo WSGI

Reemplazar todo el contenido de `/var/www/huertosnova_pythonanywhere_com_wsgi.py` por lo siguiente. La clave debe ser la misma de la sección 3.2.

```python
import os
import sys

path = '/home/huertosnova/repositorio-huertos/codigo'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'huertos.settings'
os.environ['DJANGO_SECRET_KEY'] = '<clave generada>'
os.environ['DJANGO_DEBUG'] = '0'
os.environ['DJANGO_ALLOWED_HOSTS'] = 'huertosnova.pythonanywhere.com'

os.environ['DJANGO_CSRF_TRUSTED_ORIGINS'] = 'https://huertosnova.pythonanywhere.com'
os.environ['DJANGO_SSL_REDIRECT'] = '0'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Guardar y pulsar **Reload**.

## 4. Variables de entorno

Solo los nombres; los valores secretos están únicamente en el servidor.

| Variable | Valor en el servidor | Dónde se define |
| --- | --- | --- |
| `DJANGO_SETTINGS_MODULE` | `huertos.settings` | WSGI |
| `DJANGO_SECRET_KEY` | Clave propia del servidor | WSGI y `postactivate` (la misma) |
| `DJANGO_DEBUG` | `0` | WSGI y `postactivate` |
| `DJANGO_ALLOWED_HOSTS` | `huertosnova.pythonanywhere.com` | WSGI y `postactivate` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://huertosnova.pythonanywhere.com` | WSGI y `postactivate` |
| `DJANGO_SSL_REDIRECT` | `0` (sección 9) | WSGI y `postactivate` |
| `DEMO_PASSWORD` | Contraseña de las cuentas ficticias | Solo en la consola, al ejecutar `crear_demo.py` (J9) |

Si se cambia una variable, se cambia en los dos lugares y se pulsa **Reload**.

## 5. Redespliegue

Se hizo después de cada hito integrado en `main` (H1 a H4) y se hace para cada corrección de defectos que entre después de la congelación. H5 se desplegó con una base nueva (sección 5.1).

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

Después pulsar **Reload** en la pestaña **Web** y hacer la prueba de humo (sección 7). Anotar cada redespliegue en el registro de la sección 10.

Si `git pull --ff-only` falla, alguien modificó archivos dentro del servidor. No se corrige nada en el servidor: se revisa con `git status`, se descartan los cambios locales con autorización de Juan y se repite.

### 5.1 Despliegue final con base nueva (J9)

Se hizo el 13 de diciembre de 2026, con el código congelado (H5). Reemplaza la base usada durante el desarrollo por una base limpia con el catálogo, una cuenta MSP para los casos de prueba y el escenario de demostración. Para repetirlo, por ejemplo en CP-19 al comprobar que el despliegue es reproducible, se siguen los mismos pasos.

1. En la pestaña **Web**, pulsar **Disable** para que nadie use la aplicación durante el cambio.
2. En una consola Bash, apartar la base y las fotos anteriores (no se borran) y crear la base nueva:

   ```bash
   workon huertos
   cd ~/repositorio-huertos/codigo
   git pull --ff-only
   pip install -r requirements.txt
   mv db.sqlite3 copias/db-antes-final-$(date +%Y%m%d-%H%M).sqlite3
   mv media copias/media-antes-final-$(date +%Y%m%d-%H%M)
   mkdir -p media
   python manage.py migrate
   python manage.py cargar_catalogo
   python manage.py collectstatic --noinput
   python manage.py check --deploy
   ```

   `cargar_catalogo` crea 101 registros nuevos y `check --deploy` solo muestra W005, W008 y W021 (sección 9).

3. Crear la cuenta MSP que usan los casos de prueba (CP-10). El comando pide la contraseña dos veces sin mostrarla:

   ```bash
   python manage.py crear_cuenta_msp --username cp_msp --nombre "Supervisión MSP Pruebas"
   ```

4. Crear el escenario de demostración ([`demo.md`](demo.md)). `read -rs` pide la contraseña de las ocho cuentas sin mostrarla ni dejarla en el historial:

   ```bash
   read -rs DEMO_PASSWORD; export DEMO_PASSWORD
   python manage.py shell -c "import runpy; runpy.run_path('scripts/crear_demo.py', run_name='__main__')"
   unset DEMO_PASSWORD
   ls -lh copias/
   ```

   El script termina con «DEMOSTRACIÓN PREPARADA CORRECTAMENTE» y guarda la copia `copias/demo_huertos.sqlite3`.

5. En la pestaña **Web**, pulsar **Enable**, **Reload** y **Run until 1 month from today**.
6. Hacer la prueba de humo (sección 7) con `demo_participante_a`, `demo_responsable_a`, `demo_msp` y `cp_msp`, ejecutar las pruebas en el servidor (sección 8) y anotar el despliegue en la sección 10.

La base nueva no conserva las cuentas anteriores: quien ejecute casos en el despliegue se registra de nuevo. La base y las fotos anteriores quedan en `copias/` y se recuperan como en la sección 6, devolviendo además la carpeta `copias/media-antes-final-...` a `media`.

**Volver al estado inicial de la demostración** (por ejemplo, después de ensayar el recorrido o de ejecutar casos que cambian datos):

```bash
workon huertos
cd ~/repositorio-huertos/codigo
cp db.sqlite3 copias/db-$(date +%Y%m%d-%H%M).sqlite3
cp copias/demo_huertos.sqlite3 db.sqlite3
python manage.py migrate
```

`migrate` aplica a la copia las migraciones que llegaron después de crearla, como `catalogo.0005`, que corrige el enlace de una fuente de la Chilca (D-05). Sin ese paso, la base vuelve a los datos del 13 de diciembre. Después pulsar **Reload**. Las fotos de la demostración siguen en `media/`; las que se suban después quedan sin uso y no afectan a la aplicación.

## 6. Respaldo y restauración

**Respaldo:** el primer comando de la sección 5 copia la base antes de cada redespliegue. Para un respaldo manual:

```bash
cd ~/repositorio-huertos/codigo
cp db.sqlite3 copias/db-$(date +%Y%m%d-%H%M).sqlite3
ls -lh copias/
```

Antes de la entrega se descarga una copia desde la pestaña **Files** (botón de descarga junto al archivo) y se guarda fuera del servidor.

**Restauración:**

```bash
cd ~/repositorio-huertos/codigo
ls copias/
cp copias/db-AAAAMMDD-HHMM.sqlite3 db.sqlite3
```

Después pulsar **Reload** y hacer la prueba de humo. La restauración se prueba una vez como parte de CP-19.

**Espacio en disco:** el plan gratuito tiene 512 MB. Se revisa con `du -sh ~/repositorio-huertos/codigo/copias ~/repositorio-huertos/codigo/media` y se borran los respaldos más antiguos si hace falta, conservando siempre los dos últimos y `demo_huertos.sqlite3`.

## 7. Prueba de humo

Después de cada despliegue o restauración:

1. <https://huertosnova.pythonanywhere.com> abre el inicio de sesión con estilos.
2. `http://huertosnova.pythonanywhere.com` redirige a `https://`.
3. Iniciar sesión con una cuenta ficticia, abrir Mi huerto y el catálogo con fotos.
4. Una dirección inexistente, como `/no-existe/`, muestra una página de error simple, sin la pantalla de depuración de Django.
5. Mapa, foro, reportes del foro, rankings, página de fuentes y, con una cuenta MSP, el panel de huertos abren sin error. Mi huerto muestra el gemelo digital y las insignias.
6. Repetir los pasos 1 y 3 desde un celular con datos móviles.

## 8. Pruebas automáticas en el servidor

Como el servidor usa Python 3.13.1 y el equipo usa 3.13.14, las pruebas se ejecutan también en el servidor después del despliegue final (J9). No tocan `db.sqlite3`.

```bash
workon huertos
cd ~/repositorio-huertos/codigo
python manage.py test
```

| Despliegue | Resultado en el servidor (Python 3.13.1) |
| --- | --- |
| Primer despliegue (V1, 30/11/2026) | Ran 188 tests in 35.336s OK |
| Despliegue final (J9, 13/12/2026, e74a222) | Ran 597 tests in 195.613s OK |

## 9. Seguridad y advertencias de `check --deploy`

```bash
workon huertos
cd ~/repositorio-huertos/codigo
python manage.py check --deploy
```

- **HTTPS:** lo fuerza la opción *Force HTTPS* de PythonAnywhere (las peticiones a `http://huertosnova.pythonanywhere.com` devuelven `302` hacia `https://`).
- **Cabecera `X-Forwarded-Proto`:** Comprobado en `huertosnova.pythonanywhere.com` el 4 de diciembre de 2026 (B1-02): PythonAnywhere **no** envía `HTTP_X_FORWARDED_PROTO` (`None`), aunque sí informa el protocolo por WSGI (`wsgi.url_scheme = 'https'` y `HTTPS = 'on'`). Por tanto, en producción se configura `DJANGO_SSL_REDIRECT=0` (sin `SECURE_PROXY_SSL_HEADER`, evitando bucles de redirección) y la redirección HTTP → HTTPS queda a cargo de *Force HTTPS* de la plataforma.

Con la configuración de producción, `check --deploy` solo muestra estas tres advertencias, que se aceptan por el dominio compartido `pythonanywhere.com`:

| Advertencia | Justificación |
| --- | --- |
| `security.W005` | HSTS sin `includeSubDomains`: el equipo no controla los demás subdominios de `pythonanywhere.com`. |
| `security.W008` | `SECURE_SSL_REDIRECT` desactivado (`DJANGO_SSL_REDIRECT=0`): la redirección a HTTPS la hace *Force HTTPS* de la plataforma, como se explica arriba. |
| `security.W021` | Sin *preload* de HSTS, por la misma razón que W005. |

Cualquier otra advertencia o error se corrige antes de pulsar **Reload**.

## 10. Registro de despliegues

| Fecha y hora | Hito | Commit | Quién | Respaldo previo | Prueba de humo |
| --- | --- | --- | --- | --- | --- |
| 30/11/2026 | V1 en `codigo/` (J2) | 933e807 | Juan | No aplica (base nueva) | Aprobada |
| 4/12/2026 | H1 de V2 en `codigo/` (JH-01) | 0e65af7 | Juan | db-20261205-0239.sqlite3 | Aprobada |
| 5/12/2026 | H2 de V2 en `codigo/` (JH-02)| ecaddab | Juan | db-20261206-0245.sqlite3 | Aprobada |
| 9/12/2026 | H3 de V2 en `codigo/` (JH-03)| dc9a422 | Juan | db-20261210-0000.sqlite3 | Aprobada |
| 10/12/2026 | H4 de V2 en `codigo/` (JH-04)| 5dc4a35 | Juan | db-20261211-0159.sqlite3 | Aprobada |
| 13/12/2026 | Despliegue final de V2 con base nueva (J9) | e74a222 | Juan | db-antes-final-20261214-0221.sqlite3 | Aprobada |
| 18/12/2026 | Despliegue con fixes de los CP (J11) | 08cb38e | Juan | db-20261219-0329.sqlite3  | Aprobada |
19/12/2026 | Despliegue con el diseño final (D6) | 15eb85b | Juan | db-20261219-1758.sqlite3 | Aprobada
| 20/12/2026 | Redespliegue final con la base de la demostración restaurada | 756b4ac | Juan | db-20261220-1516.sqlite3 | Aprobada |

## 11. Problemas frecuentes

Lo primero es revisar **Web** → **Log files** → **Error log** (al final del archivo).

| Síntoma | Causa | Solución |
| --- | --- | --- |
| «Something went wrong», `ModuleNotFoundError: No module named 'huertos'` | La ruta del WSGI o de *Source code* no apunta a `.../repositorio-huertos/codigo`, o el clon es anterior a la carpeta `codigo/`. | Revisar `path` en el WSGI (con guion, sin `/` al final) y ejecutar `git pull --ff-only`. Ocurrió en el primer despliegue: La ruta del WSGI fue incorrecta. |
| `ImproperlyConfigured: Falta la variable de entorno DJANGO_SECRET_KEY` | Falta la clave en el WSGI, o en `postactivate` si el error es en la consola. | Corregir y pulsar **Reload**, o ejecutar `workon huertos` de nuevo. |
| `Bad Request (400)` | `DJANGO_ALLOWED_HOSTS` no coincide con `huertosnova.pythonanywhere.com`. | Corregir en el WSGI y en `postactivate`. |
| Página sin estilos | El mapeo `/static/` está mal escrito o faltó `collectstatic`. | Revisar la sección 3.4 o ejecutar `collectstatic`. |
| `no such table` | Faltó `migrate` en `codigo/` o la base está en otra carpeta. | `cd ~/repositorio-huertos/codigo` y `python manage.py migrate`. |
| Imágenes del foro no se ven | Falta el mapeo `/media/` o la carpeta `media/`. | Revisar la sección 3.4 y ejecutar `mkdir -p media`. |
| El mapa muestra «403 Access blocked» de OpenStreetMap | OpenStreetMap exige la cabecera `Referer` y Django envía `Referrer-Policy: same-origin`, que la omite. Ocurrió en H2 (5/12/2026). | La capa de teselas usa `referrerPolicy: 'strict-origin-when-cross-origin'` (solo se envía el origen del sitio) y la URL `https://tile.openstreetmap.org/{z}/{x}/{y}.png`, en `ubicacion.js` y en `mapa.js`. Después de cambiarlo: `collectstatic`, **Reload** y recargar el navegador con Ctrl + F5. |
| La aplicación dejó de responder después de un mes | Venció la vigencia del plan gratuito. | Pulsar **Run until 1 month from today** en la pestaña **Web**. |

## 12. Límites del plan gratuito

- 512 MB de disco: por eso las imágenes del foro se reducen y se borran los respaldos antiguos.
- Una sola aplicación web y CPU diaria limitada; suficiente para la evaluación del curso.
- La aplicación debe renovarse cada mes desde la pestaña **Web**.
- Los archivos de `/media/` son públicos para quien conozca su dirección.
- SQLite y un solo proceso: sirve para la demostración y la evaluación, no para un uso nacional real (ver el límite de escalabilidad en el alcance).
