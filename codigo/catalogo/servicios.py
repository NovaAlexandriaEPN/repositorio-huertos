"""Consultas del catálogo local y gestión de fichas por el MSP.

Las consultas no cambian datos del huerto ni del historial. Las funciones de
gestión (M3a) solo las usa una cuenta MSP y guardan quién editó y cuándo.
"""
import hashlib
from calendar import monthrange
from datetime import date, datetime, time

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.text import slugify

from cuentas.permisos import es_msp

from .datos.actividades import FASES_RECOMENDADAS
from .datos.huerto import FUENTES_HUERTO
from .datos.luna import NOMBRES_ANCESTRALES
from .models import EventoLunar, Planta, TipoActividad


def plantas_activas():
    """Plantas que se pueden elegir: no retiradas por el MSP (M3b).

    La usan el catálogo público, la elección de plantas del huerto y los temas del foro.
    """
    return Planta.objects.filter(activa=True)


def listar_plantas():
    """Fichas del catálogo público: solo las activas, en su orden por defecto."""
    return plantas_activas()


def listar_guias():
    """Todas las guías de actividades en su orden por defecto."""
    return TipoActividad.objects.all()


def recomendaciones_por_fase():
    """{tipo de evento lunar: [guías que recomiendan esa fase]}. Solo informativo."""
    por_fase = {}
    for guia in TipoActividad.objects.filter(codigo__in=FASES_RECOMENDADAS).order_by("pk"):
        for fase in FASES_RECOMENDADAS[guia.codigo]:
            por_fase.setdefault(fase, []).append(guia)
    return por_fase


def filas_calendario(eventos):
    """Cada evento con su nombre ancestral y las actividades recomendadas."""
    por_fase = recomendaciones_por_fase()
    return [{"evento": evento, "nombre_ancestral": NOMBRES_ANCESTRALES.get(evento.tipo, ""),
             "recomendaciones": por_fase.get(evento.tipo, [])} for evento in eventos]


def periodo_calendario():
    """Período cargado en meses completos de hora local, o None si no hay eventos.

    Va del primer día del mes del primer evento al último día del mes del último
    evento. Se deduce de los datos: añadir eventos amplía el período sin cambiar
    el código.
    """
    primero = EventoLunar.objects.order_by("instante").first()
    ultimo = EventoLunar.objects.order_by("-instante").first()
    if primero is None:
        return None
    desde = timezone.localtime(primero.instante)
    hasta = timezone.localtime(ultimo.instante)
    return {
        "inicio": date(desde.year, desde.month, 1),
        "fin": date(hasta.year, hasta.month, monthrange(hasta.year, hasta.month)[1]),
    }


def anio_de_mes(mes, periodo, hoy):
    """Año que corresponde a un mes pedido sin año: el del período si cae dentro, si no el actual."""
    if periodo is not None:
        anio = periodo["inicio"].year
        while date(anio, mes, 1) <= periodo["fin"]:
            if date(anio, mes, 1) >= periodo["inicio"]:
                return anio
            anio += 1
    return hoy.year


def _mes_desplazado(anio, mes, meses):
    """(año, mes) desplazado un número de meses hacia adelante o hacia atrás."""
    indice = anio * 12 + (mes - 1) + meses
    return indice // 12, indice % 12 + 1


def navegacion_meses(anio, mes, periodo):
    """Enlaces al mes anterior y siguiente, limitados al período cargado.

    Fuera del período solo se ofrece ir al mes más cercano que tiene datos
    («ir_a» verdadero). Sin datos no hay navegación.
    """
    if periodo is None:
        return {"anterior": None, "siguiente": None}
    primero = (periodo["inicio"].year, periodo["inicio"].month)
    ultimo = (periodo["fin"].year, periodo["fin"].month)
    actual = (anio, mes)
    if actual < primero:
        return {"anterior": None, "siguiente": {"anio": primero[0], "mes": primero[1], "ir_a": True}}
    if actual > ultimo:
        return {"anterior": {"anio": ultimo[0], "mes": ultimo[1], "ir_a": True}, "siguiente": None}
    previo = _mes_desplazado(anio, mes, -1)
    proximo = _mes_desplazado(anio, mes, 1)
    return {
        "anterior": {"anio": previo[0], "mes": previo[1], "ir_a": False} if previo >= primero else None,
        "siguiente": {"anio": proximo[0], "mes": proximo[1], "ir_a": False} if proximo <= ultimo else None,
    }


