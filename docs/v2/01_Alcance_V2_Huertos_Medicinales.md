# Alcance de la versión 2

Huertos medicinales comunitarios

Documento 2.0 | 28 de noviembre de 2026

## Propósito y fechas

La versión 2 conserva todo lo construido en la versión 1 y añade la supervisión del Ministerio de Salud Pública (MSP), la geolocalización de los huertos en un mapa del Ecuador y un foro moderado con imágenes. También especifica y comprueba los requisitos de calidad de la norma ISO/IEC 25010:2023. Se mantienen Python 3.13, Django 5.2 LTS, plantillas HTML, Bootstrap y SQLite. La aplicación se publica en internet para que la profesora y el equipo evaluador la usen desde un computador, una tableta o un celular.

El desarrollo va del 30 de noviembre al 9 de diciembre de 2026 y el código se congela el 10 de diciembre a las 23:59. Las pruebas formales, las correcciones, la documentación y el video se hacen del 11 al 14 de diciembre. El informe Proyecto-Version2-NovaAlexandria.pdf se entrega el martes 15 de diciembre de 2026; la hora exacta se confirma con la profesora (tarea J0 del plan).

**Nombre del producto:** lo elige el equipo el 28 de noviembre (decisión D-01 del plan) y se registra en este párrafo, en el menú, en la pantalla de acceso, en el README y en el informe. Hasta entonces se usa el nombre provisional «Huertos medicinales comunitarios».

## Origen de los cambios

### Retroalimentación específica de la profesora

| Recomendación | Decisión en V2 |
| --- | --- |
| Incorporar el perfil y las funcionalidades del MSP | **Sí.** Cuenta de supervisor, panel de huertos, ficha de solo lectura, validación con motivo y moderación del foro. |
| Mapa interactivo del Ecuador con los huertos | **Sí.** Ubicación por coordenadas en el configurador y mapa con los huertos validados. |
| Sistema de puntajes y rankings | **Sí.** Se conservan los puntos y niveles de V1 y se añaden un ranking nacional de comunidades y un ranking interno de la comunidad. |
| Gamificación | **Parcial.** Puntos, niveles, maestro y rankings. Misiones, retos e insignias quedan fuera. |
| Foro con respuestas automáticas de IA | **Foro sí, IA no.** Foro moderado con texto e imágenes. No se generan respuestas automáticas: podrían dar consejos de salud sin respaldo y exigen costo y manejo de claves. |
| Indicar claramente las fuentes de información | **Sí.** Página de fuentes que reúne todas las referencias del producto. |
| Mejorar la gestión del catálogo de plantas | **Parcial.** El responsable sigue eligiendo las plantas de su huerto. El catálogo general sigue siendo un conjunto de datos fijos revisados en el código; su gestión por el MSP queda fuera de V2. |

### Retroalimentación general del MSP

| Funcionalidad indispensable | Estado en V2 |
| --- | --- |
| Nombre del software | Nuevo (decisión D-01). |
| Mapa del Ecuador con los huertos | Nuevo: sección 3. |
| Huerto virtual con tipo de huerto, cerca y plantas | Se conserva la vista de V1: tarjetas por planta y configuración del huerto. La representación gráfica del huerto queda fuera. |
| Visualización de rankings | Nuevo: sección 5. |
| Saberes ancestrales y usos medicinales | Se conserva de V1. |
| Registro de actividades acorde al calendario lunar | Se conserva de V1. Las evidencias fotográficas quedan fuera. |
| Gamificación | Parcial: puntos, niveles, maestro y rankings. |
| Validación de los huertos por el MSP | Nuevo: sección 2. |
| Foro con mecanismo de moderación | Nuevo: sección 4. |
| Gestión del catálogo general de plantas | Fuera de V2. |
| Gestión de bodega | Se conserva la marca de disponibilidad de V1, sin cantidades. |
| Aceptación de términos y condiciones | Nuevo: sección 1. |
| Aceptación del uso de datos personales | Se conserva y se actualiza a la versión 2.0 del aviso. |
| Aceptación de las reglas del foro | Nuevo: sección 1. |
| Visualización de fuentes de información | Nuevo: sección 6. |

