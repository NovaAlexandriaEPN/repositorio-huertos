"""Insignias personales: se calculan desde las actividades activas, nunca se guardan.

Como no hay ninguna tabla de insignias, una anulación las actualiza sola: al anular una
actividad deja de contar y la insignia que dependía de ella se retira. Las insignias no
dan puntos y no tocan niveles ni el nombramiento de Maestro: este módulo solo lee.

Cada insignia es una función pura que recibe los conteos de actividades activas de una
persona (código del tipo → cantidad) y devuelve un diccionario con su estado. Las
funciones que consultan la base (`conteos_por_persona`, `insignias_de` e
`insignias_de_miembros`) hacen una sola consulta, sin importar cuántas personas se pidan.

Aquí no se decide quién puede ver las insignias de quién: eso lo resuelve quien llama
(el ranking de la comunidad muestra las de sus miembros; «Mi huerto», las propias).
"""
from django.db.models import Count

from catalogo.models import TipoActividad

from .models import Actividad

Tipo = TipoActividad.Codigo

UMBRAL_CUIDADOR = 5
UMBRAL_VERSATIL = 5


def _insignia(codigo, nombre, requisito, actual, meta, unidad):
    """Estado de una insignia: si se obtuvo, cuánto lleva y qué le falta."""
    falta = max(meta - actual, 0)
    if falta == 0:
        pendiente = ""
    else:
        verbo = "Falta" if falta == 1 else "Faltan"
        palabra = unidad[0] if falta == 1 else unidad[1]
        pendiente = f"{verbo} {falta} {palabra} más."
    return {
        "codigo": codigo,
        "nombre": nombre,
        "requisito": requisito,
        "obtenida": falta == 0,
        "actual": actual,
        "meta": meta,
        "falta": falta,
        "pendiente": pendiente,
    }


def _suma(conteos, *tipos):
    """Cantidad de actividades activas de los tipos indicados."""
    return sum(conteos.get(tipo, 0) for tipo in tipos)


def primera_siembra(conteos):
    """Primera siembra: al menos una siembra activa."""
    return _insignia(
        "primera_siembra", "Primera siembra", "Al menos una siembra.",
        _suma(conteos, Tipo.SIEMBRA), 1, ("siembra", "siembras"),
    )


def cuidador_constante(conteos):
    """Cuidador constante: al menos cinco cuidados de crecimiento o riegos."""
    return _insignia(
        "cuidador_constante", "Cuidador constante", "Al menos cinco cuidados de crecimiento o riegos.",
        _suma(conteos, Tipo.CUIDADOS, Tipo.RIEGO), UMBRAL_CUIDADOR, ("cuidado o riego", "cuidados o riegos"),
    )


def guardian_del_saber(conteos):
    """Guardián del saber: al menos un ritual de siembra o un ritual de gratitud."""
    return _insignia(
        "guardian_del_saber", "Guardián del saber", "Al menos un ritual de siembra o ritual de gratitud.",
        _suma(conteos, Tipo.RITUAL, Tipo.GRATITUD), 1, ("ritual", "rituales"),
    )


def primera_cosecha(conteos):
    """Primera cosecha: al menos una cosecha activa."""
    return _insignia(
        "primera_cosecha", "Primera cosecha", "Al menos una cosecha.",
        _suma(conteos, Tipo.COSECHA), 1, ("cosecha", "cosechas"),
    )


def empaque_listo(conteos):
    """Empaque listo: al menos un empaquetado y etiquetado."""
    return _insignia(
        "empaque_listo", "Empaque listo", "Al menos un empaquetado y etiquetado.",
        _suma(conteos, Tipo.EMPAQUETADO), 1, ("empaquetado", "empaquetados"),
    )


def manos_versatiles(conteos):
    """Manos versátiles: al menos cinco tipos distintos de actividad."""
    distintos = sum(1 for cantidad in conteos.values() if cantidad > 0)
    return _insignia(
        "manos_versatiles", "Manos versátiles", "Al menos cinco tipos distintos de actividad.",
        distintos, UMBRAL_VERSATIL, ("tipo de actividad", "tipos de actividad"),
    )


INSIGNIAS = (
    primera_siembra,
    cuidador_constante,
    guardian_del_saber,
    primera_cosecha,
    empaque_listo,
    manos_versatiles,
)


def calcular_insignias(conteos):
    """Las seis insignias, en orden fijo, a partir de los conteos de una persona."""
    return [insignia(conteos) for insignia in INSIGNIAS]


def conteos_por_persona(usuario_ids):
    """Actividades activas de cada persona por tipo: {id de la persona: {código del tipo: cantidad}}.

    Una sola consulta para todas las personas pedidas. Una actividad anulada no cuenta.
    Quien no registró nada aparece con un diccionario vacío.
    """
    conteos = {usuario_id: {} for usuario_id in usuario_ids}
    filas = (
        Actividad.objects.filter(estado=Actividad.Estado.ACTIVA, actor_original_id__in=list(conteos))
        .order_by()
        .values("actor_original_id", "tipo_id")
        .annotate(cantidad=Count("id"))
    )
    for fila in filas:
        conteos[fila["actor_original_id"]][fila["tipo_id"]] = fila["cantidad"]
    return conteos


def insignias_de_miembros(usuario_ids):
    """Las seis insignias de cada persona pedida: {id de la persona: lista de insignias}."""
    return {
        usuario_id: calcular_insignias(conteos)
        for usuario_id, conteos in conteos_por_persona(usuario_ids).items()
    }


def insignias_de(usuario):
    """Las seis insignias de una persona, obtenidas y pendientes."""
    return insignias_de_miembros([usuario.pk])[usuario.pk]
