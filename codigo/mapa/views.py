from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from cuentas.permisos import es_msp

from .servicios import huertos_para_mapa


@never_cache
@require_GET
def ver_mapa(request):
    huertos = huertos_para_mapa(request.user)
    return render(
        request,
        "mapa/mapa.html",
        {
            "huertos": huertos,
            "es_msp": es_msp(request.user),
        },
    )