## 1 Cuentas, perfiles y aceptaciones

- Se mantienen el registro, el inicio y cierre de sesión y el perfil de V1.
- El registro muestra tres casillas obligatorias, separadas y sin marcar: términos y condiciones de uso (versión 1.0), aviso de datos personales (versión 2.0) y reglas de participación en el foro (versión 1.0). Los tres textos completos se pueden leer antes de aceptar y después desde el perfil. Se guardan la fecha y la versión de cada aceptación.
- Una cuenta que no tiene aceptadas las versiones vigentes, como todas las cuentas creadas en V1, pasa a una pantalla de aceptación al iniciar sesión. Hasta aceptar solo puede leer esos textos y cerrar sesión.
- La versión 2.0 del aviso de datos informa, además de lo de V1, que el MSP consulta la información de los huertos, el contacto de la comunidad y los nombres del historial; que el mapa muestra una ubicación aproximada del huerto; y que las publicaciones del foro muestran el nombre de su autor.

| Perfil | Permisos |
| --- | --- |
| Participante | Los de V1. Además consulta el mapa, los rankings y las fuentes, publica en el foro y reporta publicaciones. |
| Responsable | Los de V1. Además ubica el huerto en el mapa y ve el estado y el motivo de la validación. |
| Maestro | Sin cambios: reconocimiento de aprendizaje, no concede administración. |
| Supervisor MSP | Nuevo. Consulta todos los huertos, valida o rechaza, ve el mapa completo y modera el foro. También consulta catálogo, guía, calendario, rankings y fuentes, y puede publicar en el foro con la etiqueta «MSP». |

- La cuenta MSP la crea el equipo con un comando del servidor. No existe registro público de cuentas MSP ni una opción en el formulario de registro.
- Una cuenta MSP no pertenece a una comunidad, no puede crear una ni unirse a una y no registra actividades.
- Ninguna pantalla muestra al MSP la fecha de nacimiento, el género ni los talentos de otras personas.

## 2 Supervisión del MSP

### Panel de huertos

- Lista de todos los huertos con comunidad, tipo de comunidad, provincia, parroquia, estado de validación, si tiene ubicación en el mapa y fecha de la última revisión.
- Filtros por provincia y por estado. Se muestran 20 huertos por página: primero los pendientes y después por nombre de comunidad.

### Ficha del huerto en solo lectura

- Comunidad: nombre, tipo y contacto del responsable (nombre, teléfono y correo).
- Huerto: provincia, parroquia, dirección, coordenadas, área, diseños, abonos, cerca, suelo y fuente de agua.
- Plantas elegidas con método, estado y avance; avance del huerto y puntos de la comunidad.
- Historial de actividades con actor, fecha, tipo, nota y anulaciones.
- Miembros con nombre, puntos y nivel.
- Historial de revisiones del huerto: estado, motivo, autor y fecha.
- La ficha no tiene formularios de edición, salvo los botones de validar y rechazar.

### Validación

| Estado | Cuándo |
| --- | --- |
| Pendiente | Estado inicial de todo huerto, incluidos los creados en V1. También después de cada cambio de configuración que haga el responsable. |
| Validado | El MSP confirma que la información es verídica. Puede añadir una observación. |
| Rechazado | El MSP indica un motivo obligatorio. |

- Validar o rechazar pide una confirmación que resume la decisión. Cada revisión guarda estado, motivo, autor y fecha en el historial de revisiones, que solo crece.
- Un huerto en cualquier estado se puede revisar de nuevo.
- Si el huerto cambió mientras el MSP lo revisaba, la decisión se rechaza con el mensaje de volver a cargar la ficha. Así no se valida una configuración que el MSP no vio.
- El responsable ve el estado y el último motivo en «Mi huerto». Si el huerto está validado, el configurador avisa antes de guardar que los cambios lo devolverán a pendiente.
- El huerto vuelve a pendiente cuando el responsable guarda un cambio real en provincia, parroquia, dirección, coordenadas, área, diseños, abonos, cerca, suelo o fuente de agua. Esa vuelta se registra en el historial con el responsable como autor. Guardar sin cambios, elegir o retirar plantas, marcar materiales o registrar actividades no cambian la validación.
- Solo los huertos validados aparecen ante otras comunidades en el mapa y en el ranking nacional.