def calendario_local(anio, mes, fecha):
    """Eventos de un mes en hora local y las fases cercanas a una fecha de referencia.

    Solo muestra eventos cargados: no deduce la fase de ningún día. Las fases
    cercanas se calculan únicamente si la fecha está dentro del período cargado.
    """
    primer_dia = date(anio, mes, 1)
    siguiente_anio, siguiente_mes = _mes_desplazado(anio, mes, 1)
    inicio = timezone.make_aware(datetime.combine(primer_dia, time.min))
    siguiente = timezone.make_aware(datetime(siguiente_anio, siguiente_mes, 1))
    periodo = periodo_calendario()
    dentro = periodo is not None and periodo["inicio"] <= fecha <= periodo["fin"]
    mes_dentro = periodo is not None and periodo["inicio"] <= primer_dia <= periodo["fin"]
    instante = timezone.make_aware(datetime.combine(fecha, time.min))
    eventos = EventoLunar.objects.filter(instante__gte=inicio, instante__lt=siguiente)
    return {
        "eventos": eventos,
        "filas": filas_calendario(eventos),
        "anterior": EventoLunar.objects.filter(instante__lt=instante).last() if dentro else None,
        "siguiente": EventoLunar.objects.filter(instante__gte=instante).first() if dentro else None,
        "dentro_periodo": dentro,
        "mes_dentro": mes_dentro,
        "periodo": periodo,
        "navegacion": navegacion_meses(anio, mes, periodo),
        "clave_mes": f"{anio}-{mes:02d}",
    }


# --- Gestión del catálogo por el MSP (M3a) -----------------------------------

# Campos de la ficha que el MSP edita en el formulario (M3a) y la foto (M3b).
# imagen_archivo recibe el archivo ya procesado por procesar_imagen, o "" para quitar la foto subida;
# imagen_ruta solo cambia a None, cuando una foto nueva reemplaza o se quita una de las 18 iniciales.
CAMPOS_EDITABLES = (
    "nombre_comun", "nombre_cientifico", "familia", "altitud_msnm", "otros_nombres",
    "provincias_ecuador", "ciclo", "cualidad_ancestral", "parte_utilizada",
    "usos_documentados", "contraindicaciones", "fuentes", "campos_no_verificados",
    "observaciones", "imagen_archivo", "imagen_ruta", "imagen_descripcion", "imagen_autor",
    "imagen_fuente", "imagen_licencia",
)
CARPETA_FOTOS = "catalogo/"
CODIGO_MAX = Planta._meta.get_field("codigo").max_length
NOMBRE_REPETIDO = (
    "Ya existe una planta con ese nombre común o con uno equivalente "
    "(solo cambian mayúsculas, tildes, la ñ por n o signos)."
)


def _exigir_msp(usuario):
    if not es_msp(usuario):
        raise PermissionDenied("Solo el MSP gestiona el catálogo.")


def listar_plantas_gestion(usuario):
    """Todas las fichas, activas y retiradas, con el autor de la última edición."""
    _exigir_msp(usuario)
    return Planta.objects.select_related("actualizada_por")


def generar_codigo(nombre_comun):
    """Código estable de una planta nueva: el nombre común en minúsculas, sin tildes ni espacios."""
    return slugify(nombre_comun)[:CODIGO_MAX].strip("-")


def combinar_fuentes(anteriores, nuevas):
    """Fuentes en el formato de las fichas a partir de pares (título, enlace).

    Si una fuente ya existía con el mismo título y enlace, se conserva completa
    (autor, referencia y campos), para que editar la ficha no pierda esos datos.
    """
    resultado = []
    for titulo, url in nuevas:
        url = url or None
        existente = next(
            (f for f in anteriores if f.get("titulo") == titulo and (f.get("url") or None) == url), None
        )
        resultado.append(existente or {"autor": "", "titulo": titulo, "url": url, "referencia": "", "campos": []})
    return resultado


