"""Pruebas del foro (M1): modelos, temas, respuestas, imágenes y reglas de lo oculto."""

import shutil
import tempfile
from datetime import date, timedelta
from io import BytesIO

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from PIL import Image

from catalogo.models import Planta
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import servicios
from .models import Moderacion, Reporte, Respuesta, Tema


def crear_msp(username):
    msp = crear_usuario(username)
    Usuario.objects.filter(pk=msp.pk).update(es_msp=True)
    msp.refresh_from_db()
    return msp


def crear_usuario(username):
    return con_aceptaciones_vigentes(Usuario.objects.create_user(
        username=username, nombre_completo=username, fecha_nacimiento=date(2000, 1, 1)))


class ModelosForoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.autora = crear_usuario("autora_foro")
        cls.otra = crear_usuario("otra_foro")
        cls.msp = crear_msp("msp_foro")
        cls.planta = Planta.objects.create(codigo="menta_foro", nombre_comun="Menta del foro")
        cls.tema = Tema.objects.create(autor=cls.autora, titulo="Cuidado de la menta", texto="¿Cada cuánto riegan?")

    def assert_rechaza(self, crear):
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear()

    # --- Tema ---------------------------------------------------------------

    def test_tema_valido_con_planta_opcional(self):
        tema = Tema.objects.create(autor=self.autora, titulo="Siembra", texto="Texto suficiente", planta=self.planta)
        self.assertEqual(tema.planta, self.planta)
        self.assertFalse(tema.oculto)
        self.assertEqual(str(tema), "Siembra")

    def test_tema_exige_autor_titulo_y_texto(self):
        self.assert_rechaza(lambda: Tema.objects.create(titulo="Sin autor", texto="Texto suficiente"))
        self.assert_rechaza(lambda: Tema.objects.create(autor=self.autora, titulo="", texto="Texto suficiente"))
        self.assert_rechaza(lambda: Tema.objects.create(autor=self.autora, titulo="Sin texto", texto=""))

    def test_imagen_y_descripcion_van_juntas(self):
        self.assert_rechaza(lambda: Tema.objects.create(
            autor=self.autora, titulo="Foto", texto="Texto suficiente", imagen="foro/2026/12/a.jpg"))
        self.assert_rechaza(lambda: Tema.objects.create(
            autor=self.autora, titulo="Foto", texto="Texto suficiente", descripcion_imagen="Hojas de menta"))
        Tema.objects.create(autor=self.autora, titulo="Foto", texto="Texto suficiente",
                            imagen="foro/2026/12/a.jpg", descripcion_imagen="Hojas de menta")

    def test_ocultar_guarda_motivo_autor_y_fecha_juntos(self):
        ahora = timezone.now()
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(oculto=True))
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_ocultamiento="Dosis peligrosa", ocultado_por=self.msp))
        Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_ocultamiento="Dosis peligrosa", ocultado_por=self.msp, ocultado_en=ahora)

    def test_restaurar_conserva_el_ocultamiento_y_guarda_el_suyo(self):
        ocultado = timezone.now() - timedelta(hours=1)
        Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_ocultamiento="Dosis peligrosa", ocultado_por=self.msp, ocultado_en=ocultado)
        otra_msp = crear_usuario("otra_msp_modelo")
        # La restauración exige su propio motivo, autor y fecha.
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(
            oculto=False, motivo_restauracion="Se corrigió la dosis"))
        Tema.objects.filter(pk=self.tema.pk).update(
            oculto=False, motivo_restauracion="Se corrigió la dosis", restaurado_por=otra_msp,
            restaurado_en=timezone.now())
        self.tema.refresh_from_db()
        self.assertEqual((self.tema.motivo_ocultamiento, self.tema.ocultado_por, self.tema.ocultado_en),
                         ("Dosis peligrosa", self.msp, ocultado))
        self.assertEqual((self.tema.motivo_restauracion, self.tema.restaurado_por), ("Se corrigió la dosis", otra_msp))

    def test_solo_se_restaura_lo_ocultado(self):
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(
            motivo_restauracion="Sin ocultar antes", restaurado_por=self.msp, restaurado_en=timezone.now()))

    def test_volver_a_ocultar_tras_restaurar(self):
        antes = timezone.now() - timedelta(hours=2)
        Tema.objects.filter(pk=self.tema.pk).update(
            motivo_ocultamiento="Primero", ocultado_por=self.msp, ocultado_en=antes,
            motivo_restauracion="Corregido", restaurado_por=self.msp, restaurado_en=antes + timedelta(hours=1))
        # Una restauración posterior al ocultamiento no puede dejar el tema oculto.
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(oculto=True))
        otra_msp = crear_usuario("msp_segundo_ocultamiento")
        Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_ocultamiento="Otra vez", ocultado_por=otra_msp, ocultado_en=timezone.now())
        self.tema.refresh_from_db()
        self.assertEqual((self.tema.motivo_ocultamiento, self.tema.ocultado_por), ("Otra vez", otra_msp))

    def test_no_se_restaura_antes_de_ocultar(self):
        ahora = timezone.now()
        Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_ocultamiento="Dosis", ocultado_por=self.msp, ocultado_en=ahora)
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(
            oculto=False, motivo_restauracion="Corregido", restaurado_por=self.msp,
            restaurado_en=ahora - timedelta(days=1)))

    def test_ocultar_y_restaurar_registran_cada_ciclo(self):
        otra_msp = crear_msp("msp_historial")
        self.tema.ocultar(self.msp, "Primero")
        self.tema.restaurar(self.msp, "R1")
        self.tema.ocultar(otra_msp, "Segundo")
        self.tema.restaurar(otra_msp, "R2")
        historial = [(m.accion, m.motivo, m.autor) for m in self.tema.moderaciones.all()]
        self.assertEqual(historial, [("ocultar", "Primero", self.msp), ("restaurar", "R1", self.msp),
                                     ("ocultar", "Segundo", otra_msp), ("restaurar", "R2", otra_msp)])
        self.tema.refresh_from_db()
        self.assertFalse(self.tema.oculto)

    def test_estado_y_historial_coinciden(self):
        respuesta = Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Ok")
        respuesta.ocultar(self.msp, "  Datos personales  ")
        respuesta.refresh_from_db()
        fila = respuesta.moderaciones.get()
        self.assertEqual((respuesta.motivo_ocultamiento, respuesta.ocultado_por, respuesta.ocultado_en),
                         (fila.motivo, fila.autor, fila.fecha))
        self.assertEqual(fila.motivo, "Datos personales")

    def test_volver_a_ocultar_actualiza_autor_y_motivo(self):
        otra_msp = crear_msp("msp_reocultar")
        self.tema.ocultar(self.msp, "Primero")
        self.tema.restaurar(self.msp, "Corregido")
        self.tema.ocultar(otra_msp, "Otra vez")
        self.tema.refresh_from_db()
        self.assertEqual((self.tema.oculto, self.tema.motivo_ocultamiento, self.tema.ocultado_por),
                         (True, "Otra vez", otra_msp))
        self.assertEqual((self.tema.motivo_restauracion, self.tema.restaurado_por), ("Corregido", self.msp))

    def test_solo_el_msp_modera(self):
        with self.assertRaises(PermissionDenied):
            self.tema.ocultar(self.otra, "No soy MSP")
        self.tema.ocultar(self.msp, "Dosis")
        with self.assertRaises(PermissionDenied):
            self.tema.restaurar(self.autora, "Tampoco")
        Usuario.objects.filter(pk=self.msp.pk).update(is_active=False)
        self.msp.refresh_from_db()
        with self.assertRaises(PermissionDenied):
            self.tema.restaurar(self.msp, "Cuenta desactivada")
        self.tema.refresh_from_db()
        self.assertTrue(self.tema.oculto)
        self.assertEqual(self.tema.moderaciones.count(), 1)

    def test_moderacion_que_no_procede(self):
        casos = [
            ("motivo vacío", lambda: self.tema.ocultar(self.msp, "   ")),
            ("restaurar lo visible", lambda: self.tema.restaurar(self.msp, "Sin ocultar")),
        ]
        for nombre, accion in casos:
            with self.subTest(nombre), self.assertRaises(ValidationError):
                accion()
        self.tema.ocultar(self.msp, "Dosis")
        with self.assertRaises(ValidationError):
            self.tema.ocultar(self.msp, "Otra vez")
        with self.assertRaises(ValidationError):
            self.tema.restaurar(self.msp, "")
        self.assertEqual(self.tema.moderaciones.count(), 1)

    def test_historial_exige_objetivo_accion_y_motivo(self):
        respuesta = Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Ok")
        self.assert_rechaza(lambda: Moderacion.objects.create(accion="ocultar", motivo="Sin objetivo", autor=self.msp))
        self.assert_rechaza(lambda: Moderacion.objects.create(
            tema=self.tema, respuesta=respuesta, accion="ocultar", motivo="Dos objetivos", autor=self.msp))
        self.assert_rechaza(lambda: Moderacion.objects.create(
            tema=self.tema, accion="borrar", motivo="Acción inválida", autor=self.msp))
        self.assert_rechaza(lambda: Moderacion.objects.create(
            tema=self.tema, accion="ocultar", motivo="", autor=self.msp))
        moderacion = Moderacion.objects.create(respuesta=respuesta, accion="ocultar", motivo="Spam", autor=self.msp)
        self.assertEqual(moderacion.publicacion, respuesta)
        self.assertTrue(str(moderacion).startswith("Ocultar"))
        with self.assertRaises(ProtectedError):
            respuesta.delete()

    def test_autor_protegido(self):
        with self.assertRaises(ProtectedError):
            self.autora.delete()

    # --- Respuesta ----------------------------------------------------------

    def test_respuesta_de_una_cuenta(self):
        respuesta = Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Ok")
        self.assertFalse(respuesta.automatica)
        self.assert_rechaza(lambda: Respuesta.objects.create(tema=self.tema, autor=self.otra, texto=""))
        self.assert_rechaza(lambda: Respuesta.objects.create(tema=self.tema, texto="Sin autor"))

    def test_respuesta_automatica_sin_autor_ni_texto_y_unica(self):
        Respuesta.objects.create(tema=self.tema, automatica=True)
        self.assert_rechaza(lambda: Respuesta.objects.create(tema=self.tema, automatica=True))
        otro = Tema.objects.create(autor=self.autora, titulo="Otro tema", texto="Texto suficiente")
        self.assert_rechaza(lambda: Respuesta.objects.create(tema=otro, automatica=True, autor=self.msp))
        self.assert_rechaza(lambda: Respuesta.objects.create(tema=otro, automatica=True, texto="Copia de la ficha"))

    def test_respuesta_automatica_se_puede_reportar_y_ocultar(self):
        automatica = Respuesta.objects.create(tema=self.tema, automatica=True)
        Reporte.objects.create(cuenta=self.otra, respuesta=automatica, motivo="falsa_peligrosa")
        Respuesta.objects.filter(pk=automatica.pk).update(
            oculto=True, motivo_ocultamiento="Ficha en revisión", ocultado_por=self.msp, ocultado_en=timezone.now())
        automatica.refresh_from_db()
        self.assertTrue(automatica.oculto)

    def test_publicaciones_de_cada_cuenta(self):
        Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Ok")
        self.assertEqual(self.autora.foro_temas.count(), 1)
        self.assertEqual(self.otra.foro_respuestas.count(), 1)

    def test_respuestas_en_orden_de_publicacion(self):
        primera = Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Primera")
        segunda = Respuesta.objects.create(tema=self.tema, autor=self.autora, texto="Segunda")
        self.assertEqual(list(self.tema.respuestas.all()), [primera, segunda])

    # --- Reporte ------------------------------------------------------------

    def test_reporte_de_un_tema_o_de_una_respuesta(self):
        respuesta = Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Ok")
        reporte = Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo=Reporte.Motivo.SPAM)
        self.assertEqual(reporte.publicacion, self.tema)
        self.assertEqual(reporte.estado, Reporte.Estado.PENDIENTE)
        self.assert_rechaza(lambda: Reporte.objects.create(cuenta=self.msp, motivo="spam"))
        self.assert_rechaza(lambda: Reporte.objects.create(
            cuenta=self.msp, tema=self.tema, respuesta=respuesta, motivo="spam"))

    def test_una_cuenta_no_repite_reporte(self):
        respuesta = Respuesta.objects.create(tema=self.tema, autor=self.otra, texto="Ok")
        Reporte.objects.create(cuenta=self.autora, respuesta=respuesta, motivo="ofensivo")
        Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="spam")
        self.assert_rechaza(lambda: Reporte.objects.create(cuenta=self.autora, respuesta=respuesta, motivo="spam"))
        self.assert_rechaza(lambda: Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="ofensivo"))
        # Otra cuenta sí puede reportar la misma publicación.
        Reporte.objects.create(cuenta=self.msp, tema=self.tema, motivo="spam")

    def test_motivo_valido_y_detalle_si_otro(self):
        self.assert_rechaza(lambda: Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="inventado"))
        self.assert_rechaza(lambda: Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="otro"))
        Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="otro", detalle="Publica un teléfono")

    def test_resolucion_guarda_autor_y_fecha(self):
        reporte = Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="spam")
        self.assert_rechaza(lambda: Reporte.objects.filter(pk=reporte.pk).update(estado="atendido"))
        self.assert_rechaza(lambda: Reporte.objects.filter(pk=reporte.pk).update(
            resuelto_por=self.msp, resuelto_en=timezone.now()))
        Reporte.objects.filter(pk=reporte.pk).update(
            estado="descartado", resuelto_por=self.msp, resuelto_en=timezone.now())

    def test_publicaciones_reportadas_no_se_borran(self):

        Reporte.objects.create(cuenta=self.otra, tema=self.tema, motivo="spam")
        with self.assertRaises(ProtectedError):
            self.tema.delete()