## 3 Ubicación y mapa

### Ubicación del huerto

- La provincia pasa de texto libre a una lista de las 24 provincias del Ecuador. Parroquia y dirección siguen siendo manuales.
- Las coordenadas son opcionales: latitud y longitud con hasta 6 decimales. Se fijan de tres maneras:
  - con un clic en el mapa del configurador;
  - con el botón «Usar mi ubicación», para el cual el navegador pide permiso;
  - escribiéndolas a mano.
- Sin JavaScript o sin conexión al mapa, los campos numéricos siguen funcionando.
- El servidor exige ambas coordenadas o ninguna, y que estén dentro de un rectángulo que contiene al Ecuador continental y a Galápagos: latitud de −5,1 a 1,7 y longitud de −92,1 a −75,1.
- Ese rectángulo también incluye mar y zonas de países vecinos. El MSP comprueba la ubicación real al validar.
- Solo el responsable edita la ubicación, como parte del configurador.

### Mapa del Ecuador

- Es una página del menú para todas las cuentas, con fondo de OpenStreetMap centrado en el Ecuador.
- Participantes y responsables ven los huertos validados de todas las comunidades y su propio huerto en cualquier estado, marcado como «Tu huerto».
- El MSP ve todos los huertos con ubicación, con un color y un texto por estado. El estado nunca se indica solo con color.
- Cada marcador muestra comunidad, tipo de comunidad, provincia, parroquia, número de plantas y estado. No muestra dirección, contacto ni nombres de personas.
- El navegador recibe las coordenadas de otras comunidades redondeadas a 2 decimales, unos 1,1 km. Solo el propio huerto y el MSP reciben las coordenadas exactas.
- Debajo del mapa hay una lista con la misma información, útil con lector de pantalla o sin conexión al mapa.
- Los huertos sin coordenadas no aparecen en el mapa. El MSP los identifica en el panel.

## 4 Foro

### Publicaciones

- Hay un único foro común a todas las comunidades. Leer y publicar requiere sesión y tener aceptadas las reglas del foro.
- Un tema tiene título (5 a 120 caracteres), texto (10 a 3000), una planta opcional del catálogo y una imagen opcional. Una respuesta tiene texto (2 a 3000) y una imagen opcional.
- El texto es simple: no admite HTML ni formato y conserva los saltos de línea. Un código HTML escrito por alguien se muestra como texto.
- Cada publicación muestra su autor y su fecha. Las cuentas MSP llevan la etiqueta «MSP».
- La lista de temas se ordena por la última actividad visible y muestra 20 temas por página con su número de respuestas.
- El autor no edita ni borra sus publicaciones en V2. Para retirar una, la reporta y el MSP decide.
- Un aviso fijo indica que la información del foro es educativa y no reemplaza la atención médica.

### Imágenes

- Se admite una imagen por publicación, en formato JPG o PNG, de hasta 2 MB y hasta 4000 × 4000 píxeles. No se admiten videos ni otros archivos.
- El servidor comprueba el contenido real del archivo, no solo su extensión.
- La imagen se reduce a 1600 píxeles en su lado mayor, se le quitan los metadatos (incluida la ubicación GPS de la cámara) y se guarda con un nombre aleatorio.
- La descripción de la imagen es obligatoria (5 a 150 caracteres) y se usa como texto alternativo.

### Reportes y moderación

- Cualquier cuenta puede reportar una vez cada tema o respuesta visible. El motivo es uno de estos:
  - información falsa o peligrosa para la salud;
  - lenguaje ofensivo o discriminatorio;
  - publicidad o spam;
  - datos personales expuestos;
  - otro, que exige un detalle.
