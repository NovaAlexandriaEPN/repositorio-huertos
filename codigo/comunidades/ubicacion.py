"""Validación pura de coordenadas geográficas del Ecuador (continental y Galápagos).

No accede a la base de datos para poder usarse desde formularios, servicios
y pruebas unitarias rápidas.
"""

from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError

LATITUD_MINIMA = Decimal('-5.1')
LATITUD_MAXIMA = Decimal('1.7')
LONGITUD_MINIMA = Decimal('-92.1')
LONGITUD_MAXIMA = Decimal('-75.1')
MAXIMO_DECIMALES = 6


def _esta_vacio(valor):
    return valor is None or (isinstance(valor, str) and not valor.strip())


def _convertir_a_decimal(valor, etiqueta):
    if isinstance(valor, bool):
        raise ValidationError(f'La {etiqueta} debe ser un número válido.')
    try:
        texto = valor.strip() if isinstance(valor, str) else str(valor)
        numero = Decimal(texto)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError(f'La {etiqueta} debe ser un número válido.') from exc

    if not numero.is_finite():
        raise ValidationError(f'La {etiqueta} debe ser un número finito.')

    normalizado = numero.normalize()
    exponente = normalizado.as_tuple().exponent
    if isinstance(exponente, int) and exponente < -MAXIMO_DECIMALES:
        raise ValidationError(
            f'La {etiqueta} puede tener como máximo {MAXIMO_DECIMALES} decimales.'
        )

    return numero


def validar_coordenadas(latitud, longitud):
    """Valida un par (latitud, longitud) opcional dentro del rango del Ecuador.

    Reglas:
    - Si ambas están vacías, devuelve ``(None, None)``.
    - Si solo una está informada, lanza ``ValidationError``.
    - Ambas deben ser números finitos con hasta 6 decimales.
    - Latitud entre -5.1 y 1.7; longitud entre -92.1 y -75.1.
    """
    lat_vacia = _esta_vacio(latitud)
    lon_vacia = _esta_vacio(longitud)

    if lat_vacia and lon_vacia:
        return None, None

    if lat_vacia or lon_vacia:
        raise ValidationError(
            'Debes ingresar tanto la latitud como la longitud, o dejar ambas vacías.'
        )

    lat = _convertir_a_decimal(latitud, 'latitud')
    lon = _convertir_a_decimal(longitud, 'longitud')

    errores = []
    if not (LATITUD_MINIMA <= lat <= LATITUD_MAXIMA):
        errores.append(
            f'La latitud debe estar entre {LATITUD_MINIMA} y {LATITUD_MAXIMA} '
            '(rango del Ecuador).'
        )
    if not (LONGITUD_MINIMA <= lon <= LONGITUD_MAXIMA):
        errores.append(
            f'La longitud debe estar entre {LONGITUD_MINIMA} y {LONGITUD_MAXIMA} '
            '(rango del Ecuador).'
        )

    if errores:
        raise ValidationError(errores)

    return lat, lon
