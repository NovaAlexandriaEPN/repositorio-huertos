"""Pruebas de los modelos del foro (M1-01): reglas que garantiza la base de datos."""

from datetime import date

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone

from catalogo.models import Planta
from cuentas.models import Usuario

from .models import Reporte, Respuesta, Tema


def crear_usuario(username):
    return Usuario.objects.create_user(
        username=username, nombre_completo=username, fecha_nacimiento=date(2000, 1, 1))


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