def clave_nombre(nombre_comun):
    """Forma de comparar nombres: sin mayúsculas, tildes, signos ni espacios de más.

    «Ruda», «RUDA» y «Rúda» dan la misma clave, igual que el código que se genera al
    crear. Así crear y editar usan el mismo criterio. Como el código, trata la «ñ»
    como «n» («Peña» y «Pena» se consideran el mismo nombre).
    """
    return slugify(nombre_comun) or nombre_comun.casefold().strip()


def nombre_repetido(nombre_comun, excluir_pk=None):
    """Indica si otra planta ya usa ese nombre común o uno equivalente (ver clave_nombre).

    Se compara en Python porque SQLite solo ignora mayúsculas en letras sin tilde
    (para SQLite «LLANTÉN» y «Llantén» serían distintos). El catálogo es pequeño.
    """
    buscada = clave_nombre(nombre_comun)
    otras = Planta.objects.exclude(pk=excluir_pk).values_list("nombre_comun", flat=True)
    return any(clave_nombre(nombre) == buscada for nombre in otras)


def version_ficha(planta):
    """Marca de la última edición, para detectar si otra cuenta guardó la ficha mientras se editaba."""
    return planta.actualizada_fecha.isoformat() if planta.actualizada_fecha else ""


def _validar_datos(datos):
    desconocidos = sorted(set(datos) - set(CAMPOS_EDITABLES))
    if desconocidos:
        raise ValueError(f"Campos que el formulario del MSP no edita: {', '.join(desconocidos)}")


def _borrar_foto(nombre):
    """Borra del disco una foto subida que ya no usa la ficha. Solo toca media/catalogo/."""
    if nombre and nombre.startswith(CARPETA_FOTOS):
        Planta._meta.get_field("imagen_archivo").storage.delete(nombre)


def _guardar(planta, autor, foto_anterior=""):
    """Valida la ficha completa, registra la edición y la guarda.

    Si la ficha cambió o quitó su foto subida, la anterior se borra cuando la
    transacción se confirma; si el guardado falla, se borra la foto nueva.
    """
    errores = {}
    if nombre_repetido(planta.nombre_comun, planta.pk):
        errores["nombre_comun"] = NOMBRE_REPETIDO
    if not planta.fuentes:
        errores["fuentes"] = "Agrega al menos una fuente."
    if errores:
        raise ValidationError(errores)
    planta.actualizada_por = autor
    planta.actualizada_fecha = timezone.now()
    planta.full_clean()
    foto_nueva = bool(planta.imagen_archivo) and not planta.imagen_archivo._committed
    try:
        with transaction.atomic():
            planta.save()
    except IntegrityError as error:
        if foto_nueva:
            _borrar_foto(planta.imagen_archivo.name)
        # Otra cuenta MSP guardó el mismo nombre o código en el mismo instante.
        raise ValidationError({"nombre_comun": NOMBRE_REPETIDO}) from error
    if foto_anterior and foto_anterior != planta.imagen_archivo.name:
        transaction.on_commit(lambda: _borrar_foto(foto_anterior))
    return planta


def crear_planta(autor, datos):
    """Crea una ficha nueva. El código se genera del nombre común y no cambia después."""
    _exigir_msp(autor)
    _validar_datos(datos)
    datos = dict(datos)
    codigo = generar_codigo(datos.get("nombre_comun", ""))
    if not codigo:
        raise ValidationError({"nombre_comun": "El nombre común necesita al menos una letra o un número."})
    if nombre_repetido(datos.get("nombre_comun", "")):
        raise ValidationError({"nombre_comun": NOMBRE_REPETIDO})
    if Planta.objects.filter(codigo=codigo).exists():
        raise ValidationError({"nombre_comun": (
            f"Ya existe una planta con el código «{codigo}», que se generaría con este nombre. "
            "Revisa si es la misma planta antes de crearla."
        )})
    datos["fuentes"] = combinar_fuentes([], datos.get("fuentes", []))
    return _guardar(Planta(codigo=codigo, **datos), autor)


