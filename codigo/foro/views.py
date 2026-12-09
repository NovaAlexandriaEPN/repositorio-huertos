from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from cuentas.permisos import es_msp

from . import servicios
from .forms import RespuestaForm, TemaForm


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
