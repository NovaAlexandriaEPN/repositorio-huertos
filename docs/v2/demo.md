# Demostración de la versión 2

Escenario ficticio de huertos medicinales

Documento 1.0 | 13 de diciembre de 2026 | Responsable: Guillermo Cevallos (G5)

Este documento explica cómo preparar el escenario ficticio de V2, con qué cuentas entrar y qué recorrido seguir para mostrar cada función. Todos los datos, personas, direcciones y fotos son inventados.

> **Nunca se escriben en este documento ni en el repositorio** las contraseñas de las cuentas de demostración. Todas usan la misma, que elige quien prepara la demostración y comparte por un canal privado (sección 2).

## 1. Qué muestra el escenario

| Función de V2 | Dato que la muestra |
| --- | --- |
| Cuenta MSP y panel de supervisión | `demo_msp` ve los cinco huertos, filtra por estado y provincia y abre cada ficha. |
| Huertos con ubicación en cuatro provincias | Cinco huertos con coordenadas: dos en Pichincha, uno en Imbabura, uno en Azuay y uno en Manabí. |
| Los tres estados de validación | Dos validados, dos pendientes y uno rechazado con su motivo. |
| Mapa del Ecuador | Los cinco huertos, con la visibilidad que corresponde a cada perfil (sección 6.4). |
| Actividades con foto de evidencia | Seis actividades con foto y descripción: cuatro del Romero de Mateo y dos de la Lavanda de Diego. |
| Puntos, niveles y Maestro | Mateo suma 120 puntos y es Maestro de Los Aromos. |
| Insignias personales | Mateo tiene cinco obtenidas y una pendiente. Diego tiene dos obtenidas. |
| Rankings | Ranking nacional (solo huertos validados) y ranking de la comunidad con la columna Insignias. |
| Foro con respuesta automática | Cuatro temas: tres con planta y respuesta automática con la ficha del catálogo, y uno sin planta. |
| Moderación | Un reporte pendiente sobre una respuesta publicitaria. |
| Catálogo gestionado por el MSP | La Lavanda está retirada del catálogo, pero sigue visible donde ya se usaba. |
| Anulación de actividades | Una siembra de Menta anulada, con su motivo, autor y fecha. |

## 2. Preparar el escenario

Se parte de una base nueva con las migraciones aplicadas y el catálogo cargado (README, secciones 3.4 y 3.5). Desde la carpeta `codigo/`:

1. Definir la contraseña de las cuentas en la variable de entorno `DEMO_PASSWORD`. Debe cumplir las reglas de contraseñas de la aplicación.

   En Linux o macOS (no se muestra ni queda en el historial):

   ```bash
   read -rs DEMO_PASSWORD
   export DEMO_PASSWORD
   ```

   En Windows (PowerShell):

   ```powershell
   $entrada = Read-Host "Contraseña de la demostración" -AsSecureString
   $env:DEMO_PASSWORD = [System.Net.NetworkCredential]::new('', $entrada).Password
   ```

2. Ejecutar el script con la clave secreta local ya cargada (README, sección 3.4):

   ```bash
   ../.venv/bin/python manage.py shell -c "import runpy; runpy.run_path('scripts/crear_demo.py', run_name='__main__')"
   ```

   ```powershell
   & ..\.venv\Scripts\python.exe manage.py shell -c "import runpy; runpy.run_path('scripts/crear_demo.py', run_name='__main__')"
   ```

El script comprueba antes de crear nada que la base sea SQLite, que no falten migraciones ni elementos del catálogo, que exista `DEMO_PASSWORD` y que no existan ya las cuentas o comunidades de la demostración. Si falta algo, se detiene con un mensaje y no modifica ningún registro. La creación ocurre dentro de una transacción: si falla, se revierte.

Al terminar, el script verifica el resultado (sección 8) y guarda una copia de la base en `codigo/copias/demo_huertos.sqlite3`.

Tres cosas que conviene saber:

- **Las fotos están en `codigo/media/actividades/`.** La copia de la base no las incluye. Para llevar la demostración a otro equipo hay que copiar también esa carpeta.
- **Si el script falla a mitad de camino**, la base se revierte pero las fotos ya guardadas quedan en `media/`; se pueden borrar antes de repetirlo.
- **Para volver a crear el escenario** hace falta una base limpia: el script se niega si encuentra las cuentas o comunidades de la demostración.

En el despliegue final (J9), la cuenta `demo_msp` es ficticia y distinta de la cuenta MSP real, que se crea con `crear_cuenta_msp` (README, sección 6.1).

## 3. Cuentas

Todas las cuentas se crean con el servicio de registro de la aplicación y ya aceptaron los términos, el aviso de datos y las reglas del foro. **La contraseña de todas es el valor de `DEMO_PASSWORD`.**

