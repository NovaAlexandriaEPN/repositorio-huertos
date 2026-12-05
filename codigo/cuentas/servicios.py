from datetime import date

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from .aviso import AVISO_DATOS_VERSION, REGLAS_FORO_VERSION, TERMINOS_VERSION, TEXTOS_LEGALES
from .models import Usuario

# Cada texto legal (clave de TEXTOS_LEGALES) y los campos de Usuario donde se guarda su aceptación.
CAMPOS_ACEPTACION = {
    "terminos": ("terminos_version", "terminos_fecha"),
    "aviso_datos": ("consentimiento_version", "consentimiento_fecha"),
    "reglas_foro": ("reglas_foro_version", "reglas_foro_fecha"),
}

NOMBRES_TEXTOS = {
    "terminos": "los términos y condiciones",
    "aviso_datos": "el aviso de datos",
    "reglas_foro": "las reglas del foro",
}


def aceptaciones_pendientes(usuario) -> list[str]:
    """Claves de los textos legales cuya versión vigente la cuenta todavía no aceptó.

    Una cuenta de V1, una cuenta MSP recién creada o una cuenta que aceptó una
    versión anterior tienen textos pendientes. No consulta la base de datos.
    """
    return [
        clave
        for clave, (campo_version, _) in CAMPOS_ACEPTACION.items()
        if getattr(usuario, campo_version, "") != TEXTOS_LEGALES[clave]["version"]
    ]


def estado_aceptaciones(usuario) -> list[dict]:
    """Cada texto legal vigente con la versión y la fecha que aceptó la cuenta, para el perfil."""
    estado = []
    for clave, (campo_version, campo_fecha) in CAMPOS_ACEPTACION.items():
        texto = TEXTOS_LEGALES[clave]
        version_aceptada = getattr(usuario, campo_version, "")
        estado.append({
            "clave": clave,
            "texto": texto,
            "version_aceptada": version_aceptada,
            "fecha": getattr(usuario, campo_fecha, None),
            "vigente": version_aceptada == texto["version"],
        })
    return estado


def aceptar_condiciones(*, actor, aceptadas: dict[str, str]) -> Usuario:
    """Guarda las aceptaciones pendientes de la cuenta de la sesión.

    `aceptadas` relaciona cada clave de texto con la versión que la persona vio y
    aceptó. Se exigen todas las pendientes en su versión vigente y se guardan con
    la misma fecha y hora. Las aceptaciones que ya estaban vigentes no cambian.
    """
    if not actor.is_authenticated or not actor.is_active or actor.pk is None:
        raise PermissionDenied("Debes iniciar sesión para aceptar las condiciones.")

    with transaction.atomic():
        try:
            usuario = Usuario.objects.get(pk=actor.pk, is_active=True)
        except Usuario.DoesNotExist as error:
            raise PermissionDenied("La cuenta no está disponible.") from error

        pendientes = aceptaciones_pendientes(usuario)
        for clave in pendientes:
            if clave not in aceptadas:
                raise ValidationError(
                    {f"acepta_{clave}": f"Para continuar debes aceptar {NOMBRES_TEXTOS[clave]}."}
                )
            if aceptadas[clave] != TEXTOS_LEGALES[clave]["version"]:
                raise ValidationError(
                    f"Cambió el texto de {NOMBRES_TEXTOS[clave]}. Vuelve a cargar la página y revísalo."
                )

        ahora = timezone.now()
        campos = []
        for clave in pendientes:
            campo_version, campo_fecha = CAMPOS_ACEPTACION[clave]
            setattr(usuario, campo_version, TEXTOS_LEGALES[clave]["version"])
            setattr(usuario, campo_fecha, ahora)
            campos += [campo_version, campo_fecha]
        if campos:
            usuario.save(update_fields=campos)

    return usuario


