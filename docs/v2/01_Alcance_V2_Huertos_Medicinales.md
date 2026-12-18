# Alcance de la versión 2

Huertos medicinales comunitarios

Documento 2.1 | 1 de diciembre de 2026

## Propósito y fechas

La versión 2 conserva todo lo construido en la versión 1 y añade:

- la supervisión del Ministerio de Salud Pública (MSP), incluida la gestión del catálogo general de plantas;
- la geolocalización de los huertos en un mapa del Ecuador;
- un gemelo digital que dibuja cada huerto;
- evidencias fotográficas de las actividades;
- insignias y rankings;
- un foro moderado con imágenes y respuestas automáticas tomadas de las fichas.

También especifica y comprueba los requisitos de calidad de la norma ISO/IEC 25010:2023. Se mantienen Python 3.13, Django 5.2 LTS, plantillas HTML, Bootstrap y SQLite. La aplicación está publicada en <https://huertosnova.pythonanywhere.com> para que la profesora y el equipo evaluador la usen desde un computador, una tableta o un celular.

El desarrollo va del 1 al 13 de diciembre de 2026 y el código se congela el domingo 13 a las 23:59. Del 14 al 20 de diciembre se hacen las pruebas formales, las correcciones, la documentación y el video. El informe Proyecto-Version2-NovaAlexandria.pdf se entrega el lunes 21 de diciembre de 2026, a la hora indicada en el aula virtual.

**Nombre del producto:** "Huertos", decidido por el equipo el 30 de noviembre de 2026 (decisión D-01 del plan).

## Origen de los cambios

### Retroalimentación específica de la profesora

| Recomendación | Decisión en V2 |
| --- | --- |
| Incorporar el perfil y las funcionalidades del MSP | **Sí.** Cuenta de supervisor, panel de huertos, ficha de solo lectura, validación con motivo, moderación del foro y gestión del catálogo general. |
| Mapa interactivo del Ecuador con los huertos | **Sí.** Ubicación por coordenadas en el configurador y mapa con los huertos validados. |
| Sistema de puntajes y rankings | **Sí.** Se conservan los puntos y niveles de V1 y se añaden un ranking nacional de comunidades y un ranking interno. |
| Gamificación | **Sí.** Puntos, niveles, maestro, rankings e insignias. Misiones y retos quedan fuera. |
| Foro con respuestas automáticas de IA | **Foro sí; respuestas automáticas sí, sin IA.** Cuando un tema trata de una planta, el sistema responde con la información verificada de su ficha. No se usa IA por cuatro motivos: depende de un servicio externo con clave y costo, podría dar información de salud incorrecta, el plan gratuito de PythonAnywhere restringe las conexiones externas y sus respuestas no son repetibles para probarlas. |
| Indicar claramente las fuentes de información | **Sí.** Página de fuentes que reúne todas las referencias del producto. |
| Mejorar la gestión del catálogo de plantas | **Sí.** El MSP gestiona el catálogo general de plantas y el responsable gestiona las plantas de su huerto, como en V1. |

### Retroalimentación general del MSP

| Funcionalidad indispensable | Estado en V2 |
| --- | --- |
| Nombre del software | «Huertos». |
| Mapa del Ecuador con los huertos | Nuevo: sección 3. |
| Huerto virtual con tipo de huerto, cerca y plantas | Nuevo: gemelo digital, sección 8. Se conservan las tarjetas de V1. |
| Visualización de rankings | Nuevo: sección 6. |
| Saberes ancestrales y usos medicinales | Se conserva de V1. |
| Registro de actividades con evidencias, acorde al calendario lunar | Se conserva de V1 y se añaden evidencias fotográficas: sección 7. |
| Gamificación | Puntos, niveles, maestro, rankings e insignias: sección 6. |
| Validación de los huertos por el MSP | Nuevo: sección 2. |
| Foro con mecanismo de moderación | Nuevo: sección 4. |
| Gestión del catálogo general de plantas | Nuevo: sección 5. |
| Gestión de bodega | Se conserva la marca de disponibilidad de V1, sin cantidades. |
| Aceptación de términos y condiciones | Nuevo: sección 1. |
| Aceptación del uso de datos personales | Se conserva y se actualiza a la versión 2.0 del aviso. |
| Aceptación de las reglas del foro | Nuevo: sección 1. |
| Visualización de fuentes de información | Nuevo: sección 9. |

## 1 Cuentas, perfiles y aceptaciones