| Rol | Usuario | Persona ficticia | Qué se muestra con ella |
| --- | --- | --- | --- |
| Supervisión del MSP | `demo_msp` | Carolina Supervisora MSP | Panel, fichas, validación, reportes del foro, gestión del catálogo. |
| Responsable de Los Aromos | `demo_responsable_a` | Ana Responsable Los Aromos | Huerto validado, anulación de actividades, nombramiento de Maestro. |
| Participante de Los Aromos | `demo_participante_a` | Mateo Participante Los Aromos | Historial con fotos, insignias, rankings y foro. |
| Responsable de La Esperanza | `demo_responsable_b` | Lucia Responsable La Esperanza | Huerto pendiente y planta retirada. |
| Participante de La Esperanza | `demo_participante_b` | Diego Participante La Esperanza | Ciclo de la Lavanda e insignias de un perfil nuevo. |
| Responsable de Los Cedros | `demo_responsable_c` | Jorge Responsable Los Cedros | Huerto validado en Imbabura y autor del reporte. |
| Responsable de El Manantial | `demo_responsable_d` | Paula Responsable El Manantial | Huerto rechazado con su motivo. |
| Responsable de Tierra Viva | `demo_responsable_e` | Andres Responsable Tierra Viva | Huerto pendiente en Manabí y autor de la respuesta reportada. |

Estas cuentas son solo para la demostración. No se deben usar en servicios reales.

## 4. Comunidades y huertos

| Comunidad | Provincia (parroquia) | Coordenadas | Estado |
| --- | --- | --- | --- |
| Huerto Medicinal Los Aromos | Pichincha (Quito) | -0,180700; -78,467800 | Validado |
| Huerto Medicinal La Esperanza | Pichincha (Quito) | -0,229500; -78,524900 | Pendiente |
| Huerto Medicinal Los Cedros | Imbabura (San Francisco) | 0,351700; -78,122300 | Validado |
| Huerto Medicinal El Manantial | Azuay (El Batán) | -2,900100; -79,005900 | Rechazado |
| Huerto Medicinal Tierra Viva | Manabí (Picoazá) | -1,056200; -80,454500 | Pendiente |

- Los Aromos tiene Romero y Menta, y la pala disponible. Es el huerto con el historial completo.
- La Esperanza tiene Lavanda, que luego retira el MSP, y la pala disponible.
- Los Cedros, El Manantial y Tierra Viva no tienen plantas ni actividades: sirven para mostrar la validación, el mapa y el ranking nacional.
- El motivo del rechazo de El Manantial es: «Las coordenadas no coinciden con la dirección indicada. Corrige la ubicación en el mapa y vuelve a enviar el huerto para su revisión.»
- En una base nueva los huertos reciben los números 1 a 5, en el orden de la tabla. Las rutas con número (`/actividades/1/`) usan esos valores; en otra instalación pueden cambiar.

## 5. Datos de cada función

**Actividades con foto.** Mateo registra el ciclo del Romero (120 puntos en total) y adjunta foto a la siembra, los cuidados, la cosecha y el empaquetado. Diego adjunta foto a la siembra y a los cuidados de la Lavanda. Las imágenes son ficticias, llevan la leyenda «Foto ficticia de demostracion» y no cambian los puntos.

**Insignias.** Se calculan con las actividades activas y no se guardan.

| Persona | Obtenidas | Pendientes |
| --- | --- | --- |
| Mateo | Primera siembra, Guardián del saber, Primera cosecha, Empaque listo, Manos versátiles | Cuidador constante (1 de 5: «Faltan 4 cuidados o riegos más.») |
| Diego | Primera siembra, Cuidador constante | Guardián del saber, Primera cosecha, Empaque listo, Manos versátiles |

**Foro.**

| Tema | Autor | Planta | Respuesta automática |
| --- | --- | --- | --- |
| ¿Cómo seco el romero sin perder el aroma? | Mateo | Romero | Sí |
| Mi lavanda ya tiene brotes nuevos | Diego | Lavanda | Sí |
| Menta en maceta o directamente en la tierra | Ana | Menta | Sí |
| Intercambio de semillas entre comunidades | Jorge | Ninguna | No |

Hay además tres respuestas de personas, y una de ellas (Andrés, en el tema de las semillas) es publicitaria y Jorge la reportó como spam. Ese reporte queda **pendiente**.

**Planta retirada.** El MSP retira la Lavanda después de que Diego la usara y de que Diego publicara su tema. La Lavanda sigue en el huerto de La Esperanza, en su historial y en el tema del foro, marcada como «Retirada del catálogo por el MSP».

## 6. Recorrido sugerido (unos 20 minutos)

Cada paso se hace con la cuenta indicada. Entre uno y otro, cerrar sesión desde el menú de la cuenta.

### 6.1 Participante de Los Aromos (`demo_participante_a`)

