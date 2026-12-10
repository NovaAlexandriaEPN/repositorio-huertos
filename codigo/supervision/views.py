"""Vistas del módulo de supervisión MSP (panel, ficha y revisión)."""

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from comunidades.models import Huerto
from comunidades.provincias import Provincia
from cuentas.permisos import msp_requerido

from . import servicios
from .forms import RevisionHuertoForm


def _adjuntar_errores(form, error: ValidationError) -> None:
    if hasattr(error, "message_dict"):
        for campo, mensajes in error.message_dict.items():
            destino = campo if campo in form.fields else None
            for mensaje in mensajes:
                form.add_error(destino, mensaje)
    else:
        for mensaje in error.messages:
            form.add_error(None, mensaje)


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


@msp_requerido
def revisar_huerto(request, huerto_id: int):
    """Confirma y registra la validación o el rechazo de un huerto por el MSP."""
    huerto = get_object_or_404(Huerto.objects.select_related("comunidad"), pk=huerto_id)

    if request.method == "POST":
        decision = request.POST.get("decision", "").strip()
        if decision not in servicios.DECISIONES_VALIDAS:
            decision = Huerto.EstadoValidacion.VALIDADO
        form = RevisionHuertoForm(request.POST)
        if form.is_valid():
            try:
                servicios.revisar_huerto(
                    request.user,
                    huerto.pk,
                    decision=form.cleaned_data["decision"],
                    motivo=form.cleaned_data["motivo"],
                    configuracion_vista=form.cleaned_data["configuracion_vista"],
                )
            except ValidationError as error:
                _adjuntar_errores(form, error)
            else:
                if form.cleaned_data["decision"] == Huerto.EstadoValidacion.VALIDADO:
                    messages.success(request, "Huerto validado correctamente.")
                else:
                    messages.success(request, "Huerto rechazado con el motivo indicado.")
                return redirect("supervision:ficha_huerto", huerto_id=huerto.pk)
    else:
        decision = request.GET.get("decision", "").strip()
        if decision not in servicios.DECISIONES_VALIDAS:
            return redirect("supervision:ficha_huerto", huerto_id=huerto.pk)
        vista_param = request.GET.get("v", "").strip() or servicios.marca_configuracion(huerto)
        form = RevisionHuertoForm(
            initial={
                "decision": decision,
                "configuracion_vista": vista_param,
            }
        )

    es_rechazo = decision == Huerto.EstadoValidacion.RECHAZADO
    resumen = [
        ("Comunidad", huerto.comunidad.nombre),
        ("Provincia y parroquia", f"{huerto.provincia}, {huerto.parroquia}"),
        ("Estado actual", huerto.get_validacion_estado_display()),
        ("Decisión", "Rechazar huerto" if es_rechazo else "Validar huerto"),
    ]
    avisos = (
        [
            "El huerto pasará a estado Rechazado y dejará de figurar como validado.",
            "El responsable verá el motivo en «Mi huerto» para poder corregirlo.",
        ]
        if es_rechazo
        else [
            "El huerto pasará a estado Validado y será visible en el mapa y el ranking nacional.",
            "Si el responsable modifica la configuración más adelante, volverá a Pendiente.",
        ]
    )
    contexto = {
        "huerto": huerto,
        "form": form,
        "es_rechazo": es_rechazo,
        "titulo_accion": "Confirmar rechazo del huerto" if es_rechazo else "Confirmar validación del huerto",
        "texto_boton": "Confirmar rechazo" if es_rechazo else "Confirmar validación",
        "url_ficha": reverse("supervision:ficha_huerto", args=[huerto.pk]),
        "resumen": resumen,
        "avisos": avisos,
    }
    return render(request, "supervision/revisar.html", contexto)
