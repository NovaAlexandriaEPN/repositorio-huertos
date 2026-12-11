"""Formularios del foro. El texto es simple: se guarda tal cual y se muestra escapado."""

from django import forms

from catalogo.servicios import plantas_activas
from huertos.imagenes import procesar_imagen

from .models import (
    DESCRIPCION_IMAGEN_MAX,
    DESCRIPCION_IMAGEN_MIN,
    TEXTO_MAX,
    TEXTO_RESPUESTA_MIN,
    TEXTO_TEMA_MIN,
    TITULO_MAX,
    TITULO_MIN,
    Reporte,
)

# Mensajes con la causa y la forma de corregirlo (RC-02).
LONGITUD = {
    "required": "Este campo es obligatorio: escribe el contenido antes de publicar.",
    "min_length": "Escribe al menos %(limit_value)d caracteres (ahora tiene %(show_value)d).",
    "max_length": "Acórtalo a %(limit_value)d caracteres como máximo (ahora tiene %(show_value)d).",
}


class TextoField(forms.CharField):
    """Texto de varias líneas que cuenta cada salto como un carácter.

    El navegador envía los saltos de línea como \\r\\n; sin normalizarlos, un texto de
    3000 caracteres visibles se rechazaría por «tener» más (RC-03).
    """

    def to_python(self, value):
        valor = super().to_python(value)
        return valor.replace("\r\n", "\n").replace("\r", "\n")


class ImagenOpcionalMixin(forms.Form):
    """Una imagen opcional por publicación, con su descripción obligatoria (M1-04).

    El archivo se valida y limpia con procesar_imagen (F1): contenido real JPG o PNG,
    hasta 2 MB y 4000 × 4000 px; sale reducido, sin metadatos y con nombre aleatorio.
    """

    imagen = forms.FileField(
        label="Imagen (opcional)", required=False,
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png"}),
        help_text="JPG o PNG de hasta 2 MB y 4000 × 4000 píxeles. Sin rostros ni datos personales.")
    descripcion_imagen = forms.CharField(
        label="Descripción de la imagen", required=False,
        min_length=DESCRIPCION_IMAGEN_MIN, max_length=DESCRIPCION_IMAGEN_MAX, error_messages=LONGITUD,
        help_text=(f"Obligatoria si adjuntas una imagen, de {DESCRIPCION_IMAGEN_MIN} a "
                   f"{DESCRIPCION_IMAGEN_MAX} caracteres. La leen quienes usan lector de pantalla."))

    def clean_imagen(self):
        archivo = self.cleaned_data.get("imagen")
        return procesar_imagen(archivo, "foro") if archivo else None

    def clean(self):
        datos = super().clean()
        tiene_imagen = bool(datos.get("imagen"))
        descripcion = datos.get("descripcion_imagen", "")
        if tiene_imagen and not descripcion and "descripcion_imagen" not in self.errors:
            self.add_error("descripcion_imagen", "Describe la imagen en 5 a 150 caracteres para publicarla.")
        if descripcion and not tiene_imagen and "imagen" not in self.errors:
            self.add_error("imagen", "Adjunta la imagen que describes o deja la descripción vacía.")
        return datos


class TemaForm(ImagenOpcionalMixin, forms.Form):
    field_order = ["titulo", "texto", "planta", "imagen", "descripcion_imagen"]

    titulo = forms.CharField(
        label="Título", min_length=TITULO_MIN, max_length=TITULO_MAX, error_messages=LONGITUD,
        help_text=f"De {TITULO_MIN} a {TITULO_MAX} caracteres.")
    texto = TextoField(
        label="Texto", min_length=TEXTO_TEMA_MIN, max_length=TEXTO_MAX, error_messages=LONGITUD,
        widget=forms.Textarea(attrs={"rows": 8}),
        help_text=f"De {TEXTO_TEMA_MIN} a {TEXTO_MAX} caracteres. Sin formato: los saltos de línea se conservan.")
    planta = forms.ModelChoiceField(
        label="Planta del catálogo (opcional)", required=False, empty_label="Ninguna",
        queryset=plantas_activas().order_by("nombre_comun"),
        error_messages={"invalid_choice": "Elige una planta de la lista o deja «Ninguna»."},
        help_text="Si eliges una planta, el tema muestra su ficha del catálogo.")


class RespuestaForm(ImagenOpcionalMixin, forms.Form):
    field_order = ["texto", "imagen", "descripcion_imagen"]

    texto = TextoField(
        label="Tu respuesta", min_length=TEXTO_RESPUESTA_MIN, max_length=TEXTO_MAX, error_messages=LONGITUD,
        widget=forms.Textarea(attrs={"rows": 5}),
        help_text=f"De {TEXTO_RESPUESTA_MIN} a {TEXTO_MAX} caracteres. Sin formato: los saltos de línea se conservan.")



class ReporteForm(forms.Form):
    """Formulario para reportar una publicación visible del foro."""

    motivo = forms.ChoiceField(label="Motivo del reporte", choices=Reporte.Motivo.choices)
    detalle = TextoField(
        label="Detalle (obligatorio si eliges «Otro»)",
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def clean(self):
        datos = super().clean()
        motivo = datos.get("motivo")
        detalle = (datos.get("detalle") or "").strip()
        datos["detalle"] = detalle
        if motivo == Reporte.Motivo.OTRO and not detalle:
            self.add_error("detalle", "Explica brevemente el motivo del reporte.")
        return datos


class ModeracionMotivoForm(forms.Form):
    """Formulario con motivo obligatorio para ocultar o restaurar una publicación."""

    motivo = TextoField(
        label="Motivo",
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3}),
        error_messages={"required": "Indica el motivo de esta acción."},
    )

    def clean_motivo(self):
        motivo = (self.cleaned_data.get("motivo") or "").strip()
        if not motivo:
            raise forms.ValidationError("Indica el motivo de esta acción.")
        return motivo
