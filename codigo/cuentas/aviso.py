"""Textos legales que se aceptan al crear una cuenta, cada uno con su versión.

Cambiar el contenido de un texto exige subir su versión: las cuentas que
aceptaron una versión anterior deben aceptar la nueva antes de seguir usando el
producto. Las secciones son tuplas (título, texto) para mostrarlas con el
componente de plantilla de V1.
"""

# ---------------------------------------------------------------------------
# Aviso sobre el uso de los datos personales
# ---------------------------------------------------------------------------

AVISO_DATOS_VERSION = "2.0"

AVISO_DATOS_SECCIONES = (
    (
        "Proyecto y equipo a cargo",
        (
            "Huertos es un proyecto académico del equipo Nova Alexandria para la "
            "asignatura Calidad de Software de la Escuela Politécnica Nacional. El "
            "equipo está a cargo del desarrollo y mantenimiento de la aplicación."
        ),
    ),
    (
        "Datos solicitados",
        (
            "Solicitamos usuario, contraseña, nombre completo y fecha de nacimiento. "
            "Puedes dejar sin indicar el género y los talentos ancestrales. La "
            "contraseña se guarda mediante el sistema de hash de Django; no se conserva "
            "su texto original. Al registrar una actividad puedes añadir una foto de "
            "evidencia opcional."
        ),
    ),
    (
        "Para qué se utilizan",
        (
            "Los datos permiten identificar tu cuenta, participar en una comunidad, "
            "registrar tus actividades con su evidencia, mostrar los puntos, niveles, "
            "insignias y rankings, y publicar en el foro. La información de las plantas "
            "tiene una finalidad educativa."
        ),
    ),
    (
        "Visibilidad dentro de tu comunidad",
        (
            "Los miembros de tu comunidad pueden consultar tu nombre, puntos, nivel e "
            "insignias, y las fotos de evidencia de las actividades. El ranking "
            "nacional solo muestra comunidades, nunca nombres de personas. Tu fecha de "
            "nacimiento, tu género y tus talentos solo los ves tú en las pantallas de "
            "la aplicación; ni siquiera el responsable de la comunidad los ve."
        ),
    ),
    (
        "Supervisión del Ministerio de Salud Pública",
        (
            "Una cuenta de supervisión del MSP consulta la información de los huertos "
            "para validar que sea verídica: la configuración del huerto, sus plantas y "
            "actividades con sus fotos de evidencia, el contacto del responsable de la "
            "comunidad y los nombres que aparecen en el historial y en la lista de "
            "miembros. Esa cuenta nunca ve tu fecha de nacimiento, tu género ni tus "
            "talentos."
        ),
    ),
    (
        "Mapa de huertos",
        (
            "Si el responsable ubica el huerto, el mapa muestra a otras comunidades una "
            "ubicación aproximada, redondeada a unos 1,1 km, y solo cuando el huerto "
            "está validado por el MSP. El mapa nunca muestra la dirección, el contacto "
            "ni nombres de personas. La ubicación exacta solo la reciben tu comunidad y "
            "el MSP."
        ),
    ),
    (
        "Foro y fotos",
        (
            "Cada tema o respuesta que publiques muestra tu nombre y la fecha a todas "
            "las cuentas del producto. Las fotos del foro y las de evidencia no deben "
            "mostrar rostros ni datos personales. Las imágenes que superan 1600 píxeles "
            "en su lado mayor se reducen a ese tamaño. Todas se guardan sin metadatos, "
            "incluida la ubicación GPS de la cámara, y con un nombre aleatorio. Cada "
            "imagen se sirve desde una dirección pública: quien la conozca puede "
            "abrirla sin iniciar sesión, incluso si la publicación se oculta después."
        ),
    ),
    (
        "Almacenamiento y consultas",
        (
            "La aplicación se publica en un servidor de PythonAnywhere con conexión "
            "cifrada (HTTPS). El equipo de desarrollo puede acceder a la base de datos "
            "para mantenimiento, respaldos y demostración. Las pruebas y demostraciones "
            "se realizan con datos ficticios. Puedes dirigirte al equipo Nova "
            "Alexandria para consultar el uso de tus datos o solicitar una corrección."
        ),
    ),
    (
        "Aceptación del aviso",
        (
            "Crear la cuenta requiere que leas y aceptes este aviso. Guardamos la "
            "fecha, la hora y la versión que aceptaste. No se registra una aceptación "
            "por defecto. El aviso permanece consultable desde tu perfil. Si el aviso "
            "cambia de versión, deberás aceptarlo de nuevo antes de seguir usando la "
            "aplicación."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Términos y condiciones de uso
# ---------------------------------------------------------------------------

TERMINOS_VERSION = "1.0"

TERMINOS_SECCIONES = (
    (
        "Objeto",
        (
            "Huertos ayuda a las comunidades a organizar su huerto medicinal, consultar "
            "información sobre plantas y saberes ancestrales, registrar sus "
            "actividades, ver su huerto dibujado como gemelo digital, ganar insignias y "
            "participar en un foro común. Es un proyecto académico sin fines "
            "comerciales."
        ),
    ),
    (
        "Carácter educativo",
        (
            "La información de las fichas, las guías, el calendario, el foro y sus "
            "respuestas automáticas es educativa. No reemplaza la consulta ni la "
            "atención de personal de salud, no indica dosis y no debe usarse para "
            "diagnosticar ni tratar una enfermedad. Antes de consumir una planta, "
            "consulta a personal de salud."
        ),
    ),
    (
        "Cuenta y perfiles",
        (
            "Eres responsable de la información que registras y de mantener en secreto "
            "tu contraseña. Cada cuenta puede pertenecer a una sola comunidad. El "
            "responsable de la comunidad configura el huerto y anula registros "
            "erróneos; el maestro es un reconocimiento y no concede administración. Las "
            "cuentas de supervisión del MSP las crea el equipo, no pertenecen a ninguna "
            "comunidad y gestionan el catálogo general de plantas."
        ),
    ),
    (
        "Uso adecuado",
        (
            "Te comprometes a registrar actividades que realmente se hicieron, con "
            "fotos de evidencia que correspondan a ellas, a no intentar acceder a "
            "información de otras comunidades y a no alterar el funcionamiento de la "
            "aplicación. Los puntos y rankings reflejan el historial registrado; las "
            "anulaciones los actualizan."
        ),
    ),
    (
        "Validación del MSP",
        (
            "El MSP puede validar la información de un huerto, con una observación "
            "opcional, o rechazarla indicando un motivo. Un cambio en la configuración "
            "o la ubicación devuelve el huerto a pendiente hasta una nueva revisión. "
            "Solo los huertos validados se muestran a otras comunidades en el mapa y en "
            "el ranking nacional."
        ),
    ),
    (
        "Contenido que publicas",
        (
            "Lo que publicas en el foro y las fotos de evidencia deben ser tuyos o "
            "tener permiso para compartirlos. Al publicar en el foro autorizas que se "
            "muestre a las demás cuentas del producto; dentro de la aplicación, las "
            "fotos de evidencia solo las ven tu comunidad y el MSP. El foro se rige "
            "además por sus reglas de participación."
        ),
    ),
    (
        "Disponibilidad",
        (
            "La aplicación se ofrece durante la evaluación del proyecto en un servicio "
            "gratuito, sin garantía de disponibilidad permanente. El equipo puede "
            "interrumpirla para corregir defectos, actualizarla o restaurar un "
            "respaldo."
        ),
    ),
    (
        "Cambios en los términos",
        (
            "Si estos términos cambian, se publicará una nueva versión y deberás "
            "aceptarla antes de seguir usando la aplicación. Guardamos la fecha y la "
            "versión que aceptaste."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Reglas de participación en el foro
# ---------------------------------------------------------------------------

REGLAS_FORO_VERSION = "1.0"

REGLAS_FORO_SECCIONES = (
    (
        "Propósito del foro",
        (
            "El foro es un espacio común para compartir saberes, experiencias y dudas "
            "sobre los huertos medicinales. Leer y publicar requiere haber aceptado "
            "estas reglas."
        ),
    ),
    (
        "Respeto",
        (
            "Trata a todas las personas con respeto. No se admite lenguaje ofensivo, "
            "discriminatorio ni amenazas, por ningún motivo."
        ),
    ),
    (
        "Información sobre salud",
        (
            "Comparte la información como experiencia o saber, no como indicación "
            "médica. No publiques dosis, diagnósticos ni tratamientos, y cita la fuente "
            "cuando la tengas. Ante una duda de salud, consulta a personal de salud."
        ),
    ),
    (
        "Datos personales",
        (
            "No publiques teléfonos, direcciones, documentos de identidad ni otros "
            "datos personales, tuyos o de otras personas. No publiques imágenes en las "
            "que se vean rostros."
        ),
    ),
    (
        "Publicidad",
        ("No se admite publicidad, venta de productos ni mensajes repetitivos (spam)."),
    ),
    (
        "Imágenes",
        (
            "Puedes adjuntar una imagen JPG o PNG por publicación, de hasta 2 MB y 4000 "
            "por 4000 píxeles, con una descripción obligatoria de 5 a 150 caracteres "
            "que ayuda a quienes usan lector de pantalla. No se admiten videos. "
            "Comparte solo imágenes propias o con permiso, sin rostros ni datos "
            "personales."
        ),
    ),
    (
        "Respuestas automáticas",
        (
            "Si publicas un tema sobre una planta del catálogo, el sistema añade una "
            "respuesta con la etiqueta «Respuesta automática: ficha del catálogo». "
            "Muestra los datos vigentes de la ficha, sus contraindicaciones y fuentes. "
            "No usa inteligencia artificial y también se puede reportar."
        ),
    ),
    (
        "Publicaciones del MSP",
        (
            "El personal del MSP puede participar en el foro. Sus publicaciones se "
            "muestran con la etiqueta «MSP»."
        ),
    ),
    (
        "Reportes",
        (
            "Si una publicación incumple estas reglas, repórtala una vez indicando el "
            "motivo: información falsa o peligrosa para la salud, lenguaje ofensivo o "
            "discriminatorio, publicidad o spam, datos personales expuestos u otro "
            "motivo con un detalle."
        ),
    ),
    (
        "Moderación del MSP",
        (
            "El MSP revisa los reportes y puede ocultar una publicación o restaurarla, "
            "siempre indicando un motivo, o descartar los reportes. Una publicación "
            "oculta no se borra: las demás personas ven un aviso de moderación, y su "
            "autor ve además el motivo. Ocultar un tema oculta también sus respuestas."
        ),
    ),
    (
        "Edición de publicaciones",
        (
            "En esta versión no puedes editar ni borrar tus publicaciones. Si necesitas "
            "retirar una, repórtala y el MSP decidirá."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Textos vigentes, para la pantalla de aceptación y el perfil (tarea J4)
# ---------------------------------------------------------------------------

TEXTOS_LEGALES = {
    "terminos": {
        "titulo": "Términos y condiciones de uso",
        "version": TERMINOS_VERSION,
        "secciones": TERMINOS_SECCIONES,
    },
    "aviso_datos": {
        "titulo": "Aviso sobre el uso de tus datos",
        "version": AVISO_DATOS_VERSION,
        "secciones": AVISO_DATOS_SECCIONES,
    },
    "reglas_foro": {
        "titulo": "Reglas de participación en el foro",
        "version": REGLAS_FORO_VERSION,
        "secciones": REGLAS_FORO_SECCIONES,
    },
}
