"""Aceptación obligatoria de las versiones vigentes de los textos legales (J4-03)."""
from urllib.parse import urlencode

from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse

from .servicios import aceptaciones_pendientes

# Rutas que una cuenta con textos pendientes puede usar: aceptar o cerrar sesión.
RUTAS_PERMITIDAS = {"cuentas:aceptar_condiciones", "cuentas:logout"}


def _prefijo(url: str) -> str:
    """Prefijo de ruta con barras inicial y final, como en request.path."""
    return "/" + url.strip("/") + "/"


class AceptacionesPendientesMiddleware:
    """Envía a la pantalla de aceptación a una cuenta que no aceptó las versiones vigentes.

    Afecta a toda cuenta con sesión iniciada, incluidas las de V1 y las cuentas MSP
    recién creadas. Deja pasar la pantalla de aceptación, el cierre de sesión y los
    archivos estáticos y subidos. Las vistas sin sesión no se tocan.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.prefijos_libres = (_prefijo(settings.STATIC_URL), _prefijo(settings.MEDIA_URL))

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        usuario = getattr(request, "user", None)
        if usuario is None or not usuario.is_authenticated:
            return None
        if request.path.startswith(self.prefijos_libres):
            return None
        coincidencia = request.resolver_match
        if coincidencia is not None and coincidencia.view_name in RUTAS_PERMITIDAS:
            return None
        if not aceptaciones_pendientes(usuario):
            return None
        destino = reverse("cuentas:aceptar_condiciones")
        if request.method == "GET":
            destino += "?" + urlencode({"next": request.get_full_path()})
        return redirect(destino)
