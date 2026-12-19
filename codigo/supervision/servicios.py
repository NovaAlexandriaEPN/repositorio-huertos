"""Servicios de consulta para el panel y la ficha de solo lectura del MSP."""

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Case, IntegerField, Max, Value, When
from django.shortcuts import get_object_or_404

from actividades.servicios import resumen_para_supervision
from comunidades.models import Huerto, RevisionHuerto
from comunidades.provincias import Provincia
from comunidades.servicios import registrar_revision
from cuentas.permisos import es_msp

HUERTOS_POR_PAGINA = 20
DECISIONES_VALIDAS = {
    Huerto.EstadoValidacion.VALIDADO,
    Huerto.EstadoValidacion.RECHAZADO,
}


def marca_configuracion(huerto: Huerto, *, ultima_revision_id: int | None = None) -> str:
    """Devuelve la marca estable de configuración, estado y última revisión del huerto."""
    if ultima_revision_id is None:
        ultima_revision_id = (
            huerto.revisiones.order_by("-id").values_list("pk", flat=True).first() or 0
        )
    return (
        f"{huerto.configuracion_actualizada.isoformat()}"
        f"|{huerto.validacion_estado}|{ultima_revision_id}"
    )


def _exigir_msp(actor) -> None:
    if not es_msp(actor):
        raise PermissionDenied("Esta sección corresponde solo a supervisores del MSP.")


def listar_huertos(msp, provincia: str = "", estado: str = "", pagina=1):
    """Lista los huertos para el panel MSP con filtros, orden y paginación de 20."""
    _exigir_msp(msp)
    provincia_limpia = (provincia or "").strip()
    estado_limpio = (estado or "").strip()

    consulta = (
        Huerto.objects.select_related("comunidad")
        .annotate(
            es_pendiente=Case(
                When(validacion_estado=Huerto.EstadoValidacion.PENDIENTE, then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            ),
            ultima_revision_fecha=Max("revisiones__fecha"),
        )
    )
    if provincia_limpia in Provincia.values:
        consulta = consulta.filter(provincia=provincia_limpia)
    if estado_limpio in Huerto.EstadoValidacion.values:
        consulta = consulta.filter(validacion_estado=estado_limpio)

    consulta = consulta.order_by("es_pendiente", "comunidad__nombre", "pk")
    return Paginator(consulta, HUERTOS_POR_PAGINA).get_page(pagina)


def ficha_huerto(msp, huerto_id: int) -> dict:
    """Devuelve la ficha completa de solo lectura de un huerto para el MSP."""
    _exigir_msp(msp)
    huerto = get_object_or_404(
        Huerto.objects.select_related(
            "comunidad",
            "cerca",
            "suelo",
            "fuente_agua",
            "maestro__usuario",
            "maestro_nombrado_por",
        ).prefetch_related("disenos", "abonos"),
        pk=huerto_id,
    )
    resumen = resumen_para_supervision(huerto)
    revisiones = list(
        huerto.revisiones.select_related("autor").order_by("-fecha", "-id")
    )
    return {
        "huerto": huerto,
        "comunidad": huerto.comunidad,
        "disenos": list(huerto.disenos.all()),
        "abonos": list(huerto.abonos.all()),
        "revisiones": revisiones,
        "configuracion_vista": marca_configuracion(
            huerto, ultima_revision_id=revisiones[0].pk if revisiones else 0
        ),
        **resumen,
    }


def revisar_huerto(
    msp,
    huerto_id: int,
    decision: str,
    motivo: str = "",
    configuracion_vista: str = "",
) -> RevisionHuerto:
    """Valida o rechaza un huerto verificando que su configuración no haya cambiado."""
    _exigir_msp(msp)
    if decision not in DECISIONES_VALIDAS:
        raise ValidationError({"decision": "Elige una decisión válida (validar o rechazar)."})
    motivo_limpio = (motivo or "").strip()
    if decision == Huerto.EstadoValidacion.RECHAZADO and not motivo_limpio:
        raise ValidationError({"motivo": "Explica el motivo del rechazo."})

    with transaction.atomic():
        huerto = get_object_or_404(Huerto.objects.select_related("comunidad"), pk=huerto_id)
        if (configuracion_vista or "").strip() != marca_configuracion(huerto):
            raise ValidationError(
                "El huerto cambió mientras lo revisabas; vuelve a cargar la ficha."
            )
        return registrar_revision(
            huerto,
            autor=msp,
            estado_resultante=decision,
            motivo=motivo_limpio,
        )