- Se mantienen el registro, el inicio y cierre de sesión y el perfil de V1.
- El registro muestra tres casillas obligatorias, separadas y sin marcar: términos y condiciones de uso (versión 1.0), aviso de datos personales (versión 2.0) y reglas de participación en el foro (versión 1.0). Los tres textos completos se pueden leer antes de aceptar y después desde el perfil. Se guardan la fecha y la versión de cada aceptación.
- Una cuenta que no tiene aceptadas las versiones vigentes, como todas las cuentas creadas en V1, pasa a una pantalla de aceptación al iniciar sesión. Hasta aceptar solo puede leer esos textos y cerrar sesión.
- La versión 2.0 del aviso de datos informa, además de lo de V1:
  - que el MSP consulta la información de los huertos, el contacto de la comunidad, los nombres del historial y las fotos de evidencia;
  - que el mapa muestra una ubicación aproximada del huerto;
  - que las publicaciones del foro muestran el nombre de su autor;
  - que las fotos no deben mostrar rostros ni datos personales.

| Perfil | Permisos |
| --- | --- |
| Participante | Los de V1. Además consulta el mapa, los rankings, sus insignias, el gemelo y las fuentes; añade fotos de evidencia a sus actividades; publica en el foro y reporta publicaciones. |
| Responsable | Los del participante. Además ubica el huerto en el mapa y ve el estado y el motivo de la validación. |
| Maestro | Sin cambios: reconocimiento de aprendizaje, no concede administración. |
| Supervisor MSP | Nuevo. Consulta todos los huertos, valida o rechaza, ve el mapa completo, modera el foro y gestiona el catálogo general de plantas. También consulta guía, calendario, rankings y fuentes, y puede publicar en el foro con la etiqueta «MSP». |

- La cuenta MSP la crea el equipo con un comando del servidor. No existe registro público de cuentas MSP ni una opción en el formulario de registro.
- Una cuenta MSP no pertenece a una comunidad, no puede crear una ni unirse a una y no registra actividades.
- Ninguna pantalla muestra al MSP la fecha de nacimiento, el género ni los talentos de otras personas.

## 2 Supervisión de huertos por el MSP

### Panel de huertos

- Lista de todos los huertos con comunidad, tipo de comunidad, provincia, parroquia, estado de validación, si tiene ubicación en el mapa y fecha de la última revisión.
- Filtros por provincia y por estado. Se muestran 20 huertos por página: primero los pendientes y después por nombre de comunidad.

### Ficha del huerto en solo lectura

- Comunidad: nombre, tipo y contacto del responsable (nombre, teléfono y correo).
- Huerto: provincia, parroquia, dirección, coordenadas, área, diseños, abonos, cerca, suelo y fuente de agua, con el gemelo digital.
- Plantas elegidas con método, estado y avance; avance del huerto y puntos de la comunidad.
- Historial de actividades con actor, fecha, tipo, nota, foto de evidencia y anulaciones.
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
- Un tema tiene título (5 a 120 caracteres), texto (10 a 3000), una planta opcional elegida entre las activas del catálogo y una imagen opcional. Una respuesta tiene texto (2 a 3000) y una imagen opcional.
- El texto es simple: no admite HTML ni formato y conserva los saltos de línea. Un código HTML escrito por alguien se muestra como texto.
- Cada publicación muestra su autor y su fecha. Las cuentas MSP llevan la etiqueta «MSP».
- La lista de temas se ordena por la última actividad visible y muestra 20 temas por página con su número de respuestas.
- El autor no edita ni borra sus publicaciones en V2. Para retirar una, la reporta y el MSP decide.
- Un aviso fijo indica que la información del foro es educativa y no reemplaza la atención médica.

### Respuesta automática con la ficha de la planta

- Cuando un tema se publica con una planta del catálogo, el sistema añade de inmediato una primera respuesta con la etiqueta «Respuesta automática: ficha del catálogo».
- La respuesta muestra nombre común y científico, usos documentados, contraindicaciones, fuentes, el aviso médico y un enlace a la ficha.
- El contenido se toma de la ficha vigente cada vez que se muestra, de modo que una corrección del MSP en la ficha también corrige las respuestas automáticas.
- No tiene autor humano, no usa IA y no adivina la planta a partir del texto: solo se genera si quien publica elige la planta.
- Se puede reportar y el MSP puede ocultarla, como cualquier publicación.

### Imágenes

Las imágenes del foro, las fotos de evidencia (sección 7) y las fotos del catálogo (sección 5) siguen las mismas reglas:

