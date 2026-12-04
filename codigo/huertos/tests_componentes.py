"""Pruebas de D1: marca, menú por perfil, componentes genéricos y paleta de estados."""

import re
from datetime import date
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models.fields.files import ImageFieldFile
from django.forms import CharField, Form, HiddenInput, Textarea
from django.template.loader import render_to_string
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.urls import resolve


def _renderizar(plantilla, contexto=None, ruta="/"):
    peticion = RequestFactory().get(ruta)
    return render_to_string(plantilla, contexto or {}, request=peticion)


class FormularioMotivo(Form):
    configuracion_vista = CharField(widget=HiddenInput)
    motivo = CharField(label="Motivo", widget=Textarea, help_text="Explica la decisión.")


class ConfirmacionTests(SimpleTestCase):
    def contexto(self, **extra):
        return {
            "accion": "/supervision/huertos/7/revisar/",
            "boton": "Confirmar rechazo",
            "volver_url": "/supervision/huertos/7/",
            **extra,
        }

    def test_muestra_resumen_avisos_y_botones(self):
        html = _renderizar("componentes/confirmacion.html", self.contexto(
            resumen=[("Huerto", "Barrio La Paz"), ("Decisión", "Rechazar")],
            avisos=["El responsable verá el motivo."],
        ))
        self.assertIn('action="/supervision/huertos/7/revisar/"', html)
        self.assertIn("csrfmiddlewaretoken", html)
        self.assertIn("<dt>Huerto</dt><dd>Barrio La Paz</dd>", html)
        self.assertIn("El responsable verá el motivo.", html)
        self.assertIn("Confirmar rechazo", html)
        self.assertIn('href="/supervision/huertos/7/">Volver sin cambios</a>', html)
        self.assertNotIn("boton-acento", html)

    def test_accion_destructiva_usa_boton_de_acento(self):
        html = _renderizar("componentes/confirmacion.html", self.contexto(destructiva=True, volver_texto="Cancelar"))
        self.assertIn('class="boton-acento"', html)
        self.assertIn(">Cancelar</a>", html)

    def test_formulario_conserva_lo_escrito_y_muestra_errores(self):
        formulario = FormularioMotivo(data={"configuracion_vista": "2026-12-03T10:00", "motivo": ""})
        formulario.is_valid()
        html = _renderizar("componentes/confirmacion.html", self.contexto(form=formulario))
        self.assertIn('type="hidden" name="configuracion_vista" value="2026-12-03T10:00"', html)
        self.assertIn("Revisa estos datos", html)
        self.assertIn('id="id_motivo_helptext"', html)
        self.assertIn('class="error-campo"', html)

    def test_escapa_el_contenido_del_resumen(self):
        html = _renderizar("componentes/confirmacion.html", self.contexto(resumen=[("Nota", "<b>x</b>")]))
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", html)


class PaginacionTests(SimpleTestCase):
    def pagina(self, numero, total=45):
        return Paginator(list(range(total)), 20).get_page(numero)

    def test_una_sola_pagina_no_muestra_nada(self):
        html = _renderizar("componentes/paginacion.html", {"page_obj": self.pagina(1, total=12)})
        self.assertEqual(html.strip(), "")

    def test_conserva_los_filtros_al_cambiar_de_pagina(self):
        html = _renderizar(
            "componentes/paginacion.html",
            {"page_obj": self.pagina(2), "nombre": "huertos"},
            ruta="/supervision/?provincia=pichincha&estado=pendiente&page=2",
        )
        self.assertIn('href="?provincia=pichincha&amp;estado=pendiente&amp;page=1"', html)
        self.assertIn('href="?provincia=pichincha&amp;estado=pendiente&amp;page=3"', html)
        self.assertIn("Página 2 de 3", html)
        self.assertIn("21 a 40 de 45 huertos", html)
        self.assertIn('aria-label="Paginación de huertos"', html)

    def test_extremos_sin_enlace_anterior_o_siguiente(self):
        primera = _renderizar("componentes/paginacion.html", {"page_obj": self.pagina(1)})
        ultima = _renderizar("componentes/paginacion.html", {"page_obj": self.pagina(3)})
        self.assertNotIn('rel="prev"', primera)
        self.assertIn('rel="next"', primera)
        self.assertIn('rel="prev"', ultima)
        self.assertNotIn('rel="next"', ultima)