1. **Mi huerto** (`/actividades/`): el avance del Romero, los 120 puntos y el nivel. Más abajo, **Tus insignias** con cinco obtenidas y «Cuidador constante» pendiente con lo que falta.
2. **Historial** (`/actividades/1/historial/`): las cuatro actividades con foto y su descripción, y la siembra de Menta anulada con su motivo.
3. **Rankings** (`/actividades/rankings/`): el ranking nacional solo lista Los Aromos (120 puntos) y Los Cedros (0), porque son los validados. En el ranking de la comunidad aparece la columna **Insignias**.
4. **Foro** (`/foro/`): abrir «¿Cómo seco el romero sin perder el aroma?» y mostrar la respuesta automática con la ficha vigente del catálogo, sus fuentes y el aviso de que no usa inteligencia artificial.

### 6.2 Responsable y participante de La Esperanza

1. Con `demo_responsable_b`, en **Mi huerto**: la validación del MSP está **Pendiente** y la Lavanda aparece como retirada del catálogo.
2. Con `demo_participante_b`: **Mi huerto** muestra «Cuidador constante» y «Primera siembra» obtenidas. En el **Foro**, «Mi lavanda ya tiene brotes nuevos» muestra la respuesta automática con la etiqueta de planta retirada.

### 6.3 Responsable de El Manantial (`demo_responsable_d`)

1. En **Mi huerto**: el estado es **Rechazado** y se muestra la última observación del MSP.
2. Opcional: en «Configurar y elegir plantas» (`/comunidades/huerto/`), corregir las coordenadas y guardar. El huerto vuelve a **Pendiente** para una nueva revisión. Esto cambia los datos del escenario (sección 7).

### 6.4 Supervisión del MSP (`demo_msp`)

1. **Panel de huertos** (`/supervision/`): los cinco huertos, con los pendientes primero. Filtrar por estado (Pendiente, Validado, Rechazado) y por provincia (por ejemplo Pichincha, con dos huertos).
2. **Ficha de La Esperanza** (`/supervision/huertos/2/`): la configuración, el resumen de actividades y la Lavanda retirada. Mostrar los botones **Validar** y **Rechazar**. Validar cambia los datos del escenario (sección 7).
3. **Mapa** (`/mapa/`): con esta cuenta se ven los cinco huertos con coordenadas exactas y su estado. Comparar con la cuenta de Mateo, que ve los huertos validados y el propio, y con las coordenadas de las otras comunidades redondeadas a dos decimales. El mapa nunca muestra direcciones, contactos ni nombres de personas, y exige iniciar sesión.
4. **Reportes del foro** (`/foro/reportes/`): la respuesta publicitaria con su motivo. Mostrar **Ocultar** y **Descartar reportes**; ocultar cambia los datos del escenario.
5. **Catálogo** (`/catalogo/gestion/`): la Lavanda figura como Retirada, con la opción de **Reactivar**.

### 6.5 Separación entre comunidades (`demo_participante_b`)

Con la sesión de Diego, abrir en el navegador `/actividades/1/` (el huerto de Los Aromos). Debe aparecer la pantalla de acceso denegado (HTTP 403): una persona de La Esperanza no puede consultar el huerto de Los Aromos.

## 7. Restaurar el escenario

Validar un huerto, ocultar una publicación, reactivar la Lavanda o corregir las coordenadas de El Manantial cambia los datos. Para volver al estado inicial:

1. Detener el servidor.
2. Guardar una copia de la base actual si contiene algo que se quiera conservar.
3. Copiar `codigo/copias/demo_huertos.sqlite3` sobre la base configurada (`DATABASES["default"]["NAME"]`, por defecto `codigo/db.sqlite3`).
4. Ejecutar `python manage.py migrate` desde `codigo/`, para aplicar a la copia las migraciones posteriores a su creación.
5. Iniciar de nuevo el servidor.

No reemplazar una base de trabajo sin respaldo. La base, las copias y la carpeta `media/` no se suben a Git (`git check-ignore -v copias/demo_huertos.sqlite3`).

## 8. Resultado esperado de la preparación

Al terminar, el script imprime estos valores y ya comprobó que coinciden. Si alguno falla, revierte todo.

| Registro | Cantidad |
| --- | ---: |
| Cuentas ficticias (una de ellas del MSP) | 8 |
| Comunidades | 5 |
| Miembros | 7 |
| Huertos | 5 |
| Provincias distintas | 4 |
| Huertos Validado / Pendiente / Rechazado | 2 / 2 / 1 |
| Actividades de Los Aromos (activas / anuladas) | 13 (12 / 1) |
| Actividades de La Esperanza | 7 |
| Actividades con foto | 6 |
| Temas del foro | 4 |
| Respuestas (automáticas / de personas) | 6 (3 / 3) |
| Reportes pendientes | 1 |
| Plantas retiradas | 1 (Lavanda) |

Mateo termina con 120 puntos y conserva el nombramiento de Maestro.