def _exigir_aceptacion(*, campo: str, acepta: bool, version: str, vigente: str, nombre: str) -> None:
    """Rechaza una aceptación ausente o hecha sobre una versión que ya no está vigente."""
    if acepta is not True:
        raise ValidationError({campo: f"Para crear tu cuenta debes aceptar {nombre}."})
    if version != vigente:
        raise ValidationError(
            f"Cambió el texto de {nombre}. Vuelve a cargar la página y revísalo."
        )


def registrar_usuario(
    *,
    username: str,
    password: str,
    nombre_completo: str,
    fecha_nacimiento: date,
    acepta_terminos: bool,
    terminos_version: str,
    acepta_aviso: bool,
    aviso_version: str,
    acepta_reglas_foro: bool,
    reglas_foro_version: str,
    genero: str = "",
    talentos_ancestrales: str = "",
) -> Usuario:
    """Valida y guarda una cuenta con la constancia de las tres aceptaciones.

    Exige aceptar los términos y condiciones, el aviso de datos y las reglas del
    foro en su versión vigente. Las tres se guardan con la misma fecha y hora.
    """
    _exigir_aceptacion(campo="acepta_terminos", acepta=acepta_terminos, version=terminos_version,
                       vigente=TERMINOS_VERSION, nombre="los términos y condiciones")
    _exigir_aceptacion(campo="acepta_aviso", acepta=acepta_aviso, version=aviso_version,
                       vigente=AVISO_DATOS_VERSION, nombre="el aviso de datos")
    _exigir_aceptacion(campo="acepta_reglas_foro", acepta=acepta_reglas_foro, version=reglas_foro_version,
                       vigente=REGLAS_FORO_VERSION, nombre="las reglas del foro")

    ahora = timezone.now()
    usuario = Usuario(
        username=username.strip(),
        nombre_completo=nombre_completo.strip(),
        fecha_nacimiento=fecha_nacimiento,
        genero=genero,
        talentos_ancestrales=talentos_ancestrales.strip(),
        terminos_fecha=ahora,
        terminos_version=TERMINOS_VERSION,
        consentimiento_fecha=ahora,
        consentimiento_version=AVISO_DATOS_VERSION,
        reglas_foro_fecha=ahora,
        reglas_foro_version=REGLAS_FORO_VERSION,
    )
    usuario.full_clean(exclude=["password"])

    try:
        validate_password(password, user=usuario)
    except ValidationError as error:
        raise ValidationError({"password1": error.messages}) from error

    # El hash se calcula antes de abrir la transacción de escritura.
    usuario.set_password(password)
    try:
        with transaction.atomic():
            usuario.save()
    except IntegrityError as error:
        # Otra solicitud pudo ocupar el usuario después de su validación.
        if Usuario.objects.filter(username=usuario.username).exists():
            raise ValidationError(
                {"username": "Ya existe una cuenta con este usuario."}
            ) from error
        raise

    return usuario


def actualizar_perfil(
    *,
    actor: Usuario,
    nombre_completo: str,
    fecha_nacimiento: date,
    genero: str = "",
    talentos_ancestrales: str = "",
) -> Usuario:
    """Actualiza únicamente el perfil de la persona que actúa desde la sesión."""
    if not actor.is_authenticated or not actor.is_active or actor.pk is None:
        raise PermissionDenied("Debes iniciar sesión para editar tu perfil.")

    with transaction.atomic():
        try:
            usuario = Usuario.objects.get(pk=actor.pk, is_active=True)
        except Usuario.DoesNotExist as error:
            raise PermissionDenied("La cuenta no está disponible.") from error

        usuario.nombre_completo = nombre_completo.strip()
        usuario.fecha_nacimiento = fecha_nacimiento
        usuario.genero = genero
        usuario.talentos_ancestrales = talentos_ancestrales.strip()
        usuario.full_clean()
        # No sobrescribir contraseña, permisos ni constancia de consentimiento.
        usuario.save(
            update_fields=[
                "nombre_completo",
                "fecha_nacimiento",
                "genero",
                "talentos_ancestrales",
            ]
        )

    return usuario
