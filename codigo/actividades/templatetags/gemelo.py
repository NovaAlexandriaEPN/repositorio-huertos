"""Gemelo digital del huerto (HU-023).

Prepara lo que `_gemelo.html` necesita para dibujar el huerto en SVG a partir
de su configuración: el fondo según el suelo y el borde según la cerca. No
guarda datos ni decide reglas del dominio; solo traduce cada opción a un estilo.

Uso en una plantilla:
    {% load gemelo %}
    {% gemelo huerto %}
"""
from django import template

register = template.Library()

# Tamaño del dibujo en unidades del viewBox. El SVG se escala al ancho disponible.
ANCHO = 600
ALTO = 360
# Distancia entre el borde del dibujo y la cerca, para que el trazo no se corte.
MARGEN = 16

# Fondo por tipo de suelo. «textura» elige el patrón que dibuja _gemelo.html.
SUELOS = {
    "suelo-arcilloso": {
        "color": "#b8693f", "trazo": "#8a4526", "textura": "grietas",
        "aspecto": "tierra rojiza que se agrieta al secarse",
    },
    "suelo-limoso": {
        "color": "#a88d66", "trazo": "#80683f", "textura": "lineas",
        "aspecto": "tierra fina y suave, en capas",
    },
    "suelo-arenoso": {
        "color": "#e2c88e", "trazo": "#b8975a", "textura": "granos",
        "aspecto": "tierra clara con granos sueltos",
    },
    "suelo-margoso": {
        "color": "#6e4d31", "trazo": "#4a3220", "textura": "grumos",
        "aspecto": "tierra oscura y fértil, en grumos",
    },
    "suelo-gredoso": {
        "color": "#cbc4b3", "trazo": "#9b937f", "textura": "piedras",
        "aspecto": "tierra gris clara con piedras pequeñas",
    },
    "suelo-pantanoso": {
        "color": "#5f6d46", "trazo": "#3c4a2b", "textura": "ondas",
        "aspecto": "tierra húmeda con agua en la superficie",
    },
}
SUELO_NEUTRO = {
    "color": "#cfc6b4", "trazo": "#a39a86", "textura": "",
    "aspecto": "tierra sin tipo reconocido",
}

# Borde por tipo de cerca. Cada capa es un trazo del mismo rectángulo, dibujado en
# orden: «guiones» es stroke-dasharray, «desfase» stroke-dashoffset y «extremo»
# stroke-linecap. Combinadas forman arbustos, postes, malla o bloques.
CERCAS = {
    "cerca-viva": {
        "aspecto": "arbustos y plantas que crecen alrededor",
        "capas": [
            {"color": "#3f6f2f", "ancho": 5, "guiones": "", "desfase": 0, "extremo": "butt"},
            {"color": "#5c9a42", "ancho": 14, "guiones": "0 17", "desfase": 0, "extremo": "round"},
        ],
    },
    "cerca-natural": {
        "aspecto": "postes y ramas de madera",
        "capas": [
            {"color": "#9b7448", "ancho": 4, "guiones": "", "desfase": 0, "extremo": "butt"},
            {"color": "#5e4126", "ancho": 12, "guiones": "7 33", "desfase": 0, "extremo": "butt"},
        ],
    },
    "cerca-reciclada": {
        "aspecto": "botellas y materiales reutilizados de colores",
        "capas": [
            {"color": "#2f7fa8", "ancho": 9, "guiones": "11 25", "desfase": 0, "extremo": "butt"},
            {"color": "#d0822c", "ancho": 9, "guiones": "11 25", "desfase": 12, "extremo": "butt"},
            {"color": "#4f9a55", "ancho": 9, "guiones": "11 25", "desfase": 24, "extremo": "butt"},
        ],
    },
    "cerca-metalica": {
        "aspecto": "malla de metal con postes",
        "capas": [
            {"color": "#9aa3a8", "ancho": 7, "guiones": "2 3", "desfase": 0, "extremo": "butt"},
            {"color": "#5d666b", "ancho": 2, "guiones": "", "desfase": 0, "extremo": "butt"},
            {"color": "#3f474b", "ancho": 10, "guiones": "4 46", "desfase": 0, "extremo": "butt"},
        ],
    },
    "cerca-convencional": {
        "aspecto": "muro de bloques",
        "capas": [
            {"color": "#8f8b83", "ancho": 11, "guiones": "22 2", "desfase": 0, "extremo": "butt"},
        ],
    },
}
CERCA_NEUTRA = {
    "aspecto": "cerca sin tipo reconocido",
    "capas": [
        {"color": "#6b6f6c", "ancho": 4, "guiones": "", "desfase": 0, "extremo": "butt"},
    ],
}


def estilo_suelo(opcion):
    """Fondo del dibujo para una opción de suelo; un estilo neutro si no se reconoce."""
    estilo = SUELOS.get(getattr(opcion, "codigo", ""), SUELO_NEUTRO)
    return {**estilo, "nombre": _nombre(opcion, "sin dato")}


def estilo_cerca(opcion):
    """Trazos del borde para una opción de cerca; un estilo neutro si no se reconoce."""
    estilo = CERCAS.get(getattr(opcion, "codigo", ""), CERCA_NEUTRA)
    return {**estilo, "nombre": _nombre(opcion, "sin dato")}


def _nombre(opcion, por_defecto):
    return opcion.nombre.lower() if opcion is not None else por_defecto


@register.inclusion_tag("actividades/_gemelo.html")
def gemelo(huerto):
    """Dibuja el gemelo digital del huerto con su suelo y su cerca."""
    suelo = estilo_suelo(huerto.suelo)
    cerca = estilo_cerca(huerto.cerca)
    nombre_huerto = huerto.comunidad.nombre
    return {
        "prefijo": f"gemelo-{huerto.pk or 'nuevo'}",
        "ancho": ANCHO,
        "alto": ALTO,
        "margen": MARGEN,
        "interior_ancho": ANCHO - 2 * MARGEN,
        "interior_alto": ALTO - 2 * MARGEN,
        "suelo": suelo,
        "cerca": cerca,
        "titulo": f"Gemelo digital del huerto de {nombre_huerto}",
        "descripcion": (
            f"Suelo {suelo['nombre']}: {suelo['aspecto']}. "
            f"Cerca {cerca['nombre']}: {cerca['aspecto']}."
        ),
    }