- El MSP ve los reportes pendientes agrupados por publicación y puede:
  - ocultar la publicación con un motivo obligatorio, lo que atiende sus reportes;
  - descartar los reportes;
  - restaurar una publicación oculta con un motivo.
- También puede ocultar una publicación sin que exista un reporte. Todas las acciones piden confirmación y guardan autor y fecha.
- Una publicación oculta no se borra: los demás ven «Publicación ocultada por moderación del MSP» con la fecha, el autor ve además el motivo y el MSP ve el contenido.
- Ocultar un tema oculta también sus respuestas. Un contenido oculto no recibe respuestas ni reportes.
- **Limitación aceptada:** el archivo de imagen de una publicación oculta sigue en el servidor. Su dirección deja de mostrarse, pero quien la haya copiado antes todavía puede abrirla.

## 5 Rankings

- El ranking nacional incluye solo comunidades con huerto validado. Muestra posición, comunidad, provincia y puntos de la comunidad: la suma de los puntos otorgados en actividades activas, igual que en V1.
- El ranking de la comunidad muestra a sus miembros con puntos y nivel, información que ya era visible en V1.
- En el ranking nacional las comunidades empatadas comparten posición (1, 1, 3) y se ordenan por nombre.
- Los rankings se calculan desde el historial activo, sin totales guardados, de modo que una anulación los actualiza. Nunca muestran nombres de personas de otras comunidades.
- El MSP consulta el ranking nacional.

## 6 Nombre, fuentes y avisos

- El nombre del producto aparece en el título de las páginas, el menú, la pantalla de acceso, el README y el informe.
- La página de fuentes reúne, por secciones:
  - el documento de lineamientos del MSP de 2017;
  - las fuentes de cada ficha y los datos de autor y licencia de cada foto;
  - las fuentes de las guías;
  - la fuente del calendario lunar (USNO);
  - la atribución de OpenStreetMap.

  Cada fuente enlaza a su ficha o guía.
- Los eventos lunares se amplían hasta el 31 de marzo de 2027, para que el calendario tenga datos durante la evaluación.

## 7 Lo que se conserva de V1

Se conservan sin cambios de reglas:

- las 18 fichas y las 13 guías;
- el calendario lunar;
- el registro de actividades con sus plazos de 15 y 10 días;
- la anulación;
- los puntos, niveles y maestro;
- el huerto virtual por tarjetas;
- los materiales con casilla de disponibilidad.

Los únicos cambios a reglas de V1 son la lista de provincias, la ubicación y la validación del huerto.

## 8 Requisitos de calidad (ISO/IEC 25010:2023)

### Priorización de las nueve características y sus cuarenta subcaracterísticas

| Característica | Prioridad | Subcaracterísticas priorizadas | No priorizadas en V2 y motivo |
| --- | --- | --- | --- |
| Adecuación funcional | Alta | Completitud, corrección y pertinencia funcional | — |
| Capacidad de interacción | Alta | Operabilidad (facilidad de operación), protección contra errores de usuario, involucramiento del usuario, inclusividad y autodescriptividad | Reconocibilidad de la adecuación, aprendizabilidad y asistencia al usuario: cubiertas en parte por las ayudas de V1; no se miden. |
| Fiabilidad | Alta | Ausencia de fallos, disponibilidad y recuperabilidad | Tolerancia a fallos: un solo servidor gratuito, sin redundancia. |
| Seguridad | Alta | Confidencialidad, integridad, autenticidad y responsabilidad | No repudio: no hay firma digital. Resistencia: no hay pruebas de penetración ni límite de intentos. |
| Mantenibilidad | Alta | Modularidad, analizabilidad, modificabilidad y capacidad para ser probado | Reusabilidad: no se construyen componentes para otros sistemas. |
| Flexibilidad | Alta | Adaptabilidad, escalabilidad e instalabilidad | Reemplazabilidad: el producto no sustituye a otro sistema. |
| Protección | Media | Advertencia de peligro | Restricción operativa, identificación de riesgos, a prueba de fallos e integración segura: el producto no controla equipos ni procesos físicos. |
| Eficiencia de desempeño | Media | Comportamiento temporal (consultas acotadas y paginación) | Utilización de recursos y capacidad: no hay pruebas de carga. |
| Compatibilidad | Baja | — | Coexistencia e interoperabilidad: solo se consume el mapa de OpenStreetMap; no hay intercambio de datos. |