def editar_planta(autor, codigo, datos, version=None):
    """Actualiza la ficha indicada. El código no se edita.

    Si llega la versión con la que se abrió el formulario y la ficha cambió desde
    entonces, no guarda: así una edición no borra sin aviso la de otra cuenta MSP.
    """
    _exigir_msp(autor)
    _validar_datos(datos)
    with transaction.atomic():
        planta = Planta.objects.select_for_update().get(codigo=codigo)
        nuevos = {
            campo: combinar_fuentes(planta.fuentes, valor) if campo == "fuentes" else valor
            for campo, valor in datos.items()
        }
        if version is not None and version != version_ficha(planta):
            # Doble clic en «Guardar»: el mismo autor reenvía lo que ya quedó guardado.
            # Una foto repetida se reconoce por su contenido; otra foto distinta es un conflicto.
            if planta.actualizada_por_id == autor.pk and all(
                _misma_foto(valor, planta.imagen_archivo) if campo == "imagen_archivo" and hasattr(valor, "read")
                else getattr(planta, campo) == valor
                for campo, valor in nuevos.items()
            ):
                return planta
            raise ValidationError(
                "Esta ficha se guardó de nuevo mientras la editabas (por otra cuenta del MSP o desde otra pestaña). "
                "Abre la ficha de nuevo para ver la versión actual y vuelve a hacer tus cambios."
            )
        foto_anterior = planta.imagen_archivo.name
        for campo, valor in nuevos.items():
            setattr(planta, campo, valor)
        return _guardar(planta, autor, foto_anterior)


def _huella(contenido):
    return hashlib.sha256(contenido).hexdigest()


def _misma_foto(nueva, guardada):
    """Compara por contenido una foto recién procesada con la que ya tiene la ficha.

    procesar_imagen da el mismo resultado para el mismo archivo, así que un doble clic
    produce la misma huella; una foto distinta (por ejemplo, desde otra pestaña) no.
    """
    if not guardada:
        return False
    nueva.seek(0)
    huella_nueva = _huella(nueva.read())
    nueva.seek(0)
    try:
        with guardada.open("rb") as archivo:
            return _huella(archivo.read()) == huella_nueva
    except OSError:
        return False


def _cambiar_estado(autor, codigo, activa):
    _exigir_msp(autor)
    with transaction.atomic():
        planta = Planta.objects.select_for_update().get(codigo=codigo)
        if planta.activa == activa:
            raise ValidationError(
                f"{planta.nombre_comun} ya estaba {'activa' if activa else 'retirada'}; no se cambió nada."
            )
        planta.activa = activa
        planta.actualizada_por = autor
        planta.actualizada_fecha = timezone.now()
        planta.save(update_fields=["activa", "actualizada_por", "actualizada_fecha"])
    return planta


def retirar_planta(autor, codigo):
    """Retira la planta del catálogo sin borrarla. Los huertos y el foro que ya la usan la conservan."""
    return _cambiar_estado(autor, codigo, activa=False)


def reactivar_planta(autor, codigo):
    """Vuelve a mostrar una planta retirada en el catálogo y en las listas de elección."""
    return _cambiar_estado(autor, codigo, activa=True)


# --- Página de fuentes (J6, HU-021, alcance §9) ------------------------------

# Documento principal del dominio. Las fichas, las guías y el configurador lo citan
# con títulos distintos y no siempre con enlace; aquí se muestra una sola vez.
DOCUMENTO_MSP = {
    "autor": "Ministerio de Salud Pública del Ecuador, Dirección Nacional de Salud Intercultural",
    "titulo": "Implementación de huertos medicinales en los establecimientos de salud del primer nivel "
              "de atención. Lineamientos, 1.ª ed., Quito, 2017",
    "url": "https://www.salud.gob.ec/wp-content/uploads/2022/09/"
           "MSP-Lineamientos-implementaci%D0%B2n-huertos-medicinales-PNA-2017-2.pdf",
}

