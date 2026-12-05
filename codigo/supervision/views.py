"""Vistas de solo lectura del módulo de supervisión MSP."""

from django.shortcuts import render

from comunidades.models import Huerto
from comunidades.provincias import Provincia
from cuentas.permisos import msp_requerido

from . import servicios


@msp_requerido
def panel(request):
    """Muestra el panel paginado de huertos con filtros por provincia y estado."""
    provincia = request.GET.get("provincia", "").strip()
    estado = request.GET.get("estado", "").strip()
    pagina = request.GET.get("page", 1)

    if provincia not in Provincia.values:
        provincia = ""
    if estado not in Huerto.EstadoValidacion.values:
        estado = ""

    page_obj = servicios.listar_huertos(
        request.user,
        provincia=provincia,
        estado=estado,
        pagina=pagina,
    )
    contexto = {
        "page_obj": page_obj,
        "provincias": Provincia.choices,
        "estados": Huerto.EstadoValidacion.choices,
        "provincia_actual": provincia,
        "estado_actual": estado,
    }
    return render(request, "supervision/panel.html", contexto)


@msp_requerido
def ficha_huerto(request, huerto_id: int):
    """Muestra la ficha de solo lectura de un huerto para el supervisor MSP."""
    contexto = servicios.ficha_huerto(request.user, huerto_id)
    return render(request, "supervision/ficha_huerto.html", contexto)
