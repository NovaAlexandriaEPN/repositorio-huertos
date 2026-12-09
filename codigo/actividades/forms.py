"""
Formularios del módulo actividades (tareas F1, F3 y F4).

Validan la forma de los datos (campos obligatorios, fecha no futura, planta del huerto
y foto de evidencia opcional). Las reglas del dominio (plazos, puntos, permisos, Maestro)
están en servicios.py.
"""
import uuid

from django import forms
from django.utils import timezone

from comunidades.models import Miembro
from huertos.imagenes import procesar_imagen

from . import servicios
from .models import EVIDENCIA_DESCRIPCION_MAX, EVIDENCIA_DESCRIPCION_MIN, Actividad

LONGITUD_DESCRIPCION = {
    "min_length": "Escribe al menos %(limit_value)d caracteres (ahora tiene %(show_value)d).",
    "max_length": "Acórtalo a %(limit_value)d caracteres como máximo (ahora tiene %(show_value)d).",
}


class RegistroActividadForm(forms.Form):
    """Registro de una actividad con foto de evidencia opcional (HU-008 y HU-024).

    El campo oculto `uuid` identifica este envío: si el formulario se envía dos veces,
    el servicio reconoce el mismo UUID y no duplica la actividad ni sus puntos.
    """

    uuid = forms.UUIDField(widget=forms.HiddenInput)
    tipo = forms.ChoiceField(label="Actividad", choices=Actividad.Tipo.choices)
    planta = forms.ModelChoiceField(
        label="Planta del huerto",
        queryset=None,
        required=False,
        empty_label="Todo el huerto (preparación, diseño o ritual)",
        help_text=(
            "Preparación, diseño y ritual se registran para todo el huerto; "
            "las demás actividades, para una planta."
        ),
    )
    fecha = forms.DateTimeField(
        label="Fecha y hora en que se realizó (Ecuador)",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
    )
    detalles = forms.CharField(
        label="Observaciones",
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    evidencia = forms.FileField(
        label="Foto de evidencia",
        required=False,
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png"}),
        help_text="JPG o PNG de hasta 2 MB y 4000 × 4000 píxeles. Sin rostros ni datos personales.",
    )
    evidencia_descripcion = forms.CharField(
        label="Descripción de la foto",
        required=False,
        min_length=EVIDENCIA_DESCRIPCION_MIN,
        max_length=EVIDENCIA_DESCRIPCION_MAX,
        error_messages=LONGITUD_DESCRIPCION,
        help_text=(
            f"Obligatoria si adjuntas una foto, de {EVIDENCIA_DESCRIPCION_MIN} a "
            f"{EVIDENCIA_DESCRIPCION_MAX} caracteres. Se usa como texto alternativo."
        ),
    )

    def __init__(self, *args, huerto, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["planta"].queryset = huerto.plantas.select_related("planta").order_by(
            "planta__nombre_comun", "pk"
        )
        self.fields["planta"].label_from_instance = (
            lambda seleccion: f"{seleccion.planta.nombre_comun} ({seleccion.get_metodo_siembra_display()})"
        )
        if not self.is_bound:
            self.fields["uuid"].initial = uuid.uuid4()
            self.fields["fecha"].initial = timezone.localtime().replace(second=0, microsecond=0)

    def clean_fecha(self):
        fecha = self.cleaned_data["fecha"]
        if fecha > timezone.now():
            raise forms.ValidationError("La fecha no puede ser futura.")
        return fecha

    def clean_evidencia(self):
        archivo = self.cleaned_data.get("evidencia")
        return procesar_imagen(archivo, "actividades") if archivo else None

    def clean(self):
        datos = super().clean()
        tipo = datos.get("tipo")
        planta = datos.get("planta")
        if tipo in Actividad.TIPOS_GENERALES and planta is not None:
            self.add_error(
                "planta",
                "Preparación, diseño y ritual se registran para todo el huerto: deja la planta vacía.",
            )
        elif tipo and tipo not in Actividad.TIPOS_GENERALES and planta is None:
            self.add_error("planta", "Elige la planta sobre la que se hizo esta actividad.")

        tiene_foto = bool(datos.get("evidencia"))
        descripcion = (datos.get("evidencia_descripcion") or "").strip()
        datos["evidencia_descripcion"] = descripcion
        if tiene_foto and not descripcion and "evidencia_descripcion" not in self.errors:
            self.add_error(
                "evidencia_descripcion",
                f"Describe la foto en {EVIDENCIA_DESCRIPCION_MIN} a "
                f"{EVIDENCIA_DESCRIPCION_MAX} caracteres para guardarla.",
            )
        if descripcion and not tiene_foto and "evidencia" not in self.errors:
            self.add_error("evidencia", "Adjunta la foto que describes o deja la descripción vacía.")
        return datos


class AnulacionActividadForm(forms.Form):
    """Motivo obligatorio para anular una actividad (HU-009)."""

    motivo = forms.CharField(
        label="Motivo de la anulación",
        min_length=1,
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text="Queda guardado junto con tu usuario y la fecha.",
    )


class NombramientoMaestroForm(forms.Form):
    """Nombramiento o sustitución del Maestro del huerto (HU-011).

    Solo lista miembros con al menos 100 puntos. El campo oculto `maestro_esperado` guarda
    qué Maestro había al abrir el formulario, para detectar si otra persona lo cambió.
    """

    candidato = forms.ModelChoiceField(label="Nuevo Maestro", queryset=Miembro.objects.none())
    motivo = forms.CharField(
        label="Motivo del nombramiento",
        min_length=1,
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text="Explica por qué esta persona puede guiar la siembra y el cuidado del huerto.",
    )
    maestro_esperado = forms.CharField(widget=forms.HiddenInput, required=False)

    def __init__(self, *args, huerto, **kwargs):
        super().__init__(*args, **kwargs)
        elegibles = servicios.candidatos_a_maestro(huerto)
        puntos = {miembro.pk: total for miembro, total in elegibles}
        self.fields["candidato"].queryset = Miembro.objects.filter(
            pk__in=puntos.keys()
        ).select_related("usuario")
        self.fields["candidato"].label_from_instance = lambda miembro: (
            f"{miembro.usuario.get_full_name() or miembro.usuario.username} ({puntos[miembro.pk]} puntos)"
        )
        if not self.is_bound:
            self.fields["maestro_esperado"].initial = str(huerto.maestro_id or "")

    def clean_maestro_esperado(self):
        valor = (self.cleaned_data.get("maestro_esperado") or "").strip()
        if not valor:
            return None
        if not valor.isdigit():
            raise forms.ValidationError("El formulario está dañado; recárgalo e inténtalo de nuevo.")
        return int(valor)