FUENTE_MAPA = {
    "autor": "Colaboradores de OpenStreetMap",
    "titulo": "OpenStreetMap: fondo del mapa (teselas), datos bajo la licencia ODbL",
    "url": "https://www.openstreetmap.org/copyright",
}

FUENTE_USNO = "U.S. Naval Observatory (USNO), Astronomical Applications Department: «Phases of the Moon»"


def _es_documento_msp(fuente):
    """Indica si una cita corresponde a los lineamientos de huertos medicinales del MSP (2017)."""
    return "implementación de huertos medicinales" in (fuente.get("titulo") or "").casefold()


def _normalizar(texto):
    return " ".join((texto or "").split()).casefold()


def _clave_fuente(fuente):
    """Dos citas son la misma fuente si tienen el mismo enlace o, sin enlace, el mismo autor y título."""
    url = (fuente.get("url") or "").strip().rstrip("/").casefold()
    if url:
        return ("url", url)
    return ("texto", _normalizar(fuente.get("autor")), _normalizar(fuente.get("titulo")))


def _agrupar_fuentes(citas):
    """Une las citas repetidas en una sola fuente con la lista de lo que la cita, en orden alfabético.

    citas son pares (fuente, objeto que la cita); el objeto puede ser None.
    """
    grupos = {}
    for fuente, origen in citas:
        # Sin el punto final: la plantilla lo añade tras el autor y el título.
        grupo = grupos.setdefault(_clave_fuente(fuente), {
            "autor": (fuente.get("autor") or "").strip().rstrip("."),
            "titulo": (fuente.get("titulo") or "").strip().rstrip("."),
            "url": (fuente.get("url") or "").strip(),
            "citada_en": [],
        })
        if origen is not None and origen not in grupo["citada_en"]:
            grupo["citada_en"].append(origen)
    return sorted(grupos.values(), key=lambda f: (_normalizar(f["titulo"]), _normalizar(f["autor"])))


def fuentes_del_producto():
    """Fuentes de la información del producto por secciones y sin repetir (HU-021).

    Secciones: documento principal del MSP (2017) con las fichas y guías que lo citan;
    demás fuentes de las fichas y de las guías, cada una una vez con lo que la cita;
    fotos de las fichas con autor y licencia; fuentes del configurador del huerto;
    calendario lunar y mapa. Incluye las plantas retiradas, cuyas fichas siguen
    visibles en los huertos y el foro. Hace una consulta por modelo.
    """
    plantas = list(Planta.objects.order_by("nombre_comun", "pk"))
    guias = list(TipoActividad.objects.order_by("pk"))

    principal = {**DOCUMENTO_MSP, "fichas": [], "guias": [], "configurador": False}
    citas_fichas, citas_guias, citas_huerto = [], [], []
    for planta in plantas:
        for fuente in planta.fuentes or []:
            if not _es_documento_msp(fuente):
                citas_fichas.append((fuente, planta))
            elif planta not in principal["fichas"]:
                principal["fichas"].append(planta)
    for guia in guias:
        for fuente in guia.fuentes or []:
            if not _es_documento_msp(fuente):
                citas_guias.append((fuente, guia))
            elif guia not in principal["guias"]:
                principal["guias"].append(guia)
    for fuente in FUENTES_HUERTO:
        if _es_documento_msp(fuente):
            principal["configurador"] = True
        else:
            citas_huerto.append((fuente, None))

    calendario = [
        {"titulo": FUENTE_USNO if "usno" in url.casefold() else url, "url": url}
        for url in sorted(set(EventoLunar.objects.values_list("fuente", flat=True)))
    ]
    return {
        "principal": principal,
        "fuentes_fichas": _agrupar_fuentes(citas_fichas),
        "fotos": [planta for planta in plantas if planta.foto_url],
        "fuentes_guias": _agrupar_fuentes(citas_guias),
        "fuentes_huerto": _agrupar_fuentes(citas_huerto),
        "fuentes_calendario": calendario,
        "fuente_mapa": FUENTE_MAPA,
    }
