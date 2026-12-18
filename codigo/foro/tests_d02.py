"""D-02 (CP-18, pasos 12 y 13): el MSP ve autor, fecha y motivo de cada ocultamiento y restauración."""

from datetime import date

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import moderacion, servicios


def _crear_usuario(username, nombre, es_msp=False):
    usuario = con_aceptaciones_vigentes(
        Usuario.objects.create_user(username=username, nombre_completo=nombre, fecha_nacimiento=date(2000, 1, 1))
    )
    if es_msp:
        Usuario.objects.filter(pk=usuario.pk).update(es_msp=True)
        usuario.refresh_from_db()
    return usuario


class HistorialModeracionVisibleTests(TestCase):
    def setUp(self):
        self.autora = _crear_usuario("autora_d02", "Autora Prueba")
        self.otra = _crear_usuario("otra_d02", "Otra Prueba")
        self.msp = _crear_usuario("msp_d02", "Supervisora Prueba", es_msp=True)
        self.msp2 = _crear_usuario("msp2_d02", "Segunda Supervisora", es_msp=True)
        self.tema = servicios.crear_tema(self.autora, titulo="Tema moderado", texto="Texto del tema moderado.")
        self.url = reverse("foro:tema", args=[self.tema.pk])

    def test_msp_ve_quien_oculto_y_quien_restauro_con_fecha_y_motivo(self):
        moderacion.ocultar_publicacion(self.msp, "tema", self.tema.pk, "Contenido fuera de tema")
        self.client.force_login(self.msp)
        oculto = self.client.get(self.url)
        self.assertContains(oculto, "Historial de moderación")
        self.assertContains(oculto, "Ocultada por Supervisora Prueba el")
        self.assertContains(oculto, "Motivo: Contenido fuera de tema")

        moderacion.restaurar_publicacion(self.msp2, "tema", self.tema.pk, "Revisado: era pertinente")
        restaurado = self.client.get(self.url)
        # Tras restaurar, el tema se ve normal y conserva todo el historial con su autor y fecha.
        self.assertContains(restaurado, "Ocultada por Supervisora Prueba el")
        self.assertContains(restaurado, "Restaurada por Segunda Supervisora el")
        self.assertContains(restaurado, "Motivo: Revisado: era pertinente")

    def test_historial_de_una_respuesta_oculta_varias_veces(self):
        respuesta = servicios.responder(self.otra, self.tema.pk, texto="Respuesta moderada dos veces.")
        moderacion.ocultar_publicacion(self.msp, "respuesta", respuesta.pk, "Primera revisión")
        moderacion.restaurar_publicacion(self.msp, "respuesta", respuesta.pk, "Se aclaró")
        moderacion.ocultar_publicacion(self.msp2, "respuesta", respuesta.pk, "Segunda revisión")
        self.client.force_login(self.msp)
        pagina = self.client.get(self.url).content.decode()
        motivos = ("Motivo: Primera revisión", "Motivo: Se aclaró", "Motivo: Segunda revisión")
        orden = [pagina.index(texto) for texto in motivos]
        self.assertEqual(orden, sorted(orden))
        self.assertIn("Ocultada por Segunda Supervisora el", pagina)

    def test_quien_no_es_msp_no_ve_el_historial(self):
        moderacion.ocultar_publicacion(self.msp, "tema", self.tema.pk, "Motivo interno")
        moderacion.restaurar_publicacion(self.msp, "tema", self.tema.pk, "Restaurado")
        for usuario in (self.autora, self.otra):
            self.client.force_login(usuario)
            pagina = self.client.get(self.url)
            self.assertNotContains(pagina, "Historial de moderación")
            self.assertNotContains(pagina, "Supervisora Prueba")

    def test_consultas_constantes_para_el_msp(self):
        def consultas():
            self.client.force_login(self.msp)
            with CaptureQueriesContext(connection) as ctx:
                self.client.get(self.url)
            return len(ctx.captured_queries)

        def respuesta_moderada(i):
            respuesta = servicios.responder(self.otra, self.tema.pk, texto=f"Respuesta {i} moderada.")
            moderacion.ocultar_publicacion(self.msp, "respuesta", respuesta.pk, f"Motivo {i}")
            moderacion.restaurar_publicacion(self.msp2, "respuesta", respuesta.pk, f"Vuelta {i}")

        respuesta_moderada(0)
        pocas = consultas()
        for i in range(1, 6):
            respuesta_moderada(i)
        self.assertEqual(consultas(), pocas)