- una imagen por publicación, actividad o ficha;
- formato JPG o PNG, de hasta 2 MB y hasta 4000 × 4000 píxeles; no se admiten videos ni otros archivos;
- el servidor comprueba el contenido real del archivo, no solo su extensión;
- la imagen se reduce a 1600 píxeles en su lado mayor, se le quitan los metadatos (incluida la ubicación GPS de la cámara) y se guarda con un nombre aleatorio;
- una descripción de 5 a 150 caracteres es obligatoria y se usa como texto alternativo.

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
- También puede ocultar una publicación sin que exista un reporte. Todas las acciones piden confirmación y guardan autor y fecha. Un historial de moderación conserva cada ocultamiento y cada restauración, aunque una misma publicación se oculte varias veces.
- Una publicación oculta no se borra: los demás ven «Publicación ocultada por moderación del MSP» con la fecha, el autor ve además el motivo y el MSP ve el contenido.
- Ocultar un tema oculta también sus respuestas. Un contenido oculto no recibe respuestas ni reportes.
- **Limitación aceptada:** el archivo de imagen de una publicación oculta sigue en el servidor. Su dirección deja de mostrarse, pero quien la haya copiado antes todavía puede abrirla.

## 5 Catálogo general gestionado por el MSP

- El MSP ve todas las plantas, activas y retiradas, y puede crear una planta, editar su ficha, retirarla y reactivarla. Cada acción pide confirmación cuando corresponde.
- El formulario contiene los campos de la ficha de V1:
  - nombre común (obligatorio y único sin distinguir mayúsculas, tildes ni signos), nombre científico, familia y altitud;
  - otros nombres y partes utilizadas, uno por línea;
  - provincias de la lista de 24;
  - ciclo y cualidad ancestral;
  - usos documentados y contraindicaciones;
  - foto con descripción, autor, fuente y licencia, obligatorios si hay foto; una foto nueva reemplaza la anterior y la foto se puede quitar;
  - fuentes, una por línea con el formato «título | enlace»; al menos una fuente es obligatoria; el enlace es opcional y, si se escribe, empieza con http:// o https://;
  - campos no verificados, marcados en una lista.
- El código de una planta nueva se genera desde el nombre común y no se puede editar.
- No se borra ninguna planta. Una planta **retirada**:
  - no aparece en el catálogo ni para nuevas selecciones del huerto ni para temas nuevos del foro;
  - sigue visible en los huertos que ya la tienen, en el historial, en la ficha del huerto que ve el MSP y en el foro, con la etiqueta «Retirada del catálogo por el MSP».
- Cada ficha guarda quién la editó por última vez y cuándo. La ficha lo muestra como «Actualizada por el MSP el …» con la fecha, y la lista de gestión del MSP muestra también quién la editó.
- Si otra cuenta del MSP guarda la ficha mientras se editaba, el segundo guardado se rechaza con un aviso, para no borrar el primer cambio.
- Siguen siendo datos fijos del código: las guías de actividades, las opciones del huerto, los materiales y los eventos lunares.
- El comando `cargar_catalogo` no sobrescribe las ediciones del MSP. Las informa como «con contenido distinto».
- **El responsable gestiona el catálogo de su huerto** como en V1: elige plantas activas, cambia el método o retira una selección sin historial.

## 6 Rankings e insignias

### Rankings

- El ranking nacional incluye solo comunidades con huerto validado. Muestra posición, comunidad, provincia y puntos de la comunidad: la suma de los puntos otorgados en actividades activas, igual que en V1.
- El ranking de la comunidad muestra a sus miembros con puntos, nivel e insignias.
- En el ranking nacional las comunidades empatadas comparten posición (1, 1, 3) y se ordenan por nombre.
- Los rankings se calculan desde el historial activo, sin totales guardados, de modo que una anulación los actualiza. Nunca muestran nombres de personas de otras comunidades.
- El MSP consulta el ranking nacional.

### Insignias

Seis insignias personales. Se calculan desde las actividades activas que registró cada persona, sin guardarlas, de modo que una anulación puede retirarlas:

| Insignia | Se obtiene con |
| --- | --- |
| Primera siembra | Al menos una siembra |
| Cuidador constante | Al menos cinco cuidados de crecimiento o riegos |
| Guardián del saber | Al menos un ritual de siembra o ritual de gratitud |
| Primera cosecha | Al menos una cosecha |
| Empaque listo | Al menos un empaquetado y etiquetado |
| Manos versátiles | Al menos cinco tipos distintos de actividad |

