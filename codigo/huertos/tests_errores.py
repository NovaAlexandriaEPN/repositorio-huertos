"""Pruebas de D2: páginas de error 403, 404 y 500 sin detalles técnicos."""

from datetime import date
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_not_required
from django.http import Http404
from django.test import RequestFactory, TestCase, override_settings
from django.urls import path
from django.views.defaults import server_error

from cuentas.permisos import msp_requerido
from cuentas.pruebas import con_aceptaciones_vigentes

from .urls import urlpatterns as rutas_del_proyecto

DETALLE_SECRETO = "detalle interno de la vista"
SENALES_TECNICAS = ("Traceback", "DEBUG", "urls.py", "Page not found", "Server Error", DETALLE_SECRETO)


@msp_requerido
def vista_solo_msp(request):
    raise AssertionError("Un participante no debe llegar aquí.")


@login_not_required
def vista_objeto_ajeno(request):
    raise Http404(DETALLE_SECRETO)


@login_not_required
def vista_que_falla(request):
    raise RuntimeError(DETALLE_SECRETO)


# Rutas del proyecto más tres vistas que provocan cada error, solo para estas pruebas.
urlpatterns = rutas_del_proyecto + [
    path("prueba/solo-msp/", vista_solo_msp),
    path("prueba/objeto-ajeno/", vista_objeto_ajeno),
    path("prueba/falla/", vista_que_falla),
]


@override_settings(DEBUG=False, ROOT_URLCONF=__name__)
class PaginasDeErrorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = con_aceptaciones_vigentes(get_user_model().objects.create_user(
            username="lucia", password=None, nombre_completo="Lucía Prueba", fecha_nacimiento=date(2000, 1, 1),
        ))

    def comprobar_sin_detalles_tecnicos(self, respuesta):
        html = respuesta.content.decode()
        for senal in SENALES_TECNICAS:
            with self.subTest(senal=senal):
                self.assertNotIn(senal, html)
        self.assertIn("Volver al inicio", html)

    def test_403_sin_permiso(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get("/prueba/solo-msp/")
        self.assertEqual(respuesta.status_code, 403)
        self.assertTemplateUsed(respuesta, "403.html")
        self.assertContains(respuesta, "<title>Sin permiso · Huertos</title>", status_code=403)
        self.assertContains(respuesta, "No tienes permiso para ver esta página", status_code=403)
        # No repite el mensaje interno de msp_requerido.
        self.assertNotContains(respuesta, "Ministerio de Salud", status_code=403)
        self.comprobar_sin_detalles_tecnicos(respuesta)

    def test_404_con_sesion_muestra_el_menu(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get("/esta-ruta-no-existe/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertTemplateUsed(respuesta, "404.html")
        self.assertContains(respuesta, "No encontramos esta página", status_code=404)
        self.assertContains(respuesta, "Cerrar sesión", status_code=404)
        self.assertNotContains(respuesta, "esta-ruta-no-existe", status_code=404)
        self.comprobar_sin_detalles_tecnicos(respuesta)

    def test_404_sin_sesion(self):
        respuesta = self.client.get("/esta-ruta-no-existe/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertContains(respuesta, "<title>Página no encontrada · Huertos</title>", status_code=404)
        self.assertContains(respuesta, "Iniciar sesión", status_code=404)
        self.assertNotContains(respuesta, "Cerrar sesión", status_code=404)

    def test_404_de_un_objeto_no_revela_el_motivo(self):
        respuesta = self.client.get("/prueba/objeto-ajeno/")
        self.assertEqual(respuesta.status_code, 404)
        self.comprobar_sin_detalles_tecnicos(respuesta)

    def test_500_sin_detalles_tecnicos(self):
        self.client.raise_request_exception = False
        respuesta = self.client.get("/prueba/falla/")
        self.assertEqual(respuesta.status_code, 500)
        self.assertTemplateUsed(respuesta, "500.html")
        self.assertContains(respuesta, "Algo salió mal", status_code=500)
        self.comprobar_sin_detalles_tecnicos(respuesta)


class Pagina500SinBaseDeDatosTests(TestCase):
    def test_no_hace_consultas_ni_usa_el_menu(self):
        # server_error es la vista que Django usa con DEBUG desactivado.
        with self.assertNumQueries(0):
            respuesta = server_error(RequestFactory().get("/"))
        html = respuesta.content.decode()
        self.assertEqual(respuesta.status_code, 500)
        self.assertIn("<title>Algo salió mal · Huertos</title>", html)
        self.assertIn("css/estilos.css", html)
        self.assertNotIn("barra-lateral", html)
        self.assertNotIn("csrfmiddlewaretoken", html)


class TextoDeLasPaginasTests(TestCase):
    def test_solo_caracteres_estandar(self):
        for nombre in ("403.html", "404.html", "500.html"):
            texto = (Path(settings.BASE_DIR) / "templates" / nombre).read_text(encoding="utf-8")
            for caracter in ("\u2014", "\u2013", "\u2026", "\u00d7"):
                with self.subTest(plantilla=nombre, caracter=caracter):
                    self.assertNotIn(caracter, texto)
