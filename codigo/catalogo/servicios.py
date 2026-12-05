"""Consultas del catálogo local. No cambian datos del huerto ni del historial."""
from calendar import monthrange
from datetime import date, datetime, time

from django.utils import timezone

from .datos.actividades import FASES_RECOMENDADAS
from .datos.luna import NOMBRES_ANCESTRALES
from .models import EventoLunar, Planta, TipoActividad


def listar_plantas():
    """Todas las fichas del catálogo en su orden por defecto."""
    return Planta.objects.all()


def listar_guias():
    """Todas las guías de actividades en su orden por defecto."""
    return TipoActividad.objects.all()


def recomendaciones_por_fase():
    """{tipo de evento lunar: [guías que recomiendan esa fase]}. Solo informativo."""
    por_fase = {}
    for guia in TipoActividad.objects.filter(codigo__in=FASES_RECOMENDADAS).order_by("pk"):
        for fase in FASES_RECOMENDADAS[guia.codigo]:
            por_fase.setdefault(fase, []).append(guia)
    return por_fase


def filas_calendario(eventos):
    """Cada evento con su nombre ancestral y las actividades recomendadas."""
    por_fase = recomendaciones_por_fase()
    return [{"evento": evento, "nombre_ancestral": NOMBRES_ANCESTRALES.get(evento.tipo, ""),
             "recomendaciones": por_fase.get(evento.tipo, [])} for evento in eventos]


def periodo_calendario():
    """Período cargado en meses completos de hora local, o None si no hay eventos.

    Va del primer día del mes del primer evento al último día del mes del último
    evento. Se deduce de los datos: añadir eventos amplía el período sin cambiar
    el código.
    """
    primero = EventoLunar.objects.order_by("instante").first()
    ultimo = EventoLunar.objects.order_by("-instante").first()
    if primero is None:
        return None
    desde = timezone.localtime(primero.instante)
    hasta = timezone.localtime(ultimo.instante)
    return {
        "inicio": date(desde.year, desde.month, 1),
        "fin": date(hasta.year, hasta.month, monthrange(hasta.year, hasta.month)[1]),
    }


def anio_de_mes(mes, periodo, hoy):
    """Año que corresponde a un mes pedido sin año: el del período si cae dentro, si no el actual."""
    if periodo is not None:
        anio = periodo["inicio"].year
        while date(anio, mes, 1) <= periodo["fin"]:
            if date(anio, mes, 1) >= periodo["inicio"]:
                return anio
            anio += 1
    return hoy.year


def _mes_desplazado(anio, mes, meses):
    """(año, mes) desplazado un número de meses hacia adelante o hacia atrás."""
    indice = anio * 12 + (mes - 1) + meses
    return indice // 12, indice % 12 + 1


def navegacion_meses(anio, mes, periodo):
    """Enlaces al mes anterior y siguiente, limitados al período cargado.

    Fuera del período solo se ofrece ir al mes más cercano que tiene datos
    («ir_a» verdadero). Sin datos no hay navegación.
    """
    if periodo is None:
        return {"anterior": None, "siguiente": None}
    primero = (periodo["inicio"].year, periodo["inicio"].month)
    ultimo = (periodo["fin"].year, periodo["fin"].month)
    actual = (anio, mes)
    if actual < primero:
        return {"anterior": None, "siguiente": {"anio": primero[0], "mes": primero[1], "ir_a": True}}
    if actual > ultimo:
        return {"anterior": {"anio": ultimo[0], "mes": ultimo[1], "ir_a": True}, "siguiente": None}
    previo = _mes_desplazado(anio, mes, -1)
    proximo = _mes_desplazado(anio, mes, 1)
    return {
        "anterior": {"anio": previo[0], "mes": previo[1], "ir_a": False} if previo >= primero else None,
        "siguiente": {"anio": proximo[0], "mes": proximo[1], "ir_a": False} if proximo <= ultimo else None,
    }


def calendario_local(anio, mes, fecha):
    """Eventos de un mes en hora local y las fases cercanas a una fecha de referencia.

    Solo muestra eventos cargados: no deduce la fase de ningún día. Las fases
    cercanas se calculan únicamente si la fecha está dentro del período cargado.
    """
    primer_dia = date(anio, mes, 1)
    siguiente_anio, siguiente_mes = _mes_desplazado(anio, mes, 1)
    inicio = timezone.make_aware(datetime.combine(primer_dia, time.min))
    siguiente = timezone.make_aware(datetime(siguiente_anio, siguiente_mes, 1))
    periodo = periodo_calendario()
    dentro = periodo is not None and periodo["inicio"] <= fecha <= periodo["fin"]
    mes_dentro = periodo is not None and periodo["inicio"] <= primer_dia <= periodo["fin"]
    instante = timezone.make_aware(datetime.combine(fecha, time.min))
    eventos = EventoLunar.objects.filter(instante__gte=inicio, instante__lt=siguiente)
    return {
        "eventos": eventos,
        "filas": filas_calendario(eventos),
        "anterior": EventoLunar.objects.filter(instante__lt=instante).last() if dentro else None,
        "siguiente": EventoLunar.objects.filter(instante__gte=instante).first() if dentro else None,
        "dentro_periodo": dentro,
        "mes_dentro": mes_dentro,
        "periodo": periodo,
        "navegacion": navegacion_meses(anio, mes, periodo),
        "clave_mes": f"{anio}-{mes:02d}",
    }
