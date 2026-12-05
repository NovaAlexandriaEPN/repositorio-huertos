"""Foro común: temas, respuestas (incluida la automática con la ficha) y reportes.

Los campos de moderación ya están aquí para que la respuesta automática (Juan)
y la moderación (Bryan) no necesiten migraciones propias. Nada se borra: las
referencias a cuentas usan PROTECT para no perder la historia.

Moderación (alcance §4, RC-10):
- En Tema y Respuesta, `oculto` y los campos del último ocultamiento y de la
  última restauración son el estado actual que muestran las pantallas.
- Moderacion es el historial completo: cada vez que el MSP oculta o restaura se
  crea una fila con la acción, el motivo, el autor y la fecha. Así ningún ciclo
  de ocultar y restaurar se pierde, haya o no reportes.
- ocultar() y restaurar() son el único camino para moderar: actualizan el estado
  y crean la fila del historial en la misma transacción, con el mismo autor,
  motivo y fecha. Solo una cuenta activa del MSP puede usarlos. La moderación
  (B4, foro/moderacion.py) los llama en lugar de escribir los campos.
"""

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone

from cuentas.permisos import es_msp

# Longitudes del alcance V2 (los formularios validan los mínimos).
TITULO_MIN, TITULO_MAX = 5, 120
TEXTO_TEMA_MIN, TEXTO_RESPUESTA_MIN, TEXTO_MAX = 10, 2, 3000
DESCRIPCION_IMAGEN_MIN, DESCRIPCION_IMAGEN_MAX = 5, 150
TEMAS_POR_PAGINA = 20

# Ocultar y restaurar guardan cada uno su motivo, autor y fecha (alcance §4, RC-10).
_SIN_OCULTAMIENTO = Q(motivo_ocultamiento="", ocultado_por__isnull=True, ocultado_en__isnull=True)
_CON_OCULTAMIENTO = ~Q(motivo_ocultamiento="") & Q(ocultado_por__isnull=False, ocultado_en__isnull=False)
_SIN_RESTAURACION = Q(motivo_restauracion="", restaurado_por__isnull=True, restaurado_en__isnull=True)
_CON_RESTAURACION = ~Q(motivo_restauracion="") & Q(restaurado_por__isnull=False, restaurado_en__isnull=False)
_IMAGEN_COHERENTE = Q(imagen="", descripcion_imagen="") | (~Q(imagen="") & ~Q(descripcion_imagen=""))


