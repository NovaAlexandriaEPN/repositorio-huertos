from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from cuentas.permisos import es_msp, msp_requerido

from . import moderacion, servicios
from .forms import ModeracionMotivoForm, ReporteForm, RespuestaForm, TemaForm


def _url_publicacion(tipo: str, publicacion) -> str:
    if tipo == "tema":
        return reverse("foro:tema", args=[publicacion.pk])
    return reverse("foro:tema", args=[publicacion.tema_id]) + f"#respuesta-{publicacion.pk}"


def _resumen_publicacion(tipo: str, publicacion) -> list[tuple[str, str]]:
    if tipo == "tema":
        autor = publicacion.autor.nombre_completo if publicacion.autor else "-"
        return [("Tipo", "Tema"), ("Título", publicacion.titulo), ("Autor", autor)]
    autor = "Respuesta automática" if publicacion.automatica else (
        publicacion.autor.nombre_completo if publicacion.autor else "-"
    )
    return [("Tipo", "Respuesta"), ("Tema", publicacion.tema.titulo), ("Autor", autor)]


@never_cache
@require_GET
def lista(request):
    """Lista de temas, 20 por página, por última actividad visible."""
    page_obj = servicios.listar_temas(request.GET.get("page"))
    return render(request, "foro/lista.html", {"page_obj": page_obj, "usuario_es_msp": es_msp(request.user)})


@never_cache
@require_http_methods(["GET", "POST"])
def nuevo_tema(request):
    """Formulario para publicar un tema; tras publicar lleva al tema."""
    form = TemaForm(request.POST, request.FILES) if request.method == "POST" else TemaForm()
    if request.method == "POST" and form.is_valid():
        try:
            tema = servicios.crear_tema(request.user, **form.cleaned_data)
        except ValidationError as error:
            # La planta se retiró del catálogo entre que se abrió el formulario y se envió.
            form.add_error("planta", error)
        else:
            return redirect("foro:tema", tema_id=tema.pk)
    return render(request, "foro/nuevo_tema.html", {"form": form})


def _mostrar_tema(request, tema_id, form, status=200):
    contexto = servicios.obtener_tema(request.user, tema_id)
    return render(request, "foro/tema.html", {**contexto, "form": form}, status=status)


@never_cache
@require_GET
def tema(request, tema_id):
    """Tema con sus respuestas y el formulario para responder."""
    return _mostrar_tema(request, tema_id, RespuestaForm())


@never_cache
@require_POST
def responder(request, tema_id):
    """Publica una respuesta; con errores vuelve a mostrar el tema conservando lo escrito."""
    form = RespuestaForm(request.POST, request.FILES)
    if form.is_valid():
        try:
            respuesta = servicios.responder(request.user, tema_id, **form.cleaned_data)
        except ValidationError as error:
            form.add_error(None, error)
        else:
            return redirect(reverse("foro:tema", args=[tema_id]) + f"#respuesta-{respuesta.pk}")
    return _mostrar_tema(request, tema_id, form, status=400)


@never_cache
@msp_requerido
@require_GET
def reportes_pendientes(request):
    """Lista de reportes pendientes agrupados por publicación para el MSP."""
    grupos = moderacion.listar_reportes_pendientes(request.user)
    return render(request, "foro/reportes.html", {"grupos": grupos})


@never_cache
@require_http_methods(["GET", "POST"])
def reportar_publicacion(request, tipo, pk):
    """Formulario para reportar un tema o respuesta visible."""
    publicacion = moderacion.obtener_publicacion(tipo, pk)
    volver_url = _url_publicacion(tipo, publicacion)
    esta_oculta = publicacion.oculto or (tipo == "respuesta" and publicacion.tema.oculto)
    if esta_oculta:
        messages.info(request, "Esta publicación ya está oculta y no recibe reportes.")
        return redirect(volver_url)

    form = ReporteForm(request.POST) if request.method == "POST" else ReporteForm()
    status = 200
    if request.method == "POST":
        if form.is_valid():
            try:
                moderacion.reportar(request.user, tipo, pk, **form.cleaned_data)
            except ValidationError as error:
                form.add_error(None, error)
                status = 400
            else:
                messages.success(request, "Reporte enviado. El personal del MSP lo revisará.")
                return redirect(volver_url)
        else:
            status = 400
    return render(
        request,
        "foro/reportar.html",
        {
            "form": form,
            "tipo": tipo,
            "publicacion": publicacion,
            "resumen": _resumen_publicacion(tipo, publicacion),
            "volver_url": volver_url,
        },
        status=status,
    )


