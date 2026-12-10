"""Catálogo fijo de las 24 provincias del Ecuador para formularios y modelos.

Vive en huertos/ porque es un dato compartido: lo usan catalogo (provincias de cada
planta) y comunidades (provincia del huerto). No importa ningún módulo del dominio,
así que cualquier aplicación puede usarlo sin romper la regla de dependencias (RC-11).
"""

from django.db import models


class Provincia(models.TextChoices):
    """Las 24 provincias oficiales del Ecuador."""

    AZUAY = "Azuay", "Azuay"
    BOLIVAR = "Bolívar", "Bolívar"
    CANAR = "Cañar", "Cañar"
    CARCHI = "Carchi", "Carchi"
    CHIMBORAZO = "Chimborazo", "Chimborazo"
    COTOPAXI = "Cotopaxi", "Cotopaxi"
    EL_ORO = "El Oro", "El Oro"
    ESMERALDAS = "Esmeraldas", "Esmeraldas"
    GALAPAGOS = "Galápagos", "Galápagos"
    GUAYAS = "Guayas", "Guayas"
    IMBABURA = "Imbabura", "Imbabura"
    LOJA = "Loja", "Loja"
    LOS_RIOS = "Los Ríos", "Los Ríos"
    MANABI = "Manabí", "Manabí"
    MORONA_SANTIAGO = "Morona Santiago", "Morona Santiago"
    NAPO = "Napo", "Napo"
    ORELLANA = "Orellana", "Orellana"
    PASTAZA = "Pastaza", "Pastaza"
    PICHINCHA = "Pichincha", "Pichincha"
    SANTA_ELENA = "Santa Elena", "Santa Elena"
    SANTO_DOMINGO = (
        "Santo Domingo de los Tsáchilas",
        "Santo Domingo de los Tsáchilas",
    )
    SUCUMBIOS = "Sucumbíos", "Sucumbíos"
    TUNGURAHUA = "Tungurahua", "Tungurahua"
    ZAMORA_CHINCHIPE = "Zamora Chinchipe", "Zamora Chinchipe"


PROVINCIAS = Provincia.choices
