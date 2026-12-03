"""Formularios del foro. El texto es simple: se guarda tal cual y se muestra escapado."""

from django import forms

from catalogo.models import Planta

from .models import TEXTO_MAX, TEXTO_RESPUESTA_MIN, TEXTO_TEMA_MIN, TITULO_MAX, TITULO_MIN

# Mensajes con la causa y la forma de corregirlo (RC-02).
LONGITUD = {
    "required": "Este campo es obligatorio: escribe el contenido antes de publicar.",
    "min_length": "Escribe al menos %(limit_value)d caracteres (ahora tiene %(show_value)d).",
    "max_length": "Acórtalo a %(limit_value)d caracteres como máximo (ahora tiene %(show_value)d).",
}


class TemaForm(forms.Form):
    titulo = forms.CharField(
        label="Título", min_length=TITULO_MIN, max_length=TITULO_MAX, error_messages=LONGITUD,
        help_text=f"De {TITULO_MIN} a {TITULO_MAX} caracteres.")
    texto = forms.CharField(
        label="Texto", min_length=TEXTO_TEMA_MIN, max_length=TEXTO_MAX, error_messages=LONGITUD,
        widget=forms.Textarea(attrs={"rows": 8}),
        help_text=f"De {TEXTO_TEMA_MIN} a {TEXTO_MAX} caracteres. Sin formato: los saltos de línea se conservan.")
    planta = forms.ModelChoiceField(
        label="Planta del catálogo (opcional)", required=False, empty_label="Ninguna",
        queryset=Planta.objects.order_by("nombre_comun"),
        error_messages={"invalid_choice": "Elige una planta de la lista o deja «Ninguna»."},
        help_text="Si eliges una planta, el tema muestra su ficha del catálogo.")


class RespuestaForm(forms.Form):
    texto = forms.CharField(
        label="Tu respuesta", min_length=TEXTO_RESPUESTA_MIN, max_length=TEXTO_MAX, error_messages=LONGITUD,
        widget=forms.Textarea(attrs={"rows": 5}),
        help_text=f"De {TEXTO_RESPUESTA_MIN} a {TEXTO_MAX} caracteres. Sin formato: los saltos de línea se conservan.")
