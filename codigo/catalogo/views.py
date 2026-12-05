from datetime import date

from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET

from . import servicios
from .models import Planta


@require_GET
def lista_plantas(request):
    plantas = servicios.listar_plantas()
    return render(request, "catalogo/lista_plantas.html", {"plantas": plantas, "total": plantas.count()})


@require_GET
def detalle_planta(request, codigo):
    planta = get_object_or_404(Planta, codigo=codigo)
    omitidos = {"id", "codigo", "nombre_comun", "imagen_ruta", "fuentes", "campos_no_verificados"}
    campos = []
    for campo in Planta._meta.fields:
        if campo.name in omitidos:
            continue
        valor = getattr(planta, campo.name)
        texto = ", ".join(valor) if isinstance(valor, list) else valor
        campos.append((campo.verbose_name, texto, campo.name in planta.campos_no_verificados))
    return render(request, "catalogo/detalle_planta.html", {"planta": planta, "campos": campos})


@require_GET
def guia(request):
    return render(request, "catalogo/guia.html", {"guias": servicios.listar_guias()})


@require_GET
def calendario(request):
    """Mes del calendario lunar: ?anio=AAAA&mes=M&fecha=AAAA-MM-DD, todos opcionales.

    Sin parámetros muestra el mes actual. Si llega un mes sin año, se usa el año en
    que ese mes cae dentro del período cargado, para que los enlaces antiguos sigan
    funcionando.
    """
    hoy = timezone.localdate()
    periodo = servicios.periodo_calendario()
    try:
        mes = int(request.GET.get("mes", hoy.month))
        if not 1 <= mes <= 12:
            raise ValueError
        if "anio" in request.GET:
            anio = int(request.GET["anio"])
        elif "mes" in request.GET:
            anio = servicios.anio_de_mes(mes, periodo, hoy)
        else:
            anio = hoy.year
        if not 1900 <= anio <= 2100:
            raise ValueError
        fecha = date.fromisoformat(request.GET.get("fecha", hoy.isoformat()))
    except ValueError:
        return render(request, "catalogo/calendario.html", {
            "error": "Indica un año entre 1900 y 2100, un mes del 1 al 12 y una fecha válida.",
            "periodo": periodo,
        }, status=400)
    return render(request, "catalogo/calendario.html", {
        "anio": anio, "mes": mes, "fecha": fecha, **servicios.calendario_local(anio, mes, fecha),
    })