Se priorizan 24 de las 40 subcaracterísticas. Las cinco características que la retroalimentación general marca como indispensables tienen prioridad alta.

### Requisitos de calidad

Cada requisito tiene un criterio medible y un caso de prueba que lo comprueba. Los casos están en el plan de trabajo.

| ID | Característica y subcaracterística | Requisito medible | Se comprueba en |
| --- | --- | --- | --- |
| RC-01 | Adecuación funcional: completitud y corrección | Las 21 historias cumplen sus criterios; CP-01 a CP-16 aprobados. | CP-01 a CP-16 |
| RC-02 | Interacción: operabilidad y autodescriptividad | Cada error se muestra junto al campo, con la causa y la forma de corregirlo, y el formulario conserva lo escrito. Toda acción que anula, retira, valida, rechaza, oculta o restaura pide confirmación con un resumen. | CP-17 |
| RC-03 | Interacción: protección contra errores de usuario | Longitudes, tamaño y tipo de imagen, coordenadas y provincia se validan en el servidor con un mensaje claro. El configurador avisa antes de devolver a pendiente un huerto validado. | CP-13, CP-14, CP-17 |
| RC-04 | Interacción: involucramiento del usuario | Mapa, rankings, foro y estado de validación se alcanzan desde el menú en dos clics como máximo. | CP-17 |
| RC-05 | Interacción: inclusividad | Lighthouse Accesibilidad ≥ 90 en ocho pantallas (acceso, registro, Mi huerto, configurador, mapa, foro, tema y panel MSP). Todo se opera con teclado. Las imágenes tienen texto alternativo. El mapa tiene una lista equivalente y los estados no dependen solo del color. | CP-17 |
| RC-06 | Fiabilidad: ausencia de fallos | El 100 % de las pruebas automáticas pasan. Al entregar no hay defectos abiertos de severidad alta ni respuestas 500 en el recorrido CP-10. | CP-10, CP-19, CP-20 |
| RC-07 | Fiabilidad: disponibilidad y recuperabilidad | El enlace HTTPS responde en la verificación diaria del 11 al 15 de diciembre. Se respalda la base antes de cada redespliegue y la restauración se prueba una vez. | CP-19 |
| RC-08 | Seguridad: confidencialidad | En el despliegue: DEBUG desactivado, clave secreta fuera de Git, HTTPS y cookies seguras. Nacimiento, género y talentos nunca llegan a otras cuentas ni al MSP. El mapa no envía la dirección ni el contacto y redondea las coordenadas ajenas. Las imágenes se guardan sin metadatos. | CP-18 |
| RC-09 | Seguridad: integridad | CSRF en todas las escrituras. Una matriz automatizada comprueba los permisos por perfil en el servidor. El huerto vuelve a pendiente al cambiar. Una revisión desactualizada se rechaza. La moderación oculta sin borrar. | CP-12, CP-18 |
| RC-10 | Seguridad: autenticidad y responsabilidad | Las cuentas MSP se crean solo por comando. Validaciones, rechazos, ocultamientos, restauraciones y vueltas a pendiente guardan autor y fecha. `manage.py check --deploy` no da advertencias, salvo las justificadas por escrito en `docs/v2/despliegue.md`. | CP-11, CP-18 |
| RC-11 | Mantenibilidad: modularidad, analizabilidad y modificabilidad | Siete aplicaciones con `servicios.py` y sin dependencias circulares: los módulos inferiores no importan a los superiores. Ruff sin errores con la configuración del repositorio. Cada función pública de los servicios tiene docstring y los nombres siguen la convención en español de V1. | CP-20 |
| RC-12 | Mantenibilidad: capacidad para ser probado | Cobertura de líneas ≥ 80 % en las aplicaciones del dominio, medida con coverage.py. Cada regla nueva tiene al menos una prueba automática. | CP-20 |
| RC-13 | Flexibilidad: adaptabilidad | Sin desplazamiento horizontal a 360, 768 y 1366 píxeles de ancho. Funciona en Chrome, Firefox, Edge y un navegador de celular. | CP-17, CP-20 |
| RC-14 | Flexibilidad: escalabilidad; desempeño: comportamiento temporal | El panel y el foro muestran 20 elementos por página. El número de consultas a la base es el mismo con 2 y con 10 registros en el panel, el mapa, los rankings y la lista del foro, comprobado con `assertNumQueries`. La configuración se hace por variables de entorno. | CP-20 |
| RC-15 | Protección: advertencia de peligro | Las fichas y el foro muestran que la información es educativa y no reemplaza la atención médica. El reporte tiene el motivo «información falsa o peligrosa para la salud». | CP-14, CP-15 |
| RC-16 | Flexibilidad: instalabilidad | La instalación local desde el README y el despliegue desde `docs/v2/despliegue.md` se reproducen por una persona distinta de su autor. | CP-10, CP-19 |

