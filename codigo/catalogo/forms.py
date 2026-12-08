"""Formulario del MSP para crear y editar fichas del catálogo (M3a).

Convierte lo que escribe el MSP en los valores de la ficha: listas de textos
para los campos de una entrada por línea, None para los datos pendientes y pares
(título, enlace) para las fuentes. Las reglas de guardado están en servicios.py.
"""
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from comunidades.provincias import Provincia

from . import servicios
from .models import Planta

LINEAS_MAX = 30
LINEA_MAX = 120
TEXTO_MAX = 3000
FUENTE_TITULO_MAX = 300

# Campos que el MSP puede marcar como no verificados, con el nombre que ve en la ficha.
CAMPOS_VERIFICABLES = [
    ("nombre_cientifico", "Nombre científico"),
    ("familia", "Familia"),
    ("otros_nombres", "Otros nombres"),
    ("altitud_msnm", "Altitud"),
    ("provincias_ecuador", "Provincias"),
    ("ciclo", "Ciclo"),
    ("cualidad_ancestral", "Cualidad ancestral"),
    ("parte_utilizada", "Partes utilizadas"),
    ("usos_documentados", "Usos documentados"),
    ("contraindicaciones", "Contraindicaciones"),
]


def _normalizar(texto):
    return (texto or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def _opcional(texto):
    """Texto limpio o None, que en las fichas significa «información pendiente»."""
    texto = _normalizar(texto)
    return texto or None


class TextoLargoField(forms.CharField):
    """Área de texto con el límite común de las fichas."""

    def __init__(self, **kwargs):
        kwargs.setdefault("required", False)
        kwargs.setdefault("max_length", TEXTO_MAX)
        kwargs.setdefault("widget", forms.Textarea(attrs={"rows": 4}))
        super().__init__(**kwargs)

    def to_python(self, value):
        return _normalizar(super().to_python(value))


class LineasField(forms.CharField):
    """Una entrada por línea. Quita líneas vacías y repetidas, sin cambiar el orden."""

    def __init__(self, **kwargs):
        kwargs.setdefault("required", False)
        kwargs.setdefault("widget", forms.Textarea(attrs={"rows": 3}))
        super().__init__(**kwargs)

    def prepare_value(self, value):
        return "\n".join(value) if isinstance(value, list) else value

    def to_python(self, value):
        lineas = []
        for linea in _normalizar(super().to_python(value)).split("\n"):
            linea = " ".join(linea.split())
            if linea and linea.lower() not in (x.lower() for x in lineas):
                lineas.append(linea)
        return lineas

    def validate(self, value):
        if self.required and not value:
            raise ValidationError(self.error_messages["required"], code="required")
        if len(value) > LINEAS_MAX:
            raise ValidationError(f"Escribe como máximo {LINEAS_MAX} líneas.")
        largas = [linea for linea in value if len(linea) > LINEA_MAX]
        if largas:
            raise ValidationError(f"Cada línea admite hasta {LINEA_MAX} caracteres: «{largas[0][:40]}…».")


class FuentesField(LineasField):
    """Fuentes con el formato «título | enlace», una por línea. El enlace es opcional."""

    def prepare_value(self, value):
        if isinstance(value, list):
            return "\n".join(
                f"{f['titulo']} | {f['url']}" if f.get("url") else f["titulo"]
                for f in value if isinstance(f, dict) and f.get("titulo")
            )
        return value

    def to_python(self, value):
        pares = []
        for linea in _normalizar(forms.CharField.to_python(self, value)).split("\n"):
            linea = linea.strip()
            if not linea:
                continue
            titulo, _, url = linea.rpartition("|") if "|" in linea else (linea, "", "")
            par = (" ".join(titulo.split()), url.strip())
            if par not in pares:
                pares.append(par)
        return pares

    def validate(self, value):
        if not value:
            raise ValidationError("Agrega al menos una fuente.", code="required")
        if len(value) > LINEAS_MAX:
            raise ValidationError(f"Escribe como máximo {LINEAS_MAX} fuentes.")
        validar_url = URLValidator(schemes=["http", "https"])
        for numero, (titulo, url) in enumerate(value, start=1):
            if not titulo:
                raise ValidationError(f"La fuente {numero} no tiene título. Usa el formato «título | enlace».")
            if len(titulo) > FUENTE_TITULO_MAX:
                raise ValidationError(f"El título de la fuente {numero} supera {FUENTE_TITULO_MAX} caracteres.")
            if url:
                try:
                    validar_url(url)
                except ValidationError:
                    raise ValidationError(
                        f"El enlace de la fuente {numero} no es válido. Debe empezar con https:// o http://."
                    ) from None


class PlantaForm(forms.Form):
    """Campos de la ficha de V1 que edita el MSP, sin la foto (M3b)."""

    nombre_comun = forms.CharField(
        label="Nombre común", min_length=2, max_length=Planta._meta.get_field("nombre_comun").max_length,
        help_text="Obligatorio y único. El código de la planta se genera con este nombre al crearla.",
    )
    nombre_cientifico = forms.CharField(
        label="Nombre científico", required=False,
        max_length=Planta._meta.get_field("nombre_cientifico").max_length,
    )
    familia = forms.CharField(label="Familia", required=False, max_length=Planta._meta.get_field("familia").max_length)
    altitud_msnm = forms.CharField(
        label="Altitud (msnm)", required=False, max_length=LINEA_MAX, help_text="Por ejemplo: 2000-3500 m.",
    )
    otros_nombres = LineasField(label="Otros nombres", help_text="Uno por línea.")
    provincias_ecuador = forms.MultipleChoiceField(
        label="Provincias", required=False, choices=Provincia.choices, widget=forms.CheckboxSelectMultiple,
    )
    ciclo = forms.ChoiceField(
        label="Ciclo", required=False, choices=[("", "Sin dato"), *Planta.Ciclo.choices],
    )
    cualidad_ancestral = forms.ChoiceField(
        label="Cualidad ancestral", required=False, choices=[("", "Sin dato"), *Planta.Cualidad.choices],
    )
    parte_utilizada = LineasField(label="Partes utilizadas", help_text="Una por línea.")
    usos_documentados = TextoLargoField(label="Usos documentados")
    contraindicaciones = TextoLargoField(
        label="Contraindicaciones",
        help_text="Si queda vacío, la ficha indica que no está verificado y recomienda consultar a personal de salud.",
    )
    observaciones = TextoLargoField(label="Observaciones")
    fuentes = FuentesField(
        label="Fuentes", widget=forms.Textarea(attrs={"rows": 6}),
        help_text=(
            "Una por línea con el formato «título | enlace». El enlace es opcional; "
            "si una fuente no tiene enlace, su título no puede llevar «|». "
            "Si no cambias el título ni el enlace de una fuente, se conservan su autor y su referencia."
        ),
    )
    campos_no_verificados = forms.MultipleChoiceField(
        label="Campos no verificados", required=False, choices=CAMPOS_VERIFICABLES,
        widget=forms.CheckboxSelectMultiple,
        help_text="Marca los datos que todavía no confirma una fuente. La ficha los muestra como «No verificado».",
    )

    def __init__(self, *args, planta=None, **kwargs):
        self.planta = planta
        if planta is not None and "initial" not in kwargs:
            kwargs["initial"] = {campo: getattr(planta, campo) for campo in self.base_fields}
        super().__init__(*args, **kwargs)

    def clean_nombre_comun(self):
        nombre = " ".join(self.cleaned_data["nombre_comun"].split())
        # Aviso temprano; el servicio y la base de datos vuelven a comprobarlo al guardar.
        if servicios.nombre_repetido(nombre, self.planta.pk if self.planta is not None else None):
            raise ValidationError(servicios.NOMBRE_REPETIDO)
        return nombre

    def clean_provincias_ecuador(self):
        # Las provincias que ya tenía la ficha conservan su orden (algunas fichas las
        # ordenan según su fuente); las nuevas se agregan al final en el orden oficial.
        elegidas = set(self.cleaned_data["provincias_ecuador"])
        anteriores = self.planta.provincias_ecuador if self.planta is not None else []
        conservadas = [valor for valor in anteriores if valor in elegidas]
        return conservadas + [valor for valor in Provincia.values if valor in elegidas and valor not in conservadas]

    def clean_campos_no_verificados(self):
        elegidos = set(self.cleaned_data["campos_no_verificados"])
        marcados = [campo for campo, _ in CAMPOS_VERIFICABLES if campo in elegidos]
        # Marcas que este formulario no muestra (por ejemplo, la foto) se conservan.
        visibles = {campo for campo, _ in CAMPOS_VERIFICABLES}
        anteriores = self.planta.campos_no_verificados if self.planta is not None else []
        return marcados + [campo for campo in anteriores if campo not in visibles]

    def datos_ficha(self):
        """Valores listos para servicios.crear_planta o servicios.editar_planta."""
        datos = dict(self.cleaned_data)
        for campo in ("nombre_cientifico", "familia", "altitud_msnm", "ciclo", "cualidad_ancestral",
                      "usos_documentados", "contraindicaciones"):
            datos[campo] = _opcional(datos[campo])
        return datos