@never_cache
@msp_requerido
@require_http_methods(["GET", "POST"])
def ocultar_publicacion(request, tipo, pk):
    """Confirma y oculta una publicación del foro con motivo obligatorio."""
    publicacion = moderacion.obtener_publicacion(tipo, pk)
    desde_reportes = request.GET.get("origen") == "reportes"
    volver_url = reverse("foro:reportes") if desde_reportes else _url_publicacion(tipo, publicacion)
    if publicacion.oculto:
        messages.info(request, "Esta publicación ya está oculta.")
        return redirect(volver_url)

    form = ModeracionMotivoForm(request.POST) if request.method == "POST" else ModeracionMotivoForm()
    status = 200
    if request.method == "POST":
        if form.is_valid():
            try:
                moderacion.ocultar_publicacion(request.user, tipo, pk, form.cleaned_data["motivo"])
            except ValidationError as error:
                form.add_error(None, error)
                status = 400
            else:
                messages.success(request, "Publicación ocultada.")
                return redirect(volver_url)
        else:
            status = 400

    accion = reverse("foro:ocultar", args=[tipo, pk])
    if desde_reportes:
        accion += "?origen=reportes"
    avisos = [
        (
            "El tema y todas sus respuestas dejarán de mostrarse al resto de usuarios."
            if tipo == "tema"
            else "La respuesta dejará de mostrarse al resto de usuarios."
        ),
        "El autor verá el motivo del ocultamiento; los demás solo verán el aviso de moderación.",
        "Los reportes pendientes de esta publicación quedarán atendidos.",
    ]
    return render(
        request,
        "foro/confirmar_moderacion.html",
        {
            "titulo": "Ocultar publicación",
            "descripcion": "Confirma antes de ocultar esta publicación del foro.",
            "accion": accion,
            "boton": "Confirmar ocultamiento",
            "volver_url": volver_url,
            "resumen": _resumen_publicacion(tipo, publicacion),
            "avisos": avisos,
            "form": form,
            "destructiva": True,
        },
        status=status,
    )


@never_cache
@msp_requerido
@require_http_methods(["GET", "POST"])
def restaurar_publicacion(request, tipo, pk):
    """Confirma y restaura una publicación oculta con motivo obligatorio."""
    publicacion = moderacion.obtener_publicacion(tipo, pk)
    volver_url = _url_publicacion(tipo, publicacion)
    if not publicacion.oculto:
        messages.info(request, "Esta publicación no está oculta.")
        return redirect(volver_url)

    form = ModeracionMotivoForm(request.POST) if request.method == "POST" else ModeracionMotivoForm()
    status = 200
    if request.method == "POST":
        if form.is_valid():
            try:
                moderacion.restaurar_publicacion(request.user, tipo, pk, form.cleaned_data["motivo"])
            except ValidationError as error:
                form.add_error(None, error)
                status = 400
            else:
                messages.success(request, "Publicación restaurada.")
                return redirect(volver_url)
        else:
            status = 400

    return render(
        request,
        "foro/confirmar_moderacion.html",
        {
            "titulo": "Restaurar publicación",
            "descripcion": "Confirma antes de volver a mostrar esta publicación en el foro.",
            "accion": reverse("foro:restaurar", args=[tipo, pk]),
            "boton": "Confirmar restauración",
            "volver_url": volver_url,
            "resumen": _resumen_publicacion(tipo, publicacion),
            "avisos": [
                "La publicación volverá a ser visible en el foro.",
                "El motivo quedará registrado en el historial de moderación.",
            ],
            "form": form,
            "destructiva": False,
        },
        status=status,
    )


@never_cache
@msp_requerido
@require_http_methods(["GET", "POST"])
def descartar_reportes(request, tipo, pk):
    """Confirma y descarta los reportes pendientes de una publicación sin ocultarla."""
    publicacion = moderacion.obtener_publicacion(tipo, pk)
    volver_url = reverse("foro:reportes")
    if request.method == "POST":
        try:
            moderacion.descartar_reportes(request.user, tipo, pk)
        except ValidationError as error:
            messages.info(request, error.messages[0])
        else:
            messages.success(request, "Reportes descartados.")
        return redirect(volver_url)

    return render(
        request,
        "foro/confirmar_moderacion.html",
        {
            "titulo": "Descartar reportes",
            "descripcion": "Confirma antes de descartar los reportes pendientes de esta publicación.",
            "accion": reverse("foro:descartar_reportes", args=[tipo, pk]),
            "boton": "Confirmar descarte",
            "volver_url": volver_url,
            "resumen": _resumen_publicacion(tipo, publicacion),
            "avisos": [
                "Los reportes pendientes de esta publicación se marcarán como descartados.",
                "La publicación seguirá visible en el foro.",
            ],
            "form": None,
            "destructiva": False,
        },
    )