**Límite conocido de escalabilidad:** SQLite serializa las escrituras y PythonAnywhere gratuito da un solo proceso. Es suficiente para la evaluación del curso, pero no para un uso nacional real, que requeriría PostgreSQL y otro plan de alojamiento.

## Fuera de V2

- Representación gráfica del huerto (gemelo digital) con tipo de huerto y cerca dibujados. Se conserva la vista por tarjetas de V1.
- Respuestas automáticas de IA en el foro.
- Indicadores, estadísticas y exportación de datos para el MSP.
- Gestión del catálogo general por el MSP y plantas fuera del catálogo para un huerto.
- Evidencias fotográficas de las actividades y videos en cualquier parte del producto.
- Misiones, retos, insignias, certificaciones y registro de horas trabajadas.
- Bodega con cantidades, costos o compras.
- Editar o borrar publicaciones por su autor, notificaciones por correo y recuperación de contraseña por correo.
- Límite de intentos de inicio de sesión, registro público de cuentas MSP, varias comunidades por cuenta, traslado de miembros, delegación del responsable y varios ciclos por especie.
- Dominio propio, base de datos de servidor y alta disponibilidad.

## Historias de usuario y aceptación

Las historias HU-002, HU-003 y HU-005 a HU-012 de V1 se conservan sin cambios, con sus criterios del documento de alcance de V1. HU-001 y HU-004 se actualizan y se añaden nueve historias nuevas. Los requisitos de calidad RC-01 a RC-16 completan los criterios de todas las historias.