class Publicacion(models.Model):
    """Datos comunes de un tema y de una respuesta. No crea tabla."""

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="foro_%(class)ss",
        null=True, blank=True, editable=False)
    texto = models.TextField(max_length=TEXTO_MAX, blank=True)
    fecha = models.DateTimeField(default=timezone.now, editable=False)
    # procesar_imagen ya entrega el nombre final foro/AAAA/MM/<uuid4>.<ext>.
    imagen = models.ImageField(upload_to="", max_length=200, blank=True)
    descripcion_imagen = models.CharField("descripción de la imagen", max_length=DESCRIPCION_IMAGEN_MAX, blank=True)
    # Último ocultamiento y última restauración, cada uno con motivo, autor y fecha (B4 los escribe).
    oculto = models.BooleanField(default=False, editable=False)
    motivo_ocultamiento = models.TextField("motivo del ocultamiento", blank=True, editable=False)
    ocultado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+",
        null=True, blank=True, editable=False)
    ocultado_en = models.DateTimeField(null=True, blank=True, editable=False)
    motivo_restauracion = models.TextField("motivo de la restauración", blank=True, editable=False)
    restaurado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+",
        null=True, blank=True, editable=False)
    restaurado_en = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        abstract = True
        constraints = [
            models.CheckConstraint(name="%(class)s_ocultamiento_completo",
                                   condition=_SIN_OCULTAMIENTO | _CON_OCULTAMIENTO),
            models.CheckConstraint(name="%(class)s_restauracion_completa",
                                   condition=_SIN_RESTAURACION | _CON_RESTAURACION),
            models.CheckConstraint(name="%(class)s_oculto_con_motivo", condition=Q(oculto=False) | _CON_OCULTAMIENTO),
            # Solo se restaura lo que se ocultó y después de ocultarlo. Si vuelve a estar
            # oculto, el nuevo ocultamiento es posterior a la última restauración.
            models.CheckConstraint(name="%(class)s_restauracion_coherente", condition=(
                _SIN_RESTAURACION
                | (_CON_OCULTAMIENTO & Q(oculto=False, restaurado_en__gte=models.F("ocultado_en")))
                | (_CON_OCULTAMIENTO & Q(oculto=True, restaurado_en__lt=models.F("ocultado_en"))))),
            models.CheckConstraint(name="%(class)s_descripcion_con_imagen", condition=_IMAGEN_COHERENTE),
        ]


    # --- Moderación: único camino para ocultar y restaurar -------------------

    @staticmethod
    def _exigir_msp(autor):
        if not es_msp(autor):
            raise PermissionDenied("Solo el personal del MSP puede moderar el foro.")

    def _registrar(self, accion, autor, motivo, fecha):
        objetivo = {"tema": self} if isinstance(self, Tema) else {"respuesta": self}
        Moderacion.objects.create(accion=accion, motivo=motivo, autor=autor, fecha=fecha, **objetivo)

    @transaction.atomic
    def ocultar(self, autor, motivo):
        """Oculta la publicación y lo registra en el historial.

        Lanza PermissionDenied si el autor no es del MSP y ValidationError si no procede.
        """
        self._exigir_msp(autor)
        motivo = (motivo or "").strip()
        if not motivo:
            raise ValidationError("Indica el motivo del ocultamiento.")
        actual = type(self).objects.select_for_update().get(pk=self.pk)
        if actual.oculto:
            raise ValidationError("Esta publicación ya está oculta.")
        ahora = timezone.now()
        self.oculto, self.motivo_ocultamiento, self.ocultado_por, self.ocultado_en = True, motivo, autor, ahora
        self.save(update_fields=["oculto", "motivo_ocultamiento", "ocultado_por", "ocultado_en"])
        self._registrar(Moderacion.Accion.OCULTAR, autor, motivo, ahora)

    @transaction.atomic
    def restaurar(self, autor, motivo):
        """Vuelve a mostrar una publicación oculta y lo registra en el historial (mismas reglas)."""
        self._exigir_msp(autor)
        motivo = (motivo or "").strip()
        if not motivo:
            raise ValidationError("Indica el motivo de la restauración.")
        actual = type(self).objects.select_for_update().get(pk=self.pk)
        if not actual.oculto:
            raise ValidationError("Esta publicación no está oculta.")
        ahora = timezone.now()
        self.oculto, self.motivo_restauracion, self.restaurado_por, self.restaurado_en = False, motivo, autor, ahora
        self.save(update_fields=["oculto", "motivo_restauracion", "restaurado_por", "restaurado_en"])
        self._registrar(Moderacion.Accion.RESTAURAR, autor, motivo, ahora)


class Tema(Publicacion):
    """Tema del foro, con una planta del catálogo opcional."""

    titulo = models.CharField("título", max_length=TITULO_MAX)
    planta = models.ForeignKey(
        "catalogo.Planta", on_delete=models.PROTECT, related_name="temas_foro", null=True, blank=True)

    class Meta(Publicacion.Meta):
        constraints = [
            *Publicacion.Meta.constraints,
            models.CheckConstraint(name="tema_con_autor_titulo_y_texto",
                                   condition=Q(autor__isnull=False) & ~Q(titulo="") & ~Q(texto="")),
        ]
        indexes = [models.Index(fields=["-fecha"], name="tema_fecha_idx")]

    def __str__(self):
        return self.titulo


class Respuesta(Publicacion):
    """Respuesta de una cuenta o respuesta automática con la ficha de la planta del tema."""

    tema = models.ForeignKey(Tema, on_delete=models.PROTECT, related_name="respuestas")
    automatica = models.BooleanField(default=False, editable=False)

    class Meta(Publicacion.Meta):
        constraints = [
            *Publicacion.Meta.constraints,
            # La automática no tiene autor, texto ni imagen: lee la ficha vigente al mostrarse.
            models.CheckConstraint(name="respuesta_automatica_coherente", condition=(
                Q(automatica=True, autor__isnull=True, texto="", imagen="")
                | (Q(automatica=False, autor__isnull=False) & ~Q(texto="")))),
            models.UniqueConstraint(fields=["tema"], condition=Q(automatica=True),
                                    name="respuesta_automatica_unica"),
        ]
        ordering = ["fecha", "pk"]

    def __str__(self):
        return f"Respuesta a «{self.tema}»"


