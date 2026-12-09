"""Formulario del MSP para crear y editar fichas del catálogo (M3a) con su foto (M3b).

Convierte lo que escribe el MSP en los valores de la ficha: listas de textos
para los campos de una entrada por línea, None para los datos pendientes y pares
(título, enlace) para las fuentes. Las reglas de guardado están en servicios.py.
"""
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator

from huertos.imagenes import procesar_imagen
from huertos.provincias import Provincia

from . import servicios
from .models import Planta

LINEAS_MAX = 30
LINEA_MAX = 120
TEXTO_MAX = 3000
FUENTE_TITULO_MAX = 300
CREDITO_MAX = 255
DESCRIPCION_FOTO_MIN = 5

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
    ("imagen_ruta", "Foto"),
]
VALIDAR_URL = URLValidator(schemes=["http", "https"])


def _es_url(texto):
    try:
        VALIDAR_URL(texto)
    except ValidationError:
        return False
    return True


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
        for numero, (titulo, url) in enumerate(value, start=1):
            if not titulo:
                raise ValidationError(f"La fuente {numero} no tiene título. Usa el formato «título | enlace».")
            if len(titulo) > FUENTE_TITULO_MAX:
                raise ValidationError(f"El título de la fuente {numero} supera {FUENTE_TITULO_MAX} caracteres.")
            if url and not _es_url(url):
                raise ValidationError(
                    f"El enlace de la fuente {numero} no es válido. Debe empezar con https:// o http://."
                )


