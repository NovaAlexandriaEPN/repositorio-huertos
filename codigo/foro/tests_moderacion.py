"""Pruebas de moderación del foro (B4): reportes, ocultar, restaurar y descartar."""

import time
from datetime import date

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.urls import reverse

from catalogo.models import Planta
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import moderacion, servicios
from .models import Moderacion, Reporte, Respuesta


def _crear_usuario(username: str, es_msp: bool = False) -> Usuario:
    usuario = con_aceptaciones_vigentes(
        Usuario.objects.create_user(
            username=username,
            nombre_completo=f"{username.title()} Prueba",
            fecha_nacimiento=date(2000, 1, 1),
        )
    )
    if es_msp:
        Usuario.objects.filter(pk=usuario.pk).update(es_msp=True)
        usuario.refresh_from_db()
    return usuario


class ModeracionForoTests(TestCase):
    def setUp(self):
        self.autor = _crear_usuario("autor_foro")
        self.otro = _crear_usuario("otro_foro")
        self.msp = _crear_usuario("msp_foro", es_msp=True)
        self.planta = Planta.objects.create(
            codigo="manzanilla-mod",
            nombre_comun="Manzanilla",
        )
        self.tema = servicios.crear_tema(
            self.autor,
            titulo="Consulta sobre riego de manzanilla",
            texto="Cada cuánto recomiendan regar la manzanilla en maceta.",
            planta=self.planta,
        )
        self.respuesta = servicios.responder(
            self.otro,
            self.tema.pk,
            texto="Dos veces por semana sin encharcar.",
        )
        self.automatica = Respuesta.objects.get(tema=self.tema, automatica=True)

    def test_reportar_tema_respuesta_y_automatica(self):
        self.client.force_login(self.otro)

        resp_tema = self.client.post(
            reverse("foro:reportar", args=["tema", self.tema.pk]),
            {"motivo": Reporte.Motivo.SPAM, "detalle": ""},
        )
        self.assertRedirects(resp_tema, reverse("foro:tema", args=[self.tema.pk]))
        self.assertTrue(Reporte.objects.filter(cuenta=self.otro, tema=self.tema).exists())

        resp_auto = self.client.post(
            reverse("foro:reportar", args=["respuesta", self.automatica.pk]),
            {"motivo": Reporte.Motivo.OTRO, "detalle": "Dato desactualizado en ficha."},
        )
        self.assertRedirects(
            resp_auto,
            reverse("foro:tema", args=[self.tema.pk]) + f"#respuesta-{self.automatica.pk}",
        )
        self.assertTrue(Reporte.objects.filter(cuenta=self.otro, respuesta=self.automatica).exists())

        self.client.force_login(self.autor)
        resp_resp = self.client.post(
            reverse("foro:reportar", args=["respuesta", self.respuesta.pk]),
            {"motivo": Reporte.Motivo.OFENSIVO, "detalle": ""},
        )
        self.assertRedirects(
            resp_resp,
            reverse("foro:tema", args=[self.tema.pk]) + f"#respuesta-{self.respuesta.pk}",
        )
        self.assertTrue(Reporte.objects.filter(cuenta=self.autor, respuesta=self.respuesta).exists())

    def test_reporte_duplicado_y_motivo_otro_sin_detalle(self):
        self.client.force_login(self.otro)
        url = reverse("foro:reportar", args=["tema", self.tema.pk])

        sin_detalle = self.client.post(url, {"motivo": Reporte.Motivo.OTRO, "detalle": "   "})
        self.assertEqual(sin_detalle.status_code, 400)
        self.assertContains(sin_detalle, "Explica brevemente el motivo del reporte.", status_code=400)
        self.assertEqual(Reporte.objects.count(), 0)

        primero = self.client.post(url, {"motivo": Reporte.Motivo.SPAM, "detalle": ""})
        self.assertEqual(primero.status_code, 302)

        duplicado = self.client.post(url, {"motivo": Reporte.Motivo.OFENSIVO, "detalle": ""})
        self.assertEqual(duplicado.status_code, 400)
        self.assertContains(duplicado, "Ya reportaste esta publicación.", status_code=400)
        self.assertEqual(Reporte.objects.count(), 1)

    def test_no_se_puede_reportar_publicacion_oculta(self):
        moderacion.ocultar_publicacion(self.msp, "tema", self.tema.pk, "Contenido no permitido.")
        with self.assertRaises(ValidationError):
            moderacion.reportar(self.otro, "tema", self.tema.pk, Reporte.Motivo.SPAM)
        with self.assertRaises(ValidationError):
            moderacion.reportar(self.otro, "respuesta", self.respuesta.pk, Reporte.Motivo.SPAM)

        self.client.force_login(self.otro)
        resp = self.client.get(reverse("foro:reportar", args=["tema", self.tema.pk]))
        self.assertRedirects(resp, reverse("foro:tema", args=[self.tema.pk]))

    def test_pantalla_reportes_solo_msp_y_agrupada(self):
        moderacion.reportar(self.autor, "respuesta", self.respuesta.pk, Reporte.Motivo.SPAM)
        moderacion.reportar(self.otro, "respuesta", self.respuesta.pk, Reporte.Motivo.OFENSIVO)

        self.client.force_login(self.autor)
        prohibido = self.client.get(reverse("foro:reportes"))
        self.assertEqual(prohibido.status_code, 403)

        self.client.force_login(self.msp)
        ok = self.client.get(reverse("foro:reportes"))
        self.assertEqual(ok.status_code, 200)
        self.assertContains(ok, "Reportes del foro")
        self.assertContains(ok, "2 reportes pendientes")
        self.assertContains(ok, self.tema.titulo)

    def test_ocultar_con_confirmacion_atiende_reportes_y_aplica_visibilidad(self):
        moderacion.reportar(self.otro, "tema", self.tema.pk, Reporte.Motivo.FALSA_PELIGROSA)

        self.client.force_login(self.autor)
        self.assertEqual(
            self.client.get(reverse("foro:ocultar", args=["tema", self.tema.pk])).status_code,
            403,
        )

        self.client.force_login(self.msp)
        url_ocultar = reverse("foro:ocultar", args=["tema", self.tema.pk])
        confirm = self.client.get(url_ocultar)
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, "Confirmar ocultamiento")

        sin_motivo = self.client.post(url_ocultar, {"motivo": "   "})
        self.assertEqual(sin_motivo.status_code, 400)
        self.tema.refresh_from_db()
        self.assertFalse(self.tema.oculto)

        ok = self.client.post(url_ocultar + "?origen=reportes", {"motivo": "Dosis peligrosa sin respaldo."})
        self.assertRedirects(ok, reverse("foro:reportes"))

        self.tema.refresh_from_db()
        self.assertTrue(self.tema.oculto)
        self.assertEqual(self.tema.ocultado_por, self.msp)
        self.assertEqual(self.tema.motivo_ocultamiento, "Dosis peligrosa sin respaldo.")

        reporte = Reporte.objects.get(tema=self.tema)
        self.assertEqual(reporte.estado, Reporte.Estado.ATENDIDO)
        self.assertEqual(reporte.resuelto_por, self.msp)
        self.assertIsNotNone(reporte.resuelto_en)

        self.assertEqual(
            Moderacion.objects.filter(tema=self.tema, accion=Moderacion.Accion.OCULTAR).count(),
            1,
        )

        # Otro usuario no ve contenido ni motivo; el autor ve el motivo; el MSP ve todo y puede restaurar.
        self.client.force_login(self.otro)
        vista_otro = self.client.get(reverse("foro:tema", args=[self.tema.pk]))
        self.assertNotContains(vista_otro, self.tema.texto)
        self.assertNotContains(vista_otro, "Dosis peligrosa sin respaldo.")
        self.assertNotContains(vista_otro, self.respuesta.texto)

        self.client.force_login(self.autor)
        vista_autor = self.client.get(reverse("foro:tema", args=[self.tema.pk]))
        self.assertNotContains(vista_autor, self.tema.texto)
        self.assertContains(vista_autor, "Dosis peligrosa sin respaldo.")

        self.client.force_login(self.msp)
        vista_msp = self.client.get(reverse("foro:tema", args=[self.tema.pk]))
        self.assertContains(vista_msp, self.tema.texto)
        self.assertContains(vista_msp, "Dosis peligrosa sin respaldo.")
        self.assertContains(vista_msp, "Restaurar")

    def test_ocultar_sin_reportes_y_restaurar_conserva_historial_completo(self):
        self.client.force_login(self.msp)
        url_ocultar = reverse("foro:ocultar", args=["respuesta", self.respuesta.pk])
        url_restaurar = reverse("foro:restaurar", args=["respuesta", self.respuesta.pk])

        self.assertEqual(self.client.post(url_ocultar, {"motivo": "Primer ocultamiento."}).status_code, 302)
        time.sleep(0.01)
        self.assertEqual(self.client.post(url_restaurar, {"motivo": ""}).status_code, 400)
        self.assertEqual(self.client.post(url_restaurar, {"motivo": "Revisado y corregido."}).status_code, 302)
        time.sleep(0.01)
        self.assertEqual(self.client.post(url_ocultar, {"motivo": "Segundo ocultamiento."}).status_code, 302)
        time.sleep(0.01)
        self.assertEqual(self.client.post(url_restaurar, {"motivo": "Segunda restauración."}).status_code, 302)

        self.respuesta.refresh_from_db()
        self.assertFalse(self.respuesta.oculto)
        self.assertEqual(self.respuesta.motivo_restauracion, "Segunda restauración.")
        historial = list(
            Moderacion.objects.filter(respuesta=self.respuesta).values_list("accion", "motivo")
        )
        self.assertEqual(
            historial,
            [
                (Moderacion.Accion.OCULTAR, "Primer ocultamiento."),
                (Moderacion.Accion.RESTAURAR, "Revisado y corregido."),
                (Moderacion.Accion.OCULTAR, "Segundo ocultamiento."),
                (Moderacion.Accion.RESTAURAR, "Segunda restauración."),
            ],
        )

    def test_descartar_reportes_sin_ocultar_y_solo_msp(self):
        moderacion.reportar(self.otro, "tema", self.tema.pk, Reporte.Motivo.SPAM)

        self.client.force_login(self.autor)
        url = reverse("foro:descartar_reportes", args=["tema", self.tema.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        with self.assertRaises(PermissionDenied):
            moderacion.descartar_reportes(self.autor, "tema", self.tema.pk)

        self.client.force_login(self.msp)
        confirm = self.client.get(url)
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, "Confirmar descarte")

        ok = self.client.post(url)
        self.assertRedirects(ok, reverse("foro:reportes"))

        self.tema.refresh_from_db()
        self.assertFalse(self.tema.oculto)
        reporte = Reporte.objects.get(tema=self.tema)
        self.assertEqual(reporte.estado, Reporte.Estado.DESCARTADO)
        self.assertEqual(reporte.resuelto_por, self.msp)
        self.assertEqual(moderacion.listar_reportes_pendientes(self.msp), [])

    def test_menu_msp_muestra_reportes_del_foro(self):
        self.client.force_login(self.msp)
        resp = self.client.get(reverse("foro:lista"))
        self.assertContains(resp, "Reportes del foro")
        self.assertContains(resp, reverse("foro:reportes"))