class ImagenTests(SimpleTestCase):
    def test_sin_imagen_no_muestra_nada(self):
        self.assertEqual(_renderizar("componentes/imagen.html", {"descripcion": "Foto"}).strip(), "")

    def test_descripcion_como_texto_alternativo(self):
        html = _renderizar("componentes/imagen.html", {"url": "/media/foro/a.jpg", "descripcion": "Hojas de ruda"})
        self.assertIn('src="/media/foro/a.jpg"', html)
        self.assertIn('alt="Hojas de ruda"', html)
        self.assertNotIn("<figcaption>", html)

    def test_pie_de_foto_sin_leer_dos_veces(self):
        html = _renderizar("componentes/imagen.html", {
            "url": "/media/a.jpg", "descripcion": "Riego del bancal", "mostrar_descripcion": True,
            "credito": "Foto: equipo, CC BY 4.0",
        })
        self.assertIn('alt=""', html)
        self.assertIn("Riego del bancal", html)
        self.assertIn("Foto: equipo, CC BY 4.0", html)

    def test_campo_de_imagen_del_modelo(self):
        campo = ImageFieldFile(instance=None, field=_CampoFalso(), name="actividades/2026/12/abc.jpg")
        html = _renderizar("componentes/imagen.html", {"imagen": campo, "descripcion": "Siembra"})
        self.assertIn(f'src="{settings.MEDIA_URL}actividades/2026/12/abc.jpg"', html)


class _CampoFalso:
    """Lo mínimo que ImageFieldFile necesita para armar la URL sin un modelo."""

    def __init__(self):
        from django.core.files.storage import default_storage
        self.storage = default_storage


class EtiquetaEstadoTests(SimpleTestCase):
    def test_muestra_texto_y_clase_del_estado(self):
        html = _renderizar("componentes/etiqueta_estado.html", {"estado": "validado", "texto": "Validado por el MSP"})
        self.assertIn("estado-validado", html)
        self.assertIn(">Validado por el MSP</span>", html)

    def test_sin_texto_usa_la_clave(self):
        html = _renderizar("componentes/etiqueta_estado.html", {"estado": "pendiente"})
        self.assertIn(">Pendiente</span>", html)


def _luminancia(color):
    canales = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lineales = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * lineales[0] + 0.7152 * lineales[1] + 0.0722 * lineales[2]


def _contraste(a, b):
    claro, oscuro = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (claro + 0.05) / (oscuro + 0.05)


class PaletaEstadosTests(SimpleTestCase):
    ESTADOS = ("pendiente", "validado", "rechazado", "planeada", "sembrada", "creciendo",
               "cosechada", "secando", "empacada", "oculto")

    def test_cada_estado_tiene_contraste_suficiente(self):
        css = (Path(settings.BASE_DIR) / "static" / "css" / "estilos.css").read_text(encoding="utf-8")
        for estado in self.ESTADOS:
            with self.subTest(estado=estado):
                texto = re.search(rf"--estado-{estado}: (#[0-9a-f]{{6}});", css).group(1)
                fondo = re.search(rf"--estado-{estado}-fondo: (#[0-9a-f]{{6}});", css).group(1)
                self.assertGreaterEqual(_contraste(texto, fondo), 4.5)
                self.assertGreaterEqual(_contraste(texto, "#f7f5ef"), 4.5)
                self.assertIn(f".estado-{estado}", css)


class MarcaYMenuTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="ana", password=None, nombre_completo="Ana Prueba", fecha_nacimiento=date(2000, 1, 1),
        )

    def opciones(self, html):
        return re.findall(r'class="opcion-menu[^"]*"[^>]*>.*?<span>([^<]+)</span>', html)

    def renderizar_pagina(self, plantilla="base.html", contexto=None, es_msp=False, ruta="/catalogo/plantas/"):
        # Se renderiza la plantilla directamente, con la ruta resuelta para marcar la opción activa,
        # para que estas pruebas no dependan de los middleware de sesión ni de aceptaciones (J4).
        # es_msp lo crea B1; aquí se fija en el objeto para probar las dos ramas del menú.
        self.usuario.es_msp = es_msp
        peticion = RequestFactory().get(ruta)
        peticion.user = self.usuario
        peticion.resolver_match = resolve(ruta)
        return render_to_string(plantilla, {"user": self.usuario, **(contexto or {})}, request=peticion)

    def test_marca_favicon_y_titulo(self):
        html = self.renderizar_pagina("catalogo/lista_plantas.html", {"plantas": [], "total": 0})
        self.assertIn('<use href="#i-hoja"/></svg>Huertos</span>', html)
        self.assertIn("img/marca/favicon.svg", html)
        self.assertIn("<title>Catálogo de plantas · Huertos</title>", html)
        self.assertNotIn(">Huerto</span>", html)

    def test_pantalla_de_acceso_con_el_nombre(self):
        html = self.client.get("/cuentas/login/").content.decode()
        self.assertEqual(html.count("</svg>Huertos</span>"), 2)

    # Las pruebas del menú no comparan la lista completa de opciones: cada dueño de una
    # función agrega su enlace en base.html (mapa, foro, rankings, panel...) sin tocar este archivo.
    # Solo comprueban lo que define D1: qué opciones de V1 ve cada perfil y cuáles nunca ve el MSP.
    OPCIONES_DE_COMUNIDAD = ("Mi huerto", "Plantas del huerto", "Materiales", "Mi comunidad", "Historial")
    OPCIONES_DE_CONSULTA = ("Catálogo", "Guías", "Calendario")

    def test_menu_del_participante(self):
        html = self.renderizar_pagina()
        opciones = self.opciones(html)
        for opcion in self.OPCIONES_DE_COMUNIDAD + self.OPCIONES_DE_CONSULTA:
            with self.subTest(opcion=opcion):
                self.assertIn(opcion, opciones)
        self.assertIn(">Mi espacio</p>", html)
        self.assertNotIn(">Supervisión</p>", html)
        self.assertIn('aria-current="page"><svg class="icono" aria-hidden="true"><use href="#i-hoja"/></svg>'
                      '<span>Catálogo</span>', html)

    def test_menu_del_msp_sin_opciones_de_comunidad(self):
        html = self.renderizar_pagina(es_msp=True)
        opciones = self.opciones(html)
        for opcion in self.OPCIONES_DE_COMUNIDAD:
            with self.subTest(opcion=opcion):
                self.assertNotIn(opcion, opciones)
        for opcion in self.OPCIONES_DE_CONSULTA:
            with self.subTest(opcion=opcion):
                self.assertIn(opcion, opciones)
        self.assertIn(">Supervisión</p>", html)
        self.assertNotIn(">Mi espacio</p>", html)

    def test_ninguna_opcion_se_repite_en_el_menu(self):
        for es_msp in (False, True):
            with self.subTest(es_msp=es_msp):
                opciones = self.opciones(self.renderizar_pagina(es_msp=es_msp))
                self.assertEqual(len(opciones), len(set(opciones)), opciones)


class ArchivosDeMarcaTests(SimpleTestCase):
    def test_existen_los_svg_de_la_marca(self):
        carpeta = Path(settings.BASE_DIR) / "static" / "img" / "marca"
        for nombre in ("isotipo.svg", "logotipo.svg", "favicon.svg"):
            with self.subTest(nombre=nombre):
                contenido = (carpeta / nombre).read_text(encoding="utf-8")
                self.assertTrue(contenido.lstrip().startswith("<svg"))
