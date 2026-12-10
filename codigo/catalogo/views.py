from datetime import date

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

from cuentas.permisos import msp_requerido

from . import servicios
from .forms import PlantaForm
from .models import Planta


@require_GET
def lista_plantas(request):
    plantas = servicios.listar_plantas()
    return render(request, "catalogo/lista_plantas.html", {"plantas": plantas, "total": plantas.count()})


@require_GET
def detalle_planta(request, codigo):
    planta = get_object_or_404(Planta, codigo=codigo)
    omitidos = {
        "id", "codigo", "nombre_comun", "imagen_ruta", "fuentes", "campos_no_verificados",
        "activa", "imagen_archivo", "imagen_descripcion", "actualizada_por", "actualizada_fecha",
    }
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
def fuentes(request):
    """Fuentes de la información del producto, por secciones y sin repetir (HU-021)."""
    return render(request, "catalogo/fuentes.html", {
        **servicios.fuentes_del_producto(), "periodo": servicios.periodo_calendario(),
    })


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


# --- Gestión del catálogo por el MSP (M3a) -----------------------------------


@msp_requerido
@require_GET
def gestion_plantas(request):
    """Lista del MSP con todas las fichas, activas y retiradas."""
    plantas = servicios.listar_plantas_gestion(request.user)
    return render(request, "catalogo/gestion_plantas.html", {"plantas": plantas})


def _errores_al_formulario(form, error):
    """Muestra en el formulario los errores que devuelve el servicio."""
    if not hasattr(error, "error_dict"):
        form.add_error(None, error)
        return
    for campo, mensajes in error.message_dict.items():
        form.add_error(campo if campo in form.fields else None, mensajes)


def _formulario_planta(request, form, planta=None, status=200, version=None):
    if version is None and planta is not None:
        version = servicios.version_ficha(planta)
    # El navegador no conserva un archivo elegido cuando el formulario vuelve con errores.
    foto_descartada = request.method == "POST" and bool(request.FILES.get("foto"))
    contexto = {"form": form, "planta": planta, "version": version, "foto_descartada": foto_descartada}
    return render(request, "catalogo/formulario_planta.html", contexto, status=status)


@msp_requerido
@require_http_methods(["GET", "POST"])
def crear_planta(request):
    """Formulario de una ficha nueva, con foto opcional."""
    if request.method != "POST":
        return _formulario_planta(request, PlantaForm())
    form = PlantaForm(request.POST, request.FILES)
    if form.is_valid():
        try:
            planta = servicios.crear_planta(request.user, form.datos_ficha())
        except ValidationError as error:
            _errores_al_formulario(form, error)
        else:
            messages.success(request, f"Se creó la ficha de {planta.nombre_comun}.")
            return redirect("catalogo:detalle_planta", codigo=planta.codigo)
    return _formulario_planta(request, form, status=400)


@msp_requerido
@require_http_methods(["GET", "POST"])
def editar_planta(request, codigo):
    """Formulario con la ficha actual. El código no se edita."""
    planta = get_object_or_404(Planta, codigo=codigo)
    if request.method != "POST":
        return _formulario_planta(request, PlantaForm(planta=planta), planta)
    # Se reenvía la versión con la que se abrió el formulario, no la actual: si otra
    # cuenta guardó entretanto, hay que volver a abrir la ficha para no borrar su cambio.
    version = request.POST.get("version", "")
    form = PlantaForm(request.POST, request.FILES, planta=planta, version=version)
    if form.is_valid():
        try:
            planta = servicios.editar_planta(request.user, codigo, form.datos_ficha(), version=version)
        except ValidationError as error:
            _errores_al_formulario(form, error)
        else:
            messages.success(request, f"Se guardaron los cambios de {planta.nombre_comun}.")
            return redirect("catalogo:detalle_planta", codigo=planta.codigo)
    return _formulario_planta(request, form, planta, status=400, version=version)


def _confirmar_estado(request, codigo, retirar):
    """Pantalla de confirmación y cambio de estado: retirar o reactivar (M3b)."""
    planta = get_object_or_404(Planta, codigo=codigo)
    url_gestion = reverse("catalogo:gestion_plantas")
    if request.method == "POST":
        try:
            if retirar:
                planta = servicios.retirar_planta(request.user, codigo)
                messages.success(request, f"{planta.nombre_comun} se retiró del catálogo.")
            else:
                planta = servicios.reactivar_planta(request.user, codigo)
                messages.success(request, f"{planta.nombre_comun} volvió al catálogo.")
        except ValidationError as error:
            # Doble clic o dos pestañas: la planta ya estaba en ese estado.
            messages.info(request, error.messages[0])
        return redirect(url_gestion)
    if planta.activa != retirar:
        messages.info(request, f"{planta.nombre_comun} ya estaba {'retirada' if retirar else 'activa'}.")
        return redirect(url_gestion)
    resumen = [
        ("Planta", planta.nombre_comun),
        ("Código", planta.codigo),
        ("Huertos que la tienen", planta.selecciones_huerto.count() or "Ninguno"),
        ("Temas del foro con esta planta", planta.temas_foro.count() or "Ninguno"),
    ]
    if retirar:
        avisos = [
            "Deja de aparecer en el catálogo, en la elección de plantas del huerto y al crear temas del foro.",
            "Los huertos que ya la tienen la conservan con su historial, y el foro conserva sus temas. "
            "Se muestra con la etiqueta «Retirada del catálogo por el MSP».",
            "No se borra nada: puedes reactivarla cuando quieras.",
        ]
    else:
        avisos = ["Vuelve a aparecer en el catálogo, en la elección de plantas del huerto y al crear temas del foro."]
    contexto = {
        "planta": planta, "retirar": retirar, "resumen": resumen, "avisos": avisos,
        "url_accion": reverse("catalogo:retirar_planta" if retirar else "catalogo:reactivar_planta", args=[codigo]),
        "url_gestion": url_gestion,
    }
    return render(request, "catalogo/confirmar_estado.html", contexto)


@msp_requerido
@require_http_methods(["GET", "POST"])
def retirar_planta(request, codigo):
    return _confirmar_estado(request, codigo, retirar=True)


@msp_requerido
@require_http_methods(["GET", "POST"])
def reactivar_planta(request, codigo):
    return _confirmar_estado(request, codigo, retirar=False)