| ID e historia | Criterios de aceptación |
| --- | --- |
| HU-001 (actualizada)<br>Como persona usuaria, quiero registrarme, aceptar las condiciones y editar mi perfil para participar con mis datos. | Lo de V1. Además: tres aceptaciones obligatorias, separadas y sin marcar, con fecha y versión guardadas y textos consultables desde el perfil. Una cuenta sin las versiones vigentes debe aceptarlas antes de usar el producto. |
| HU-004 (actualizada)<br>Como responsable, quiero configurar el huerto, ubicarlo y elegir plantas para representar el cultivo. | Lo de V1. Además: provincia de la lista de 24. Coordenadas opcionales, ambas o ninguna, dentro del rectángulo del Ecuador. Un cambio real de configuración devuelve el huerto a pendiente y se registra; el configurador avisa antes. |
| HU-013<br>Como MSP, quiero ingresar con una cuenta de supervisor para revisar los huertos del país. | La cuenta se crea solo por comando. Sin comunidad: no puede crearla, unirse ni registrar actividades. Al entrar va al panel y ve un menú propio. Las rutas de supervisión responden 403 a otros perfiles. |
| HU-014<br>Como MSP, quiero consultar todos los huertos y su ficha para verificar su información. | Panel con filtros por provincia y estado y 20 huertos por página. La ficha es de solo lectura, con configuración, plantas, avance, historial, miembros y revisiones, y sin nacimiento, género ni talentos. |
| HU-015<br>Como MSP, quiero validar o rechazar un huerto para certificar la veracidad de su información. | Confirmación previa. El motivo es obligatorio al rechazar. Se guardan autor y fecha en el historial. Una revisión desactualizada se rechaza. El responsable ve el estado y el motivo. Solo los validados se muestran a otras comunidades. |
| HU-016<br>Como responsable, quiero ubicar mi huerto en un mapa para que el MSP y otras comunidades lo encuentren. | Clic en el mapa, «Usar mi ubicación» o escritura manual. Validación en el servidor. Funciona sin JavaScript. |
| HU-017<br>Como miembro o MSP, quiero ver el mapa del Ecuador con los huertos para conocer las comunidades existentes. | Visibilidad por perfil. Marcador sin dirección, contacto ni nombres. Coordenadas ajenas redondeadas. Lista equivalente. Estados con texto además del color. |
| HU-018<br>Como persona usuaria, quiero publicar temas y respuestas con una imagen opcional para compartir saberes. | Longitudes validadas. Texto simple con el HTML escapado. Imagen JPG o PNG de hasta 2 MB y 4000 px, reducida, sin metadatos y con descripción obligatoria. 20 temas por página. Aviso médico visible. |
| HU-019<br>Como persona usuaria, quiero reportar publicaciones inadecuadas; como MSP, quiero ocultarlas o restaurarlas para moderar el foro. | Un reporte por cuenta y publicación, con motivo. El MSP oculta, restaura o descarta con confirmación, motivo, autor y fecha. El contenido oculto se conserva y otros ven el aviso de moderación. Otros perfiles no moderan. |
| HU-020<br>Como miembro, quiero ver rankings para comparar el avance de las comunidades y motivarme. | Ranking nacional solo con huertos validados y empates con posición compartida. Ranking interno con puntos y nivel. Calculado desde las actividades activas. Sin nombres de personas de otras comunidades. |
| HU-021<br>Como persona usuaria, quiero consultar las fuentes de la información para confiar en ella. | Página con todas las fuentes por sección, licencias de las fotos y atribución del mapa, enlazadas a su ficha o guía. |

## Entregables de la versión 2

- Producto desplegado con un enlace HTTPS.
- Historias y requisitos de calidad actualizados.
- Arquitectura y diseño.
- Listado de herramientas y tecnologías.
- Código refactorizado en la carpeta `codigo/` y documentación en `docs/v2/`.
- Casos de prueba funcionales y de calidad con resultados reales: CP-01 a CP-20, todos ejecutados de nuevo.
- README dirigido a desarrolladores.
- Video de 5 a 10 minutos.
- Informe Proyecto-Version2-NovaAlexandria.pdf con la plantilla oficial, la declaración de uso de IA, el resumen de aprendizajes, los enlaces a GitHub, al producto y al video, y las referencias.

## Referencias del curso

- Proyecto: consigna «Proyecto: Producto Completo Versión 2» y retroalimentación específica de la entrega V1, aula virtual de Calidad de Software, ISWD652, período 2026B.
- Retroalimentación general versión 1, proyecto «Huertos medicinales comunitarios», ISWD652, 2026B.
- Dominio: Ministerio de Salud Pública del Ecuador, Implementación de huertos medicinales en los establecimientos de salud del primer nivel de atención. Lineamientos, 1.ª ed., Quito: Dirección Nacional de Salud Intercultural – MSP, 2017.
- Calidad: ISO/IEC 25010:2023, Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model.
- Mapa: OpenStreetMap, política de uso de teselas: https://operations.osmfoundation.org/policies/tiles/
