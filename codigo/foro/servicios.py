"""Reglas del foro: publicar temas y respuestas, listar y mostrar lo oculto según quién mira."""

from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Max, Prefetch, Q
from django.db.models.functions import Coalesce, Greatest
from django.shortcuts import get_object_or_404

from catalogo.models import Planta
from cuentas.permisos import es_msp

from .automatica import crear_respuesta_automatica
from .models import TEMAS_POR_PAGINA, Moderacion, Respuesta, Tema


def listar_temas(pagina):
    """Página de temas ordenada por la última actividad visible, con su número de respuestas.

    La actividad de un tema es su fecha o la de su última respuesta visible. Las
    respuestas ocultas no cuentan ni mueven el tema. Usa una consulta por página.
    """
    visibles = Q(respuestas__oculto=False)
    temas = (
        Tema.objects.select_related("autor", "planta")
        .annotate(
            num_respuestas=Count("respuestas", filter=visibles),
            ultima_respuesta=Max("respuestas__fecha", filter=visibles),
        )
        .annotate(ultima_actividad=Greatest("fecha", Coalesce("ultima_respuesta", "fecha")))
        .order_by("-ultima_actividad", "-pk")
    )
    pagina = Paginator(temas, TEMAS_POR_PAGINA).get_page(pagina)
    for tema in pagina:
        # Etiqueta «MSP» por el perfil del autor, igual que en el tema.
        tema.autor_es_msp = tema.autor.es_msp
    return pagina


def _vista_publicacion(publicacion, usuario, oculta_por=None):
    """Qué puede ver el usuario de una publicación: contenido, aviso de moderación o motivo.

    oculta_por es la publicación cuyo ocultamiento se aplica (la propia o su tema). El motivo
    solo lo ven el autor de esa publicación oculta y el MSP (alcance §4).
    """
    oculta_por = oculta_por or (publicacion if publicacion.oculto else None)
    msp = es_msp(usuario)
    autor_de_lo_oculto = oculta_por is not None and oculta_por.autor_id == usuario.pk
    return {
        "publicacion": publicacion,
        "tipo": "tema" if isinstance(publicacion, Tema) else "respuesta",
        "oculta": oculta_por is not None,
        "ver_contenido": oculta_por is None or msp,
        "ver_motivo": oculta_por is not None and (autor_de_lo_oculto or msp),
        "motivo": oculta_por.motivo_ocultamiento if oculta_por else "",
        "fecha_ocultamiento": oculta_por.ocultado_en if oculta_por else None,
        # La etiqueta depende del perfil del autor, no de que su cuenta siga activa (alcance §4).
        "es_msp_autor": bool(publicacion.autor and publicacion.autor.es_msp),
        "usuario_es_msp": msp,
        "puede_reportar": oculta_por is None,
        # D-02: el MSP ve quién ocultó o restauró la publicación, cuándo y por qué.
        "historial_moderacion": list(publicacion.moderaciones.all()) if msp else [],
    }


def obtener_tema(usuario, tema_id):
    """Tema con sus respuestas, aplicando las reglas de lo oculto para este usuario.

    Ocultar un tema oculta también sus respuestas. Lanza Http404 si el tema no existe.
    """
    temas = Tema.objects.select_related("autor", "planta")
    historial = None
    if es_msp(usuario):
        # Historial de moderación con su autor en una consulta por tipo, sin N+1 (D-02).
        historial = Prefetch("moderaciones", queryset=Moderacion.objects.select_related("autor"))
        temas = temas.prefetch_related(historial)
    tema = get_object_or_404(temas, pk=tema_id)
    respuestas = tema.respuestas.select_related("autor")
    if historial is not None:
        respuestas = respuestas.prefetch_related(historial)
    tema_oculto = tema if tema.oculto else None
    vistas = [_vista_publicacion(r, usuario, oculta_por=r if r.oculto else tema_oculto) for r in respuestas]
    return {
        "tema": _vista_publicacion(tema, usuario),
        "respuestas": vistas,
        # Mismo criterio que la lista: no cuentan las respuestas ocultadas por sí mismas.
        "num_respuestas_visibles": sum(not r.oculto for r in respuestas),
        "puede_responder": not tema.oculto,
    }


@transaction.atomic
def crear_tema(usuario, titulo, texto, planta=None, imagen=None, descripcion_imagen=""):
    """Publica un tema. Si tiene planta, añade en la misma transacción la respuesta automática.

    imagen es el archivo ya procesado por procesar_imagen (lo hace el formulario).
    Una planta retirada por el MSP no se puede elegir para un tema nuevo (M3b).
    """
    # Se consulta la base y no el objeto recibido, que pudo leerse antes del retiro.
    if planta is not None and not Planta.objects.filter(pk=planta.pk, activa=True).exists():
        raise ValidationError("Esa planta fue retirada del catálogo por el MSP. Elige otra o deja «Ninguna».")
    tema = Tema.objects.create(autor=usuario, titulo=titulo, texto=texto, planta=planta,
                               imagen=imagen or "", descripcion_imagen=descripcion_imagen if imagen else "")
    crear_respuesta_automatica(tema)
    return tema


@transaction.atomic
def responder(usuario, tema_id, texto, imagen=None, descripcion_imagen=""):
    """Publica una respuesta con imagen opcional. Un tema oculto no recibe respuestas."""
    tema = get_object_or_404(Tema, pk=tema_id)
    if tema.oculto:
        raise ValidationError("Este tema fue ocultado por moderación del MSP y ya no recibe respuestas.")
    return Respuesta.objects.create(tema=tema, autor=usuario, texto=texto,
                                    imagen=imagen or "", descripcion_imagen=descripcion_imagen if imagen else "")
