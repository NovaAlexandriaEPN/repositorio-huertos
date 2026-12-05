"""Pruebas de los modelos del foro (M1-01): reglas que garantiza la base de datos."""

import shutil
import tempfile
from datetime import date, timedelta
from io import BytesIO

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from catalogo.models import Planta
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import servicios
from .models import Reporte, Respuesta, Tema


def crear_usuario(username):
    return con_aceptaciones_vigentes(Usuario.objects.create_user(
        username=username, nombre_completo=username, fecha_nacimiento=date(2000, 1, 1)))


class ModelosForoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.autora = crear_usuario("autora_foro")
        cls.otra = crear_usuario("otra_foro")
        cls.msp = crear_usuario("msp_foro")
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

    def test_moderacion_guarda_motivo_autor_y_fecha_juntos(self):
        ahora = timezone.now()
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(oculto=True))
        self.assert_rechaza(lambda: Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_moderacion="Dosis peligrosa", moderado_por=self.msp))
        Tema.objects.filter(pk=self.tema.pk).update(
            oculto=True, motivo_moderacion="Dosis peligrosa", moderado_por=self.msp, moderado_en=ahora)
        # Restaurar deja el motivo de la restauración, con su autor y fecha.
        Tema.objects.filter(pk=self.tema.pk).update(oculto=False, motivo_moderacion="Se corrigió la dosis")
        self.tema.refresh_from_db()
        self.assertFalse(self.tema.oculto)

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
            oculto=True, motivo_moderacion="Ficha en revisión", moderado_por=self.msp, moderado_en=timezone.now())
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
        cls.msp = crear_usuario("msp_vistas")
        cls.planta = Planta.objects.create(codigo="ruda_foro", nombre_comun="Ruda del foro")

    def setUp(self):
        self.client.force_login(self.lectora)

    def crear_tema(self, titulo="Riego de la menta", autor=None, **extra):
        return Tema.objects.create(autor=autor or self.autora, titulo=titulo, texto="Texto suficiente", **extra)

    def ocultar(self, publicacion, motivo="Contiene una dosis"):
        type(publicacion).objects.filter(pk=publicacion.pk).update(
            oculto=True, motivo_moderacion=motivo, moderado_por=self.msp, moderado_en=timezone.now())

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

    def test_msp_ve_contenido_y_motivo_de_lo_oculto(self):
        # es_msp llega con B1; se simula en la cuenta para comprobar la regla del servicio.
        tema = self.crear_tema(titulo="Dosis de ruda")
        self.ocultar(tema)
        self.msp.es_msp = True
        vista = servicios.obtener_tema(self.msp, tema.pk)["tema"]
        self.assertTrue(vista["oculta"] and vista["ver_contenido"] and vista["ver_motivo"])
        self.assertEqual(vista["motivo"], "Contiene una dosis")
        lectora = servicios.obtener_tema(self.lectora, tema.pk)["tema"]
        self.assertFalse(lectora["ver_contenido"] or lectora["ver_motivo"])

    def test_etiqueta_msp_en_publicaciones_del_msp(self):
        del_msp = self.crear_tema(autor=self.msp)
        de_participante = self.crear_tema()
        self.msp.es_msp = True  # se simula hasta que B1 cree el campo
        self.assertTrue(servicios._vista_publicacion(del_msp, self.lectora)["es_msp_autor"])
        self.assertFalse(servicios._vista_publicacion(de_participante, self.lectora)["es_msp_autor"])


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
        cls.msp = crear_usuario("msp_imagen")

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

    def test_imagen_de_lo_oculto_no_se_muestra(self):
        self.publicar(imagen=_archivo_imagen(), descripcion_imagen="Foto con datos")
        tema = Tema.objects.get()
        Tema.objects.filter(pk=tema.pk).update(
            oculto=True, motivo_moderacion="Datos personales", moderado_por=self.msp, moderado_en=timezone.now())
        detalle = self.client.get(reverse("foro:tema", args=[tema.pk]))
        self.assertNotContains(detalle, tema.imagen.url)
        self.assertNotContains(detalle, "Foto con datos")

    def test_formularios_envian_archivos(self):
        self.assertContains(self.client.get(reverse("foro:nuevo_tema")), 'enctype="multipart/form-data"')
        tema = Tema.objects.create(autor=self.autora, titulo="Riego", texto="Texto suficiente")
        self.assertContains(self.client.get(reverse("foro:tema", args=[tema.pk])), 'enctype="multipart/form-data"')
