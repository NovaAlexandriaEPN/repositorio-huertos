from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils import timezone


def _fecha_y_version_juntas(prefijo: str) -> models.Q:
    """Condición: la fecha y la versión de una aceptación están ambas vacías o ambas informadas."""
    return models.Q(**{f"{prefijo}_fecha__isnull": True, f"{prefijo}_version": ""}) | (
        models.Q(**{f"{prefijo}_fecha__isnull": False}) & ~models.Q(**{f"{prefijo}_version": ""})
    )


class Usuario(AbstractUser):
    """Cuenta de acceso y datos personales del participante."""

    class Genero(models.TextChoices):
        NO_INDICA = "", "Prefiero no indicarlo"
        FEMENINO = "femenino", "Femenino"
        MASCULINO = "masculino", "Masculino"
        NO_BINARIO = "no_binario", "No binario"
        OTRO = "otro", "Otro"

    nombre_completo = models.CharField("nombre completo", max_length=150)
    fecha_nacimiento = models.DateField(
        "fecha de nacimiento",
        validators=[
            MaxValueValidator(
                timezone.localdate,
                message="La fecha de nacimiento no puede estar en el futuro.",
            ),
        ],
    )
    genero = models.CharField(
        "género",
        max_length=20,
        choices=Genero.choices,
        default=Genero.NO_INDICA,
        blank=True,
    )
    talentos_ancestrales = models.TextField("talentos ancestrales", blank=True)

    # Perfil de supervisión MSP (solo se asigna mediante crear_cuenta_msp).
    es_msp = models.BooleanField(
        "es supervisor del MSP", default=False, editable=False
    )

    # El servicio de registro completa ambos datos después de la aceptación.
    consentimiento_fecha = models.DateTimeField(
        "fecha de consentimiento", null=True, blank=True, editable=False
    )
    consentimiento_version = models.CharField(
        "versión del aviso aceptado", max_length=30, blank=True, editable=False
    )

    # Términos y reglas del foro (V2). El registro los guarda junto con el aviso
    # de datos; una cuenta creada en V1 los tiene vacíos hasta aceptarlos.
    terminos_fecha = models.DateTimeField(
        "fecha de aceptación de los términos", null=True, blank=True, editable=False
    )
    terminos_version = models.CharField(
        "versión de los términos aceptados", max_length=30, blank=True, editable=False
    )
    reglas_foro_fecha = models.DateTimeField(
        "fecha de aceptación de las reglas del foro", null=True, blank=True, editable=False
    )
    reglas_foro_version = models.CharField(
        "versión de las reglas del foro aceptadas", max_length=30, blank=True, editable=False
    )

    REQUIRED_FIELDS = ["nombre_completo", "fecha_nacimiento"]

    class Meta:
        constraints = [
            models.CheckConstraint(
                name="cuentas_usuario_consentimiento_completo",
                condition=(
                    models.Q(
                        consentimiento_fecha__isnull=True,
                        consentimiento_version="",
                    )
                    | (
                        models.Q(consentimiento_fecha__isnull=False)
                        & ~models.Q(consentimiento_version="")
                    )
                ),
                violation_error_message=(
                    "La fecha y la versión del consentimiento deben registrarse juntas."
                ),
            ),
            models.CheckConstraint(
                name="cuentas_usuario_terminos_completo",
                condition=_fecha_y_version_juntas("terminos"),
                violation_error_message=(
                    "La fecha y la versión de los términos deben registrarse juntas."
                ),
            ),
            models.CheckConstraint(
                name="cuentas_usuario_reglas_foro_completo",
                condition=_fecha_y_version_juntas("reglas_foro"),
                violation_error_message=(
                    "La fecha y la versión de las reglas del foro deben registrarse juntas."
                ),
            ),
        ]

    def get_full_name(self) -> str:
        """Usa el nombre completo del perfil en las consultas de Django."""
        return self.nombre_completo
