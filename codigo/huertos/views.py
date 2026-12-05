from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from cuentas.permisos import url_inicio_para


@never_cache
@require_GET
def inicio(request):
    """Entrada privada al huerto o al panel MSP según el perfil autenticado."""
    return redirect(url_inicio_para(request.user))