class TemasYRespuestasTests(TestCase):
    """M1-02 y M1-03: publicar, listar, ver el detalle y responder."""

    @classmethod
    def setUpTestData(cls):
        cls.autora = crear_usuario("autora_vistas")
        cls.lectora = crear_usuario("lectora_vistas")
        cls.msp = crear_msp("msp_vistas")
        cls.planta = Planta.objects.create(codigo="ruda_foro", nombre_comun="Ruda del foro")

    def setUp(self):
        self.client.force_login(self.lectora)

    def crear_tema(self, titulo="Riego de la menta", autor=None, **extra):
        return Tema.objects.create(autor=autor or self.autora, titulo=titulo, texto="Texto suficiente", **extra)

    def ocultar(self, publicacion, motivo="Contiene una dosis"):
        publicacion.ocultar(self.msp, motivo)

    # --- Acceso -------------------------------------------------------------

    def test_el_foro_requiere_sesion(self):
        self.client.logout()
        respuesta = self.client.get(reverse("foro:lista"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("cuentas:login"), respuesta["Location"])

    def test_menu_enlaza_el_foro(self):
        respuesta = self.client.get(reverse("foro:lista"))
        self.assertContains(respuesta, f'href="{reverse("foro:lista")}"')
        self.assertContains(respuesta, "no reemplaza la atención médica")

    # --- Crear tema ---------------------------------------------------------

    def test_publicar_tema_con_planta(self):
        respuesta = self.client.post(reverse("foro:nuevo_tema"), {
            "titulo": "  Sembrar ruda  ", "texto": "¿En qué luna conviene sembrarla?", "planta": self.planta.pk})
        tema = Tema.objects.get()
        self.assertRedirects(respuesta, reverse("foro:tema", args=[tema.pk]))
        self.assertEqual((tema.autor, tema.titulo, tema.planta), (self.lectora, "Sembrar ruda", self.planta))

    def test_longitudes_del_tema(self):
        casos = {
            "titulo corto": {"titulo": "Ruda", "texto": "Texto suficiente"},
            "titulo largo": {"titulo": "x" * 121, "texto": "Texto suficiente"},
            "texto corto": {"titulo": "Sembrar ruda", "texto": "Corto"},
            "texto largo": {"titulo": "Sembrar ruda", "texto": "x" * 3001},
            "solo espacios": {"titulo": "     ", "texto": "          "},
        }
        for nombre, datos in casos.items():
            with self.subTest(nombre):
                respuesta = self.client.post(reverse("foro:nuevo_tema"), datos)
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, "Revisa estos datos")
        self.assertFalse(Tema.objects.exists())
        # Los límites exactos sí se aceptan.
        self.client.post(reverse("foro:nuevo_tema"), {"titulo": "x" * 5, "texto": "y" * 10})
        self.client.post(reverse("foro:nuevo_tema"), {"titulo": "x" * 120, "texto": "y" * 3000})
        self.assertEqual(Tema.objects.count(), 2)

    def test_el_formulario_conserva_lo_escrito(self):
        datos = {"titulo": "Ruda", "texto": "Mi experiencia con la ruda"}
        respuesta = self.client.post(reverse("foro:nuevo_tema"), datos)
        self.assertContains(respuesta, "Mi experiencia con la ruda")

    def test_planta_inexistente_rechazada(self):
        respuesta = self.client.post(reverse("foro:nuevo_tema"), {
            "titulo": "Sembrar ruda", "texto": "Texto suficiente", "planta": 99999})
        self.assertContains(respuesta, "Revisa estos datos")
        self.assertFalse(Tema.objects.exists())

    # --- Detalle ------------------------------------------------------------

    def test_html_se_muestra_como_texto_con_saltos(self):
        tema = Tema.objects.create(autor=self.autora, titulo="<b>Negrita</b>",
                                   texto="<script>alert(1)</script>\nSegunda línea")
        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertNotContains(respuesta, "<script>alert(1)</script>")
        self.assertContains(respuesta, "&lt;script&gt;alert(1)&lt;/script&gt;<br>Segunda línea")
        self.assertContains(respuesta, "&lt;b&gt;Negrita&lt;/b&gt;")

    def test_tema_muestra_autor_fecha_planta_y_aviso(self):
        tema = self.crear_tema(planta=self.planta)
        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertContains(respuesta, "autora_vistas")
        self.assertContains(respuesta, reverse("catalogo:detalle_planta", args=[self.planta.codigo]))
        self.assertContains(respuesta, "no reemplaza la atención médica")
        self.assertContains(respuesta, "<time datetime=")

    def test_tema_inexistente_404(self):
        self.assertEqual(self.client.get(reverse("foro:tema", args=[99999])).status_code, 404)
        self.assertEqual(self.client.post(reverse("foro:responder", args=[99999]), {"texto": "Hola"}).status_code, 404)

    def test_tema_oculto_muestra_aviso_y_motivo_solo_al_autor(self):
        tema = self.crear_tema(titulo="Dosis de ruda")
        self.ocultar(tema)
        url = reverse("foro:tema", args=[tema.pk])
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "Publicación ocultada por moderación del MSP")
        self.assertNotContains(respuesta, "Dosis de ruda")
        self.assertNotContains(respuesta, "Contiene una dosis")
        self.client.force_login(self.autora)
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "Contiene una dosis")
        self.assertNotContains(respuesta, "Dosis de ruda")

    def test_ocultar_el_tema_oculta_sus_respuestas(self):
        tema = self.crear_tema()
        Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Respuesta visible antes")
        self.ocultar(tema)
        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertNotContains(respuesta, "Respuesta visible antes")
        self.assertContains(respuesta, "ya no recibe respuestas")
        self.assertNotContains(respuesta, reverse("foro:responder", args=[tema.pk]))

    # --- Responder ----------------------------------------------------------

    def test_responder(self):
        tema = self.crear_tema()
        respuesta = self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "Ok"})
        nueva = Respuesta.objects.get()
        self.assertRedirects(respuesta, reverse("foro:tema", args=[tema.pk]) + f"#respuesta-{nueva.pk}",
                             fetch_redirect_response=False)
        self.assertEqual((nueva.autor, nueva.texto, nueva.automatica), (self.lectora, "Ok", False))

    def test_responder_con_errores_conserva_el_tema(self):
        tema = self.crear_tema()
        respuesta = self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "x"})
        self.assertEqual(respuesta.status_code, 400)
        self.assertContains(respuesta, "Revisa estos datos", status_code=400)
        self.assertContains(respuesta, "Riego de la menta", status_code=400)
        self.assertFalse(Respuesta.objects.exists())
        self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "x" * 3001})
        self.assertFalse(Respuesta.objects.exists())

    def test_tema_oculto_no_recibe_respuestas(self):
        tema = self.crear_tema()
        self.ocultar(tema)
        respuesta = self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "Insisto"})
        self.assertEqual(respuesta.status_code, 400)
        self.assertFalse(Respuesta.objects.exists())

    def test_respuesta_oculta_muestra_aviso(self):
        tema = self.crear_tema()
        oculta = Respuesta.objects.create(tema=tema, autor=self.autora, texto="Compra mis gotas")
        self.ocultar(oculta, motivo="Publicidad")
        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertNotContains(respuesta, "Compra mis gotas")
        self.assertContains(respuesta, "Publicación ocultada por moderación del MSP")
        self.assertNotContains(respuesta, "Publicidad")

    def test_solo_get_y_post(self):
        tema = self.crear_tema()
        self.assertEqual(self.client.get(reverse("foro:responder", args=[tema.pk])).status_code, 405)
        self.assertEqual(self.client.post(reverse("foro:lista")).status_code, 405)

    # --- Lista --------------------------------------------------------------

    def test_lista_por_ultima_actividad_visible(self):
        antiguo = self.crear_tema("Tema antiguo")
        reciente = self.crear_tema("Tema reciente")
        Tema.objects.filter(pk=antiguo.pk).update(fecha=timezone.now() - timedelta(days=3))
        Tema.objects.filter(pk=reciente.pk).update(fecha=timezone.now() - timedelta(days=2))
        # Una respuesta visible sube el tema antiguo; una oculta no mueve nada.
        Respuesta.objects.create(tema=antiguo, autor=self.lectora, texto="Hoy",
                                 fecha=timezone.now() - timedelta(days=1))
        oculta = Respuesta.objects.create(tema=reciente, autor=self.lectora, texto="Oculta")
        self.ocultar(oculta)
        pagina = servicios.listar_temas(1)
        self.assertEqual([t.titulo for t in pagina], ["Tema antiguo", "Tema reciente"])
        self.assertEqual([t.num_respuestas for t in pagina], [1, 0])

    def test_lista_pagina_de_20(self):
        for i in range(21):
            self.crear_tema(f"Tema número {i:02d}")
        respuesta = self.client.get(reverse("foro:lista"))
        self.assertEqual(len(respuesta.context["page_obj"]), 20)
        self.assertContains(respuesta, "Página 1 de 2")
        respuesta = self.client.get(reverse("foro:lista"), {"page": 2})
        self.assertEqual(len(respuesta.context["page_obj"]), 1)
        self.assertEqual(self.client.get(reverse("foro:lista"), {"page": "x"}).status_code, 200)

    def test_lista_tema_oculto_sin_titulo(self):
        tema = self.crear_tema("Título que no debe verse")
        self.ocultar(tema)
        respuesta = self.client.get(reverse("foro:lista"))
        self.assertNotContains(respuesta, "Título que no debe verse")
        self.assertContains(respuesta, "Publicación ocultada por moderación del MSP")

    def test_consultas_constantes_en_lista_y_tema(self):
        def consultas_lista():
            with CaptureQueriesContext(connection) as ctx:
                self.client.get(reverse("foro:lista"))
            return len(ctx.captured_queries)

        def consultas_tema(tema):
            with CaptureQueriesContext(connection) as ctx:
                self.client.get(reverse("foro:tema", args=[tema.pk]))
            return len(ctx.captured_queries)

        tema = self.crear_tema(planta=self.planta)
        for i in range(2):
            self.crear_tema(f"Tema {i}", planta=self.planta)
            Respuesta.objects.create(tema=tema, autor=self.autora, texto=f"R{i}")
        pocas_lista, pocas_tema = consultas_lista(), consultas_tema(tema)
        for i in range(8):
            self.crear_tema(f"Otro tema {i}", autor=crear_usuario(f"autor_{i}"), planta=self.planta)
            Respuesta.objects.create(tema=tema, autor=crear_usuario(f"resp_{i}"), texto=f"S{i}")
        self.assertEqual(consultas_lista(), pocas_lista)
        self.assertEqual(consultas_tema(tema), pocas_tema)

    # --- Perfiles y rutas (arquitectura: «Permisos por perfil») -------------

    def hacer_msp(self):
        Usuario.objects.filter(pk=self.msp.pk).update(es_msp=True)
        self.msp.refresh_from_db()
        return self.msp

    def rutas(self, tema):
        return [("get", reverse("foro:lista")), ("get", reverse("foro:nuevo_tema")),
                ("get", reverse("foro:tema", args=[tema.pk])),
                ("post", reverse("foro:responder", args=[tema.pk]))]

    def test_todas_las_rutas_requieren_sesion(self):
        tema = self.crear_tema()
        self.client.logout()
        for metodo, url in self.rutas(tema):
            with self.subTest(url):
                respuesta = getattr(self.client, metodo)(url, {"texto": "Hola"} if metodo == "post" else None)
                self.assertEqual(respuesta.status_code, 302)
                self.assertIn(reverse("cuentas:login"), respuesta["Location"])
        self.assertFalse(Respuesta.objects.exists())

    def test_sin_reglas_aceptadas_va_a_la_pantalla_de_aceptacion(self):
        tema = self.crear_tema()
        sin_aceptar = Usuario.objects.create_user(
            username="sin_reglas", nombre_completo="Sin reglas", fecha_nacimiento=date(2000, 1, 1))
        self.client.force_login(sin_aceptar)
        for metodo, url in self.rutas(tema):
            with self.subTest(url):
                respuesta = getattr(self.client, metodo)(url, {"texto": "Hola"} if metodo == "post" else None)
                self.assertEqual(respuesta.status_code, 302)
                self.assertTrue(respuesta["Location"].startswith(reverse("cuentas:aceptar_condiciones")))
        self.assertFalse(Respuesta.objects.exists())

    def test_el_msp_usa_el_foro(self):
        self.client.force_login(self.hacer_msp())
        tema = self.crear_tema()
        for _metodo, url in self.rutas(tema)[:3]:
            with self.subTest(url):
                self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "Respuesta del MSP"})
        self.assertEqual(Respuesta.objects.get().autor, self.msp)

    def test_etiqueta_msp_en_la_lista_y_en_el_tema(self):
        msp = self.hacer_msp()
        del_msp = self.crear_tema("Aviso del MSP", autor=msp)
        self.crear_tema("Tema de una comunidad")
        lista = self.client.get(reverse("foro:lista")).content.decode()
        self.assertEqual(lista.count('<span class="etiqueta">MSP</span>'), 1)
        detalle = self.client.get(reverse("foro:tema", args=[del_msp.pk]))
        self.assertContains(detalle, '<span class="etiqueta">MSP</span>', count=1)

    def test_etiqueta_msp_aunque_la_cuenta_se_desactive(self):
        msp = self.hacer_msp()
        tema = self.crear_tema("Aviso oficial", autor=msp)
        Usuario.objects.filter(pk=msp.pk).update(is_active=False)
        self.assertContains(self.client.get(reverse("foro:lista")), '<span class="etiqueta">MSP</span>', count=1)
        self.assertContains(self.client.get(reverse("foro:tema", args=[tema.pk])), '<span class="etiqueta">MSP</span>')

    def test_mismo_numero_de_respuestas_para_el_msp_en_un_tema_oculto(self):
        tema = self.crear_tema()
        Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Primera")
        Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Segunda")
        self.ocultar(tema)
        self.client.force_login(self.hacer_msp())
        self.assertContains(self.client.get(reverse("foro:lista")), "2 respuestas")
        self.assertContains(self.client.get(reverse("foro:tema", args=[tema.pk])), "Respuestas (2)")

    def test_el_msp_ve_lo_oculto_con_su_motivo(self):
        tema = self.crear_tema(titulo="Dosis de ruda")
        respuesta_oculta = Respuesta.objects.create(tema=self.crear_tema("Otro"), autor=self.autora, texto="Mi número")
        self.ocultar(tema)
        self.ocultar(respuesta_oculta, motivo="Datos personales")
        self.client.force_login(self.hacer_msp())
        detalle = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertContains(detalle, "Dosis de ruda")
        self.assertContains(detalle, "Contiene una dosis")
        self.assertContains(detalle, "Publicación ocultada por moderación del MSP")
        otro = self.client.get(reverse("foro:tema", args=[respuesta_oculta.tema_id]))
        self.assertContains(otro, "Mi número")
        self.assertContains(otro, "Datos personales")
        lista = self.client.get(reverse("foro:lista"))
        self.assertContains(lista, "Dosis de ruda")

    # --- Reglas de lo oculto (alcance §4) -----------------------------------

    def test_quien_respondio_no_ve_el_motivo_del_tema_ajeno(self):
        tema = self.crear_tema()
        Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Mi respuesta")
        self.ocultar(tema, motivo="Motivo del tema")
        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertNotContains(respuesta, "Motivo del tema")
        self.assertNotContains(respuesta, "Mi respuesta")

    def test_el_autor_de_una_respuesta_oculta_ve_su_motivo(self):
        tema = self.crear_tema()
        propia = Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Compra aquí")
        self.ocultar(propia, motivo="Publicidad")
        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertContains(respuesta, "Publicidad")
        self.assertNotContains(respuesta, "Compra aquí")

    def test_lista_muestra_la_fecha_del_ocultamiento(self):
        tema = self.crear_tema()
        self.ocultar(tema)
        tema.refresh_from_db()
        respuesta = self.client.get(reverse("foro:lista"))
        fecha = date_format(timezone.localtime(tema.ocultado_en), "j M Y, H:i")
        self.assertContains(respuesta, f"moderación del MSP el {fecha}")

    def test_mismo_numero_de_respuestas_en_lista_y_tema(self):
        tema = self.crear_tema()
        Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Visible")
        oculta = Respuesta.objects.create(tema=tema, autor=self.lectora, texto="Oculta")
        self.ocultar(oculta)
        self.assertEqual(servicios.listar_temas(1)[0].num_respuestas, 1)
        self.assertContains(self.client.get(reverse("foro:tema", args=[tema.pk])), "Respuestas (1)")

    # --- Formularios ---------------------------------------------------------

    def test_error_junto_al_campo(self):
        respuesta = self.client.post(reverse("foro:nuevo_tema"), {"titulo": "Ruda", "texto": "Texto suficiente"})
        self.assertContains(respuesta, '<p class="error-campo">Escribe al menos 5 caracteres (ahora tiene 4).</p>')
        tema = self.crear_tema()
        respuesta = self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "x"})
        self.assertContains(respuesta, '<p class="error-campo">', status_code=400)

    def test_saltos_de_linea_cuentan_como_un_caracter(self):
        texto = "\r\n".join(["x" * 99] * 30)  # 2970 visibles + 29 saltos = 2999
        self.client.post(reverse("foro:nuevo_tema"), {"titulo": "Texto largo", "texto": texto})
        tema = Tema.objects.get()
        self.assertEqual(len(tema.texto), 2999)
        self.assertNotIn("\r", tema.texto)
        respuesta = self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "y" * 3000})
        self.assertEqual(respuesta.status_code, 302)

    def test_responder_con_errores_conserva_lo_escrito(self):
        tema = self.crear_tema()
        respuesta = self.client.post(reverse("foro:responder", args=[tema.pk]), {"texto": "x" * 3001})
        self.assertContains(respuesta, "x" * 3001, status_code=400)