- Las insignias no dan puntos y no cambian los niveles ni el nombramiento de maestro.
- Cada persona ve en «Mi huerto» las insignias obtenidas y las pendientes, con lo que falta para cada una. En el ranking de la comunidad se ven las obtenidas por cada miembro.

## 7 Actividades con evidencia fotográfica

- Al registrar una actividad, quien la registra puede añadir una foto opcional con su descripción, con las reglas de imágenes de la sección 4.
- La foto no se puede añadir ni cambiar después del registro. Una actividad anulada conserva su foto en el historial.
- La foto se ve en el historial de la comunidad y en la ficha del MSP, que la usa como evidencia al validar.
- El formulario recuerda que la foto no debe mostrar rostros ni datos personales.
- Se conservan todas las reglas de V1 sobre estados, plazos, puntos y anulaciones: la foto no cambia ninguna.

## 8 Gemelo digital del huerto

- «Mi huerto» y la ficha del MSP muestran un dibujo del huerto generado a partir de los datos que ya existen, sin datos nuevos:
  - **fondo:** color y textura según el tipo de suelo;
  - **borde:** estilo según la cerca (viva, natural, reciclada, metálica o convencional);
  - **zonas:** una por cada diseño elegido (en tierra, vertical, colgante o en piso);
  - **agua:** un ícono de la fuente de agua;
  - **plantas:** un ícono por planta elegida, con su nombre y su estado (planeada, sembrada, creciendo, cosechada, secando o empacada), indicado con color y con texto.
- Incluye una leyenda y una descripción textual para lector de pantalla. Las tarjetas de V1 se mantienen debajo del dibujo.
- El dibujo se actualiza solo al cambiar la configuración o al registrar o anular actividades. No tiene animaciones ni JavaScript.
- Lo ven los miembros de la comunidad y el MSP.

## 9 Nombre, fuentes y avisos

- El nombre «Huertos» aparece en el título de las páginas, el menú, la pantalla de acceso, el README y el informe.
- La página de fuentes reúne, por secciones:
  - el documento de lineamientos del MSP de 2017;
  - las fuentes de cada ficha y los datos de autor y licencia de cada foto;
  - las fuentes de las guías;
  - la fuente del calendario lunar (USNO);
  - la atribución de OpenStreetMap.

  Cada fuente enlaza a su ficha o guía.
- Los eventos lunares se amplían hasta el 31 de marzo de 2027, para que el calendario tenga datos durante la evaluación.
- El calendario se navega por mes y año. Su período se deduce de los eventos cargados (de septiembre de 2026 a marzo de 2027), sin años fijos en el código: añadir eventos amplía el período. Fuera de él se indica el período disponible y no se muestran fases cercanas, como en V1.

## 10 Lo que se conserva de V1

Se conservan sin cambios de reglas:

- las 18 fichas iniciales y las 13 guías;
- el calendario lunar;
- el registro de actividades con sus plazos de 15 y 10 días;
- la anulación;
- los puntos, niveles y maestro;
- el huerto virtual por tarjetas;
- los materiales con casilla de disponibilidad.

Los únicos cambios a reglas de V1 son la lista de provincias, la ubicación, la validación del huerto y que las plantas retiradas por el MSP no se pueden elegir.

## 11 Requisitos de calidad (ISO/IEC 25010:2023)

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

Se priorizan 24 de las 40 subcaracterísticas. Seis características tienen prioridad alta porque así lo pide la retroalimentación general de la versión 1: exige la funcionalidad completa, correcta y pertinente (adecuación funcional) y marca como indispensables la capacidad de interacción, la fiabilidad, la seguridad, la mantenibilidad y la flexibilidad.

### Requisitos de calidad

Cada requisito tiene un criterio medible y un caso de prueba que lo comprueba. Los casos están en el plan de trabajo.

