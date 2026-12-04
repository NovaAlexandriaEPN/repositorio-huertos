"""Permisos por perfil de cuenta (B1-03)."""
from functools import wraps

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.urls import NoReverseMatch, reverse


def es_msp(usuario) -> bool:
    """Indica si el usuario autenticado es una cuenta activa de supervisión MSP."""
    return bool(
        usuario
        and getattr(usuario, "is_authenticated", False)
        and getattr(usuario, "is_active", False)
        and getattr(usuario, "es_msp", False)
    )


def msp_requerido(vista):
    """Restringe una vista exclusivamente a cuentas activas del MSP (403 a otros perfiles)."""

    @wraps(vista)
    def _envuelta(request, *args, **kwargs):
        if not es_msp(request.user):
            raise PermissionDenied(
                "Esta sección es exclusiva para el personal del Ministerio de Salud Pública."
            )
        return vista(request, *args, **kwargs)

    return _envuelta


def url_inicio_para(usuario) -> str:
    """Devuelve el nombre de ruta inicial según el perfil de la cuenta."""
    if es_msp(usuario):
        try:
            reverse("supervision:panel")
        except NoReverseMatch:
            return "catalogo:lista_plantas"
        return "supervision:panel"
    return settings.LOGIN_REDIRECT_URL
