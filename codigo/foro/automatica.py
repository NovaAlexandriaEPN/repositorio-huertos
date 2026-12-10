"""Respuesta automática con la ficha del catálogo (J5, HU-018, alcance §4).

Cuando un tema se publica con una planta del catálogo, el sistema añade una
primera respuesta marcada como automática. No usa inteligencia artificial ni
servicios externos y no adivina la planta a partir del texto: solo se crea si
quien publica eligió la planta.

La respuesta no guarda texto ni copia la ficha. La plantilla
foro/_respuesta_automatica.html lee los datos vigentes de la planta cada vez
que se muestra, de modo que una corrección del MSP en la ficha también corrige
las respuestas ya publicadas. Se reporta y se oculta como cualquier respuesta.
"""

from .models import Respuesta


def crear_respuesta_automatica(tema):
    """Crea la respuesta automática de un tema con planta y la devuelve.

    Devuelve None si el tema no tiene planta. Se llama dentro de la transacción de
    crear_tema. Si el tema ya tiene su respuesta automática, devuelve la existente:
    la base admite solo una por tema.
    """
    if tema.planta_id is None:
        return None
    respuesta, _ = Respuesta.objects.get_or_create(tema=tema, automatica=True)
    return respuesta