| ID | Característica y subcaracterística | Requisito medible | Se comprueba en |
| --- | --- | --- | --- |
| RC-01 | Adecuación funcional: completitud y corrección | Las 24 historias cumplen sus criterios; CP-01 a CP-16 y CP-21 a CP-23 aprobados. | CP-01 a CP-16, CP-21 a CP-23 |
| RC-02 | Interacción: operabilidad y autodescriptividad | Cada error se muestra junto al campo, con la causa y la forma de corregirlo, y el formulario conserva lo escrito. Toda acción que anula, retira, valida, rechaza, oculta o restaura pide confirmación con un resumen. | CP-17 |
| RC-03 | Interacción: protección contra errores de usuario | Longitudes, imágenes, coordenadas, provincia y campos del catálogo se validan en el servidor con un mensaje claro. El configurador avisa antes de devolver a pendiente un huerto validado. | CP-13, CP-14, CP-17, CP-21 |
| RC-04 | Interacción: involucramiento del usuario | Mapa, rankings, insignias, foro y estado de validación se alcanzan desde el menú en dos clics como máximo. | CP-17 |
| RC-05 | Interacción: inclusividad | Lighthouse Accesibilidad ≥ 90 en ocho pantallas (acceso, registro, Mi huerto con gemelo, configurador, mapa, foro, tema y panel MSP). Todo se opera con teclado. Toda imagen y el gemelo tienen texto alternativo. El mapa tiene una lista equivalente y los estados no dependen solo del color. | CP-17 |
| RC-06 | Fiabilidad: ausencia de fallos | El 100 % de las pruebas automáticas pasan. Al entregar no hay defectos abiertos de severidad alta ni respuestas 500 en el recorrido CP-10. | CP-10, CP-19, CP-20 |
| RC-07 | Fiabilidad: disponibilidad y recuperabilidad | El enlace HTTPS responde en la verificación diaria del 14 al 21 de diciembre. Se respalda la base antes de cada redespliegue y la restauración se prueba una vez. | CP-19 |
| RC-08 | Seguridad: confidencialidad | En el despliegue: DEBUG desactivado, clave secreta fuera de Git, HTTPS y cookies seguras. Nacimiento, género y talentos nunca llegan a otras cuentas ni al MSP. El mapa no envía la dirección ni el contacto y redondea las coordenadas ajenas. Todas las imágenes se guardan sin metadatos. | CP-18 |
| RC-09 | Seguridad: integridad | CSRF en todas las escrituras. Permisos por perfil comprobados en el servidor. El huerto vuelve a pendiente al cambiar. Una revisión desactualizada se rechaza. La moderación y el retiro de plantas ocultan sin borrar. | CP-12, CP-18 |
| RC-10 | Seguridad: autenticidad y responsabilidad | Las cuentas MSP se crean solo por comando. Validaciones, rechazos, ocultamientos, restauraciones, vueltas a pendiente y ediciones del catálogo guardan autor y fecha. `manage.py check --deploy` no da advertencias, salvo las justificadas por escrito en `docs/v2/despliegue.md`. | CP-11, CP-18, CP-21 |
| RC-11 | Mantenibilidad: modularidad, analizabilidad y modificabilidad | Aplicaciones con `servicios.py` y sin dependencias circulares: los módulos inferiores no importan a los superiores. Ruff sin errores con la configuración del repositorio. Cada función pública de los servicios tiene docstring y los nombres siguen la convención en español de V1. | CP-20 |
| RC-12 | Mantenibilidad: capacidad para ser probado | Cobertura de líneas ≥ 80 % en las aplicaciones del dominio, medida con coverage.py. Cada regla nueva tiene al menos una prueba automática. | CP-20 |
| RC-13 | Flexibilidad: adaptabilidad | Sin desplazamiento horizontal a 360, 768 y 1366 píxeles de ancho. Funciona en Chrome, Firefox, Edge y un navegador de celular. | CP-17, CP-20 |
| RC-14 | Flexibilidad: escalabilidad; desempeño: comportamiento temporal | El panel y el foro muestran 20 elementos por página. El número de consultas a la base es el mismo con 2 y con 10 registros en el panel, el mapa, los rankings y la lista del foro, comprobado con `assertNumQueries`. La configuración se hace por variables de entorno. | CP-20 |
| RC-15 | Protección: advertencia de peligro | Las fichas, el foro y las respuestas automáticas muestran que la información es educativa y no reemplaza la atención médica. Las respuestas automáticas incluyen siempre las contraindicaciones. El reporte tiene el motivo «información falsa o peligrosa para la salud». | CP-14, CP-15 |
| RC-16 | Flexibilidad: instalabilidad | La instalación local desde el README y el despliegue desde `docs/v2/despliegue.md` se reproducen por una persona distinta de su autor. | CP-10, CP-19 |

**Prioridad de cada requisito:** cada requisito se prioriza por su propio impacto y riesgo, en lugar de heredar la prioridad de su característica. No se puede atender todo con la misma intensidad, así que la prioridad alta se reserva para los requisitos cuya falla impide usar el producto, expone datos o pone en riesgo la salud. Los requisitos de prioridad media o baja siguen siendo parte del alcance de la versión 2 y se comprueban igual, según las directrices del proyecto.