class PlantaForm(forms.Form):
    """Campos de la ficha de V1 que edita el MSP, con la foto y sus créditos (M3b)."""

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
    foto = forms.FileField(
        label="Foto nueva", required=False,
        widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png"}),
        help_text=(
            "Opcional. JPG o PNG de hasta 2 MB y 4000 × 4000 píxeles; se guarda reducida y sin metadatos. "
            "Reemplaza la foto que tenga la ficha."
        ),
    )
    quitar_foto = forms.BooleanField(
        label="Quitar la foto", required=False,
        help_text="La ficha queda sin foto y se borran sus créditos.",
    )
    imagen_descripcion = forms.CharField(
        label="Descripción de la foto", required=False, min_length=DESCRIPCION_FOTO_MIN,
        max_length=Planta._meta.get_field("imagen_descripcion").max_length,
        help_text="Obligatoria si subes una foto, de 5 a 150 caracteres. La leen quienes usan lector de pantalla.",
    )
    imagen_autor = forms.CharField(
        label="Autor de la foto", required=False, max_length=CREDITO_MAX,
        help_text="Obligatorio si la ficha tiene foto.",
    )
    imagen_fuente = forms.CharField(
        label="Fuente de la foto", required=False, max_length=500,
        help_text="Enlace de donde se obtuvo la foto (https://…). Obligatoria si la ficha tiene foto.",
    )
    imagen_licencia = forms.CharField(
        label="Licencia de la foto", required=False, max_length=CREDITO_MAX,
        help_text="Por ejemplo: «CC BY-SA 4.0 - https://creativecommons.org/licenses/by-sa/4.0/». "
                  "Obligatoria si la ficha tiene foto.",
    )
    campos_no_verificados = forms.MultipleChoiceField(
        label="Campos no verificados", required=False, choices=CAMPOS_VERIFICABLES,
        widget=forms.CheckboxSelectMultiple,
        help_text="Marca los datos que todavía no confirma una fuente. La ficha los muestra como «No verificado».",
    )

    def __init__(self, *args, planta=None, version=None, **kwargs):
        self.planta = planta
        # Versión con la que se abrió el formulario (ver servicios.version_ficha).
        self.version = version
        if planta is not None and "initial" not in kwargs:
            kwargs["initial"] = {
                campo: getattr(planta, campo) for campo in self.base_fields if campo not in ("foto", "quitar_foto")
            }
        super().__init__(*args, **kwargs)
        if planta is None or not (planta.imagen_archivo or planta.imagen_ruta):
            del self.fields["quitar_foto"]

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
        # Igual que las provincias: las marcas que ya tenía la ficha conservan su orden.
        # Una marca que el formulario no muestra (de datos antiguos) también se conserva.
        elegidos = set(self.cleaned_data["campos_no_verificados"])
        visibles = {campo for campo, _ in CAMPOS_VERIFICABLES}
        anteriores = self.planta.campos_no_verificados if self.planta is not None else []
        conservados = [campo for campo in anteriores if campo in elegidos or campo not in visibles]
        return conservados + [campo for campo, _ in CAMPOS_VERIFICABLES
                              if campo in elegidos and campo not in conservados]

    def clean_foto(self):
        archivo = self.cleaned_data.get("foto")
        return procesar_imagen(archivo, "catalogo") if archivo else None

    def clean_imagen_fuente(self):
        fuente = self.cleaned_data["imagen_fuente"].strip()
        if fuente and not _es_url(fuente):
            raise ValidationError("Escribe el enlace completo de la fuente, que empiece con https:// o http://.")
        return fuente

    def clean_imagen_licencia(self):
        licencia = " ".join(self.cleaned_data["imagen_licencia"].split())
        # Igual que el filtro «licencia»: la raya (—) de fichas antiguas también separa el enlace.
        nombre, separador, enlace = licencia.replace(" \u2014 ", " - ").partition(" - ")
        if separador and enlace and not _es_url(enlace.split()[0]):
            raise ValidationError("El enlace de la licencia debe empezar con https:// o http://.")
        if separador and not nombre:
            raise ValidationError("Escribe el nombre de la licencia antes del enlace.")
        return licencia

    def _foto_final(self):
        """(tendrá foto subida, tendrá alguna foto) después de guardar.

        Una foto nueva reemplaza a la anterior, sea subida o una de las 18 iniciales,
        porque los créditos son de una sola foto. Quitar la foto deja la ficha sin foto.
        """
        nueva = bool(self.cleaned_data.get("foto"))
        quitar = self.cleaned_data.get("quitar_foto", False) and not nueva
        anterior_subida = self.planta is not None and bool(self.planta.imagen_archivo)
        anterior_inicial = self.planta is not None and bool(self.planta.imagen_ruta)
        subida = nueva or (anterior_subida and not quitar)
        return subida, subida or (anterior_inicial and not quitar and not nueva)

    def _ficha_sin_cambios(self):
        """Si la ficha cambió desde que se abrió el formulario, lo resuelve el servicio (doble clic o conflicto)."""
        return self.version is None or self.version == servicios.version_ficha(self.planta)

    def _tenia_foto(self):
        return self.planta is not None and bool(self.planta.imagen_archivo or self.planta.imagen_ruta)

    def clean(self):
        datos = super().clean()
        if "foto" in self.errors:
            return datos
        subida, con_foto = self._foto_final()
        creditos = ("imagen_autor", "imagen_fuente", "imagen_licencia")
        quita = datos.get("quitar_foto") and not datos.get("foto")
        if quita:
            # Los créditos y la descripción se borran con la foto: no se validan.
            for campo in (*creditos, "imagen_descripcion"):
                self.errors.pop(campo, None)
            return datos
        if (datos.get("foto") and self._tenia_foto() and datos.get("imagen_fuente") and self._ficha_sin_cambios()
                and datos["imagen_fuente"] == (self.planta.imagen_fuente or "")):
            self.add_error("imagen_fuente", (
                "Es la fuente de la foto anterior. Escribe la fuente, el autor y la licencia de la foto nueva."
            ))
        if con_foto:
            for campo in creditos:
                if not datos.get(campo) and campo not in self.errors:
                    self.add_error(campo, "Obligatorio si la ficha tiene foto.")
        elif any(datos.get(campo) for campo in (*creditos, "imagen_descripcion")):
            self.add_error("foto", "Sube la foto a la que corresponden estos datos o deja vacíos los datos de la foto.")
        if subida and not datos.get("imagen_descripcion") and "imagen_descripcion" not in self.errors:
            self.add_error("imagen_descripcion", "Describe la foto en 5 a 150 caracteres.")
        return datos

    def datos_ficha(self):
        """Valores listos para servicios.crear_planta o servicios.editar_planta."""
        datos = dict(self.cleaned_data)
        foto = datos.pop("foto", None)
        quitar = datos.pop("quitar_foto", False)
        subida, con_foto = self._foto_final()
        if foto:
            datos["imagen_archivo"] = foto
        elif quitar and self._tenia_foto():
            datos["imagen_archivo"] = ""
        if (foto or quitar) and self.planta is not None and self.planta.imagen_ruta:
            # La foto inicial de static/ deja de usarse: la reemplaza la nueva o se quita.
            datos["imagen_ruta"] = None
        if not con_foto:
            for campo in ("imagen_autor", "imagen_fuente", "imagen_licencia"):
                datos[campo] = ""
        if not subida:
            datos["imagen_descripcion"] = ""
        for campo in ("nombre_cientifico", "familia", "altitud_msnm", "ciclo", "cualidad_ancestral",
                      "usos_documentados", "contraindicaciones", "imagen_autor", "imagen_fuente", "imagen_licencia"):
            datos[campo] = _opcional(datos[campo])
        return datos
