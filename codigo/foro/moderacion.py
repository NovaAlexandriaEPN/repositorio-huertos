"""Reglas de moderación del foro: reportes, ocultamiento, restauración y descarte."""

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from cuentas.permisos import es_msp

from .models import Reporte, Respuesta, Tema

TIPOS_PUBLICACION = {"tema": Tema, "respuesta": Respuesta}


def _exigir_msp(actor) -> None:
    if not es_msp(actor):
        raise PermissionDenied("Solo el personal del MSP puede moderar el foro.")


def obtener_publicacion(tipo: str, pk: int):
    """Obtiene un tema o una respuesta por tipo ('tema' o 'respuesta') y clave."""
    modelo = TIPOS_PUBLICACION.get(tipo)
    if modelo is None:
        raise Http404("Tipo de publicación no válido.")
    if modelo is Tema:
        return get_object_or_404(Tema.objects.select_related("autor", "planta"), pk=pk)
    return get_object_or_404(Respuesta.objects.select_related("autor", "tema", "tema__planta"), pk=pk)


def _filtro_reportes(tipo: str, pk: int) -> dict:
    return {"tema_id": pk} if tipo == "tema" else {"respuesta_id": pk}


@transaction.atomic
def reportar(usuario, tipo: str, pk: int, motivo: str, detalle: str = "") -> Reporte:
    """Registra un reporte de una cuenta sobre una publicación visible (uno por cuenta)."""
    publicacion = obtener_publicacion(tipo, pk)
    esta_oculta = publicacion.oculto or (isinstance(publicacion, Respuesta) and publicacion.tema.oculto)
    if esta_oculta:
        raise ValidationError("Esta publicación ya está oculta y no recibe reportes.")
    if motivo not in Reporte.Motivo.values:
        raise ValidationError({"motivo": "Elige un motivo válido para el reporte."})
    detalle_limpio = (detalle or "").strip()
    if motivo == Reporte.Motivo.OTRO and not detalle_limpio:
        raise ValidationError({"detalle": "Explica brevemente el motivo del reporte."})

    filtro = _filtro_reportes(tipo, publicacion.pk)
    if Reporte.objects.filter(cuenta=usuario, **filtro).exists():
        raise ValidationError("Ya reportaste esta publicación.")

    try:
        return Reporte.objects.create(
            cuenta=usuario,
            motivo=motivo,
            detalle=detalle_limpio,
            **filtro,
        )
    except IntegrityError as error:
        raise ValidationError("Ya reportaste esta publicación.") from error


def listar_reportes_pendientes(msp) -> list[dict]:
    """Devuelve los reportes pendientes agrupados por publicación para el MSP."""
    _exigir_msp(msp)
    pendientes = (
        Reporte.objects.filter(estado=Reporte.Estado.PENDIENTE)
        .select_related("cuenta", "tema", "tema__autor", "respuesta", "respuesta__autor", "respuesta__tema")
        .order_by("fecha", "pk")
    )
    grupos: dict[tuple[str, int], dict] = {}
    for rep in pendientes:
        if rep.tema_id is not None:
            tipo, pk, pub = "tema", rep.tema_id, rep.tema
            tema_id = rep.tema_id
            titulo = rep.tema.titulo
            resumen = rep.tema.texto[:180]
        else:
            tipo, pk, pub = "respuesta", rep.respuesta_id, rep.respuesta
            tema_id = rep.respuesta.tema_id
            titulo = f"Respuesta en «{rep.respuesta.tema.titulo}»"
            resumen = (
                "Respuesta automática: ficha del catálogo"
                if rep.respuesta.automatica
                else rep.respuesta.texto[:180]
            )
        clave = (tipo, pk)
        if clave not in grupos:
            grupos[clave] = {
                "tipo": tipo,
                "pk": pk,
                "publicacion": pub,
                "tema_id": tema_id,
                "titulo": titulo,
                "resumen": resumen,
                "oculto": pub.oculto,
                "reportes": [],
                "primer_reporte": rep.fecha,
            }
        grupos[clave]["reportes"].append(rep)
    for grupo in grupos.values():
        grupo["total_reportes"] = len(grupo["reportes"])
    return list(grupos.values())


@transaction.atomic
def ocultar_publicacion(msp, tipo: str, pk: int, motivo: str):
    """Oculta un tema o respuesta vía el método del modelo y atiende sus reportes pendientes."""
    _exigir_msp(msp)
    publicacion = obtener_publicacion(tipo, pk)
    publicacion.ocultar(msp, motivo)
    Reporte.objects.filter(
        estado=Reporte.Estado.PENDIENTE, **_filtro_reportes(tipo, publicacion.pk)
    ).update(
        estado=Reporte.Estado.ATENDIDO,
        resuelto_por=msp,
        resuelto_en=publicacion.ocultado_en,
    )
    return publicacion


@transaction.atomic
def restaurar_publicacion(msp, tipo: str, pk: int, motivo: str):
    """Restaura un tema o respuesta oculta vía el método del modelo."""
    _exigir_msp(msp)
    publicacion = obtener_publicacion(tipo, pk)
    publicacion.restaurar(msp, motivo)
    return publicacion


@transaction.atomic
def descartar_reportes(msp, tipo: str, pk: int) -> int:
    """Marca como descartados los reportes pendientes de una publicación sin ocultarla."""
    _exigir_msp(msp)
    publicacion = obtener_publicacion(tipo, pk)
    actualizados = Reporte.objects.filter(
        estado=Reporte.Estado.PENDIENTE, **_filtro_reportes(tipo, publicacion.pk)
    ).update(
        estado=Reporte.Estado.DESCARTADO,
        resuelto_por=msp,
        resuelto_en=timezone.now(),
    )
    if not actualizados:
        raise ValidationError("No hay reportes pendientes para esta publicación.")
    return actualizados