- Alta: RC-01, RC-08, RC-09 y RC-15.
- Media: RC-02, RC-03, RC-05, RC-06, RC-07, RC-10, RC-11, RC-12 y RC-13.
- Baja: RC-04, RC-14 y RC-16.

**Límite conocido de escalabilidad:** SQLite serializa las escrituras y PythonAnywhere gratuito da un solo proceso. Es suficiente para la evaluación del curso, pero no para un uso nacional real, que requeriría PostgreSQL y otro plan de alojamiento.

## Fuera de V2

- Respuestas generadas con IA en el foro.
- Indicadores, estadísticas y exportación de datos para el MSP.
- Gestión por el MSP de guías, opciones del huerto, materiales y eventos lunares.
- Plantas propias de un huerto que no estén en el catálogo general.
- Videos en cualquier parte del producto, y añadir o cambiar la foto de una actividad después de registrarla.
- Misiones, retos, certificaciones y registro de horas trabajadas.
- Animaciones o simulación del crecimiento en el gemelo digital.
- Bodega con cantidades, costos o compras.
- Editar o borrar publicaciones por su autor, notificaciones por correo y recuperación de contraseña por correo.
- Límite de intentos de inicio de sesión, registro público de cuentas MSP, varias comunidades por cuenta, traslado de miembros, delegación del responsable y varios ciclos por especie.
- Dominio propio, base de datos de servidor y alta disponibilidad.

## Historias de usuario

Las historias de usuario y sus criterios de aceptación se redactan en el documento de historias de usuario de la versión 2 (Word), que elabora el analista (tarea M0 del plan). Este alcance solo fija su numeración, para que el plan y los casos de prueba las citen igual. Los requisitos de calidad RC-01 a RC-16 completan los criterios de todas las historias.

| ID | Historia | Sección del alcance |
| --- | --- | --- |
| HU-001 a HU-012 | Las de V1. Se actualizan HU-001 (aceptaciones), HU-004 (provincias, ubicación, plantas activas y vuelta a pendiente) y HU-005 (plantas activas y retiradas) y HU-007 (calendario por mes y año hasta marzo de 2027). | 1, 3, 5, 9 y 10 |
| HU-013 | Cuenta de supervisor MSP | 1 |
| HU-014 | Panel y ficha de solo lectura de los huertos | 2 |
| HU-015 | Validación y rechazo de huertos | 2 |
| HU-016 | Ubicación del huerto | 3 |
| HU-017 | Mapa del Ecuador con los huertos | 3 |
| HU-018 | Foro con imágenes y respuesta automática con la ficha | 4 |
| HU-019 | Reportes y moderación del foro | 4 |
| HU-020 | Rankings e insignias | 6 |
| HU-021 | Página de fuentes | 9 |
| HU-022 | Gestión del catálogo general por el MSP | 5 |
| HU-023 | Gemelo digital del huerto | 8 |
| HU-024 | Evidencias fotográficas de las actividades | 7 |

## Entregables de la versión 2

- Producto desplegado con un enlace HTTPS.
- Documento de historias de usuario de la versión 2 (Word) y requisitos de calidad de este alcance.
- Arquitectura y diseño.
- Listado de herramientas y tecnologías.
- Código refactorizado en la carpeta `codigo/` y documentación en `docs/v2/`.
- Casos de prueba funcionales y de calidad con resultados reales: CP-01 a CP-23, todos ejecutados de nuevo.
- README dirigido a desarrolladores.
- Video de 5 a 10 minutos.
- Informe Proyecto-Version2-NovaAlexandria.pdf con la plantilla oficial, la declaración de uso de IA, el resumen de aprendizajes, los enlaces a GitHub, al producto y al video, y las referencias.

## Referencias del curso

- Proyecto: consigna «Proyecto: Producto Completo Versión 2» y retroalimentación específica de la entrega V1, aula virtual de Calidad de Software, ISWD652, período 2026B.
- Retroalimentación general versión 1, proyecto «Huertos medicinales comunitarios», ISWD652, 2026B.
- Dominio: Ministerio de Salud Pública del Ecuador, Implementación de huertos medicinales en los establecimientos de salud del primer nivel de atención. Lineamientos, 1.ª ed., Quito: Dirección Nacional de Salud Intercultural – MSP, 2017.
- Calidad: ISO/IEC 25010:2023, Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model.
- Mapa: OpenStreetMap, política de uso de teselas: https://operations.osmfoundation.org/policies/tiles/