class Reporte(models.Model):
    """Reporte de una cuenta sobre un tema o una respuesta, que revisa el MSP."""

    class Motivo(models.TextChoices):
        FALSA_PELIGROSA = "falsa_peligrosa", "Información falsa o peligrosa para la salud"
        OFENSIVO = "ofensivo", "Lenguaje ofensivo o discriminatorio"
        SPAM = "spam", "Publicidad o spam"
        DATOS_PERSONALES = "datos_personales", "Datos personales expuestos"
        OTRO = "otro", "Otro"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        ATENDIDO = "atendido", "Atendido"
        DESCARTADO = "descartado", "Descartado"

    cuenta = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reportes_foro", editable=False)
    tema = models.ForeignKey(Tema, on_delete=models.PROTECT, related_name="reportes", null=True, blank=True)
    respuesta = models.ForeignKey(
        Respuesta, on_delete=models.PROTECT, related_name="reportes", null=True, blank=True)
    motivo = models.CharField(max_length=20, choices=Motivo.choices)
    detalle = models.TextField(max_length=500, blank=True)
    fecha = models.DateTimeField(default=timezone.now, editable=False)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE, editable=False)
    resuelto_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+",
        null=True, blank=True, editable=False)
    resuelto_en = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        constraints = [
            models.CheckConstraint(name="reporte_un_solo_objetivo", condition=(
                Q(tema__isnull=False, respuesta__isnull=True) | Q(tema__isnull=True, respuesta__isnull=False))),
            models.UniqueConstraint(fields=["cuenta", "tema"], condition=Q(tema__isnull=False),
                                    name="reporte_unico_por_tema"),
            models.UniqueConstraint(fields=["cuenta", "respuesta"], condition=Q(respuesta__isnull=False),
                                    name="reporte_unico_por_respuesta"),
            models.CheckConstraint(name="reporte_motivo_valido", condition=Q(motivo__in=[
                "falsa_peligrosa", "ofensivo", "spam", "datos_personales", "otro"])),
            models.CheckConstraint(name="reporte_detalle_si_otro", condition=~Q(motivo="otro") | ~Q(detalle="")),
            models.CheckConstraint(name="reporte_resolucion_coherente", condition=(
                Q(estado="pendiente", resuelto_por__isnull=True, resuelto_en__isnull=True)
                | Q(estado__in=["atendido", "descartado"], resuelto_por__isnull=False, resuelto_en__isnull=False))),
        ]
        indexes = [models.Index(fields=["estado", "fecha"], name="reporte_estado_fecha_idx")]

    def __str__(self):
        return f"Reporte {self.get_motivo_display()} ({self.get_estado_display()})"

    @property
    def publicacion(self):
        """Tema o respuesta reportada."""
        return self.tema or self.respuesta


class Moderacion(models.Model):
    """Historial de moderación: cada vez que el MSP oculta o restaura un tema o una respuesta.

    B4 crea una fila por acción en la misma transacción en que actualiza la publicación.
    """

    class Accion(models.TextChoices):
        OCULTAR = "ocultar", "Ocultar"
        RESTAURAR = "restaurar", "Restaurar"

    tema = models.ForeignKey(Tema, on_delete=models.PROTECT, related_name="moderaciones", null=True, blank=True)
    respuesta = models.ForeignKey(
        Respuesta, on_delete=models.PROTECT, related_name="moderaciones", null=True, blank=True)
    accion = models.CharField(max_length=10, choices=Accion.choices)
    motivo = models.TextField()
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    fecha = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.CheckConstraint(name="moderacion_un_solo_objetivo", condition=(
                Q(tema__isnull=False, respuesta__isnull=True) | Q(tema__isnull=True, respuesta__isnull=False))),
            models.CheckConstraint(name="moderacion_accion_valida", condition=Q(accion__in=["ocultar", "restaurar"])),
            models.CheckConstraint(name="moderacion_con_motivo", condition=~Q(motivo="")),
        ]
        ordering = ["fecha", "pk"]

    def __str__(self):
        return f"{self.get_accion_display()} ({self.fecha:%Y-%m-%d %H:%M})"

    @property
    def publicacion(self):
        """Tema o respuesta moderada."""
        return self.tema or self.respuesta

