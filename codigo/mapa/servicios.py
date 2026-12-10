"""Servicios del mapa del Ecuador con visibilidad por perfil y privacidad."""

from django.db.models import Count, Q

from comunidades.models import Huerto, Miembro
from cuentas.permisos import es_msp


def _coordenada_visible(valor, *, exacta: bool) -> float:
    numero = float(valor)
    return numero if exacta else round(numero, 2)


def huertos_para_mapa(usuario) -> list[dict]:
    """Devuelve los huertos visibles para la cuenta en el mapa del Ecuador.

    Reglas:
    - Solo incluye huertos con latitud y longitud registradas.
    - El perfil MSP ve todos los huertos con ubicación y coordenadas exactas.
    - Participantes y responsables ven los huertos validados y su propio huerto
      en cualquier estado (marcado como propio).
    - Las coordenadas de otras comunidades se redondean a 2 decimales (~1,1 km);
      solo el propio huerto y el MSP reciben coordenadas exactas.
    - Nunca incluye dirección, datos de contacto ni nombres de personas.
    """
    es_supervisor = es_msp(usuario)
    comunidad_propia_id = None

    if not es_supervisor:
        comunidad_propia_id = (
            Miembro.objects.filter(usuario_id=usuario.pk)
            .values_list("comunidad_id", flat=True)
            .first()
        )

    consulta = Huerto.objects.filter(
        latitud__isnull=False,
        longitud__isnull=False,
    )

    if not es_supervisor:
        filtro = Q(validacion_estado=Huerto.EstadoValidacion.VALIDADO)
        if comunidad_propia_id is not None:
            filtro |= Q(comunidad_id=comunidad_propia_id)
        consulta = consulta.filter(filtro)

    huertos = (
        consulta.select_related("comunidad")
        .annotate(num_plantas=Count("plantas"))
        .order_by("comunidad__nombre", "pk")
    )

    resultado = []
    for huerto in huertos:
        es_propio = comunidad_propia_id is not None and huerto.comunidad_id == comunidad_propia_id
        coordenadas_exactas = es_supervisor or es_propio
        resultado.append(
            {
                "comunidad": huerto.comunidad.nombre,
                "tipo": huerto.comunidad.get_tipo_display(),
                "provincia": huerto.get_provincia_display(),
                "parroquia": huerto.parroquia,
                "plantas": huerto.num_plantas,
                "estado": huerto.validacion_estado,
                "estado_texto": huerto.get_validacion_estado_display(),
                "es_propio": es_propio,
                "latitud": _coordenada_visible(huerto.latitud, exacta=coordenadas_exactas),
                "longitud": _coordenada_visible(huerto.longitud, exacta=coordenadas_exactas),
                "coordenadas_aproximadas": not coordenadas_exactas,
            }
        )
    return resultado