def _archivo_imagen(nombre="foto.jpg", formato="JPEG", tamano=(2400, 1200), tipo="image/jpeg"):
    salida = BytesIO()
    Image.new("RGB", tamano, "green").save(salida, formato)
    return SimpleUploadedFile(nombre, salida.getvalue(), content_type=tipo)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(prefix="foro_media_"))
class ImagenesForoTests(TestCase):
    """M1-04: una imagen opcional por tema o respuesta, procesada con procesar_imagen (F1)."""

    @classmethod
    def setUpTestData(cls):
        cls.autora = crear_usuario("autora_imagen")
        cls.msp = crear_msp("msp_imagen")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.client.force_login(self.autora)

    def publicar(self, **extra):
        datos = {"titulo": "Hojas de menta", "texto": "Así se ven después de una semana.", **extra}
        return self.client.post(reverse("foro:nuevo_tema"), datos)

    def test_tema_con_imagen_procesada_y_descripcion_como_alt(self):
        respuesta = self.publicar(imagen=_archivo_imagen("IMG_1234 GPS.jpg"), descripcion_imagen="Hojas de menta secas")
        tema = Tema.objects.get()
        self.assertRedirects(respuesta, reverse("foro:tema", args=[tema.pk]))
        self.assertRegex(tema.imagen.name, r"^foro/\d{4}/\d{2}/[0-9a-f]{32}\.jpg$")
        with Image.open(tema.imagen.path) as guardada:
            self.assertEqual(guardada.size, (1600, 800))
        detalle = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertContains(detalle, f'src="{tema.imagen.url}"')
        self.assertContains(detalle, 'alt="Hojas de menta secas"')

    def test_png_tambien_se_acepta(self):
        self.publicar(imagen=_archivo_imagen("planta.png", "PNG", (300, 300), "image/png"),
                      descripcion_imagen="Brote de ruda")
        self.assertTrue(Tema.objects.get().imagen.name.endswith(".png"))

    def test_sin_imagen_sigue_funcionando(self):
        self.publicar()
        tema = Tema.objects.get()
        self.assertEqual((tema.imagen.name, tema.descripcion_imagen), ("", ""))

    def test_imagen_sin_descripcion_o_descripcion_sin_imagen(self):
        casos = {
            "sin descripción": {"imagen": _archivo_imagen()},
            "descripción corta": {"imagen": _archivo_imagen(), "descripcion_imagen": "Hoja"},
            "descripción larga": {"imagen": _archivo_imagen(), "descripcion_imagen": "x" * 151},
            "descripción sin imagen": {"descripcion_imagen": "Hojas de menta"},
        }
        for nombre, extra in casos.items():
            with self.subTest(nombre):
                respuesta = self.publicar(**extra)
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, "Revisa estos datos")
        self.assertFalse(Tema.objects.exists())

    def test_archivos_no_validos(self):
        texto_disfrazado = SimpleUploadedFile("foto.jpg", b"no soy una imagen", content_type="image/jpeg")
        gif = _archivo_imagen("animada.gif", "GIF", (50, 50), "image/gif")
        enorme = _archivo_imagen("enorme.png", "PNG", (4001, 10), "image/png")
        pesada = SimpleUploadedFile("pesada.jpg", b"0" * (2 * 1024 * 1024 + 1), content_type="image/jpeg")
        esperado = {
            "texto renombrado": (texto_disfrazado, "no es una imagen válida"),
            "gif": (gif, "Solo se permiten imágenes en formato JPG o PNG"),
            "más de 4000 px": (enorme, "4000 × 4000"),
            "más de 2 MB": (pesada, "2 MB"),
        }
        for nombre, (archivo, mensaje) in esperado.items():
            with self.subTest(nombre):
                respuesta = self.publicar(imagen=archivo, descripcion_imagen="Descripción válida")
                self.assertContains(respuesta, mensaje)
        self.assertFalse(Tema.objects.exists())

    def test_respuesta_con_imagen(self):
        tema = Tema.objects.create(autor=self.autora, titulo="Riego", texto="Texto suficiente")
        self.client.post(reverse("foro:responder", args=[tema.pk]),
                         {"texto": "Así quedó", "imagen": _archivo_imagen(), "descripcion_imagen": "Maceta regada"})
        respuesta = Respuesta.objects.get()
        self.assertTrue(respuesta.imagen.name.startswith("foro/"))
        self.assertContains(self.client.get(reverse("foro:tema", args=[tema.pk])), 'alt="Maceta regada"')

    def test_respuesta_con_imagen_no_valida_o_sin_descripcion(self):
        tema = Tema.objects.create(autor=self.autora, titulo="Riego", texto="Texto suficiente")
        url = reverse("foro:responder", args=[tema.pk])
        falsa = SimpleUploadedFile("foto.jpg", b"no soy una imagen", content_type="image/jpeg")
        respuesta = self.client.post(url, {"texto": "Así quedó", "imagen": falsa, "descripcion_imagen": "Maceta"})
        self.assertContains(respuesta, "no es una imagen válida", status_code=400)
        respuesta = self.client.post(url, {"texto": "Así quedó", "imagen": _archivo_imagen()})
        self.assertContains(respuesta, "Describe la imagen", status_code=400)
        self.assertFalse(Respuesta.objects.exists())

    def test_imagen_de_lo_oculto_no_se_muestra(self):
        self.publicar(imagen=_archivo_imagen(), descripcion_imagen="Foto con datos")
        tema = Tema.objects.get()
        Tema.objects.filter(pk=tema.pk).update(
            oculto=True, motivo_ocultamiento="Datos personales", ocultado_por=self.msp, ocultado_en=timezone.now())
        detalle = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertNotContains(detalle, tema.imagen.url)
        self.assertNotContains(detalle, "Foto con datos")

    def test_formularios_envian_archivos(self):
        self.assertContains(self.client.get(reverse("foro:nuevo_tema")), 'enctype="multipart/form-data"')
        tema = Tema.objects.create(autor=self.autora, titulo="Riego", texto="Texto suficiente")
        self.assertContains(self.client.get(reverse("foro:tema", args=[tema.pk])), 'enctype="multipart/form-data"')


