"""Procesamiento compartido de imágenes subidas (foro, evidencias y catálogo).

Este módulo no importa aplicaciones del dominio para que cualquier módulo
pueda reutilizarlo sin generar dependencias circulares.
"""

import re
import uuid
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils import timezone
from PIL import Image, ImageOps, UnidentifiedImageError

TAMANO_MAXIMO_BYTES = 2 * 1024 * 1024  # 2 MB
DIMENSION_MAXIMA_ENTRADA = 4000
LADO_MAYOR_SALIDA = 1600
CALIDAD_JPEG = 85

FORMATOS_PERMITIDOS = {
    'JPEG': 'jpg',
    'PNG': 'png',
}

_CARPETA_VALIDA_RE = re.compile(r'^[a-zA-Z0-9_-]+$')


def _normalizar_carpeta(carpeta):
    """Valida y limpia el nombre de la subcarpeta destino bajo media/."""
    limpia = (carpeta or '').strip().strip('/')
    if not limpia or not _CARPETA_VALIDA_RE.match(limpia):
        raise ValueError(
            'La carpeta de destino debe ser un nombre simple (por ejemplo "foro", '
            '"actividades" o "catalogo").'
        )
    return limpia


def _leer_bytes_con_limite(archivo):
    """Lee el archivo rechazando más de 2 MB antes de abrirlo con Pillow."""
    tamano = getattr(archivo, 'size', None)
    if tamano is not None and tamano > TAMANO_MAXIMO_BYTES:
        raise ValidationError('La imagen supera el tamaño máximo permitido de 2 MB.')

    if hasattr(archivo, 'seek'):
        archivo.seek(0)

    datos = archivo.read(TAMANO_MAXIMO_BYTES + 1)
    if not datos:
        raise ValidationError('El archivo de imagen está vacío.')
    if len(datos) > TAMANO_MAXIMO_BYTES:
        raise ValidationError('La imagen supera el tamaño máximo permitido de 2 MB.')
    return datos


def _limpiar_para_guardar(imagen, formato):
    """Ajusta el modo de color y elimina cualquier metadato asociado."""
    if formato == 'JPEG':
        if imagen.mode != 'RGB':
            imagen = imagen.convert('RGB')
    elif formato == 'PNG':
        if imagen.mode == 'P':
            imagen = imagen.convert('RGBA' if 'transparency' in imagen.info else 'RGB')
        elif imagen.mode not in ('RGB', 'RGBA', 'L', 'LA'):
            imagen = imagen.convert('RGBA')

    imagen.info.clear()
    return imagen


def procesar_imagen(archivo, carpeta):
    """Valida, normaliza y limpia una imagen subida para guardarla en media/.

    Reglas aplicadas:
    - Rechaza archivos mayores a 2 MB antes de abrirlos.
    - Verifica el contenido real con Pillow (solo JPEG o PNG).
    - Exige dimensiones de entrada <= 4000 x 4000 píxeles.
    - Corrige la orientación EXIF y reduce el lado mayor a 1600 píxeles.
    - Elimina metadatos (EXIF, GPS, comentarios) y asigna un nombre uuid4
      bajo ``<carpeta>/AAAA/MM/<uuid>.<ext>``.
    """
    carpeta_limpia = _normalizar_carpeta(carpeta)
    if archivo is None:
        raise ValidationError('No se proporcionó ningún archivo de imagen.')

    datos = _leer_bytes_con_limite(archivo)

    # 1. Verificación estructural, formato real y dimensiones máximas.
    try:
        with Image.open(BytesIO(datos)) as img_verificacion:
            formato = img_verificacion.format
            ancho, alto = img_verificacion.size
            img_verificacion.verify()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exc:
        raise ValidationError(
            'El archivo no es una imagen válida en formato JPG o PNG.'
        ) from exc

    if formato not in FORMATOS_PERMITIDOS:
        raise ValidationError('Solo se permiten imágenes en formato JPG o PNG.')

    if ancho > DIMENSION_MAXIMA_ENTRADA or alto > DIMENSION_MAXIMA_ENTRADA:
        raise ValidationError(
            'La imagen supera las dimensiones máximas permitidas de 4000 × 4000 píxeles.'
        )

    # 2. Reapertura para transformar píxeles, corregir orientación y quitar metadatos.
    try:
        with Image.open(BytesIO(datos)) as img_original:
            img_original.load()
            imagen = ImageOps.exif_transpose(img_original)
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exc:
        raise ValidationError(
            'No se pudo procesar el contenido de la imagen.'
        ) from exc

    if max(imagen.size) > LADO_MAYOR_SALIDA:
        imagen.thumbnail((LADO_MAYOR_SALIDA, LADO_MAYOR_SALIDA), Image.Resampling.LANCZOS)

    imagen = _limpiar_para_guardar(imagen, formato)

    salida = BytesIO()
    if formato == 'JPEG':
        imagen.save(salida, format='JPEG', quality=CALIDAD_JPEG, optimize=True)
    else:
        imagen.save(salida, format='PNG', optimize=True)

    extension = FORMATOS_PERMITIDOS[formato]
    ahora = timezone.now()
    nombre = f'{carpeta_limpia}/{ahora:%Y/%m}/{uuid.uuid4().hex}.{extension}'
    return ContentFile(salida.getvalue(), name=nombre)