class AutorNoEditaNiBorraPublicacionesTests(TestCase):
    """En V2 el autor no edita ni borra sus publicaciones del foro (alcance §4, D-13)."""

    def setUp(self):
        self.autora = crear_usuario("autora_inmutable")
        self.client.force_login(self.autora)
        self.tema = Tema.objects.create(
            autor=self.autora,
            titulo="Consulta sobre manzanilla",
            texto="Texto original del tema que no debe editarse ni borrarse.",
        )
        self.respuesta = Respuesta.objects.create(
            tema=self.tema,
            autor=self.autora,
            texto="Respuesta original de la autora.",
        )

    def test_autora_ve_reportar_pero_no_botones_de_editar_ni_borrar(self):
        pagina = self.client.get(reverse("foro:tema", args=[self.tema.pk]))
        self.assertEqual(pagina.status_code, 200)
        self.assertContains(pagina, reverse("foro:reportar", args=["tema", self.tema.pk]))
        self.assertContains(pagina, reverse("foro:reportar", args=["respuesta", self.respuesta.pk]))
        html = pagina.content.decode()
        for etiqueta in (">Editar<", ">Borrar<", ">Eliminar<"):
            self.assertNotIn(etiqueta, html)

    def test_rutas_de_editar_o_borrar_devuelven_404_y_conservan_publicaciones(self):
        rutas = (
            f"/foro/{self.tema.pk}/editar/",
            f"/foro/{self.tema.pk}/borrar/",
            f"/foro/{self.tema.pk}/eliminar/",
            f"/foro/tema/{self.tema.pk}/editar/",
            f"/foro/tema/{self.tema.pk}/borrar/",
            f"/foro/respuesta/{self.respuesta.pk}/editar/",
            f"/foro/respuesta/{self.respuesta.pk}/borrar/",
            f"/foro/respuesta/{self.respuesta.pk}/eliminar/",
        )
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 404)
                self.assertEqual(
                    self.client.post(ruta, {"titulo": "Editado", "texto": "Modificado"}).status_code,
                    404,
                )

        self.tema.refresh_from_db()
        self.respuesta.refresh_from_db()
        self.assertEqual(self.tema.titulo, "Consulta sobre manzanilla")
        self.assertEqual(self.tema.texto, "Texto original del tema que no debe editarse ni borrarse.")
        self.assertEqual(self.respuesta.texto, "Respuesta original de la autora.")
