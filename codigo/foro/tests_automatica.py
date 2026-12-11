"""Pruebas de la respuesta automática con la ficha del catálogo (J5, HU-018, RC-15)."""
from datetime import date

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from catalogo.models import Planta
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import servicios
from .automatica import crear_respuesta_automatica
from .models import Respuesta, Tema


def crear_usuario(username, es_msp=False):
    """Cuenta de prueba con las aceptaciones vigentes; es_msp se asigna como el comando de B1."""
    usuario = con_aceptaciones_vigentes(Usuario.objects.create_user(
        username=username, nombre_completo=username, fecha_nacimiento=date(2000, 1, 1)))
    if es_msp:
        Usuario.objects.filter(pk=usuario.pk).update(es_msp=True)
        usuario.refresh_from_db()
    return usuario


class CrearRespuestaAutomaticaTests(TestCase):
    """J5-01: un tema con planta recibe su respuesta automática al crearse; sin planta, no."""

    @classmethod
    def setUpTestData(cls):
        cls.autora = crear_usuario("autora_automatica")
        cls.planta = Planta.objects.create(codigo="toronjil_prueba", nombre_comun="Toronjil de prueba")

    def test_tema_con_planta_crea_la_respuesta_automatica(self):
        tema = servicios.crear_tema(self.autora, "Sobre el toronjil", "¿Cómo se usa el toronjil?",
                                    planta=self.planta)

        respuestas = list(tema.respuestas.all())
        self.assertEqual(len(respuestas), 1)
        automatica = respuestas[0]
        self.assertTrue(automatica.automatica)
        self.assertIsNone(automatica.autor)
        self.assertEqual((automatica.texto, automatica.imagen.name), ("", ""))
        self.assertGreaterEqual(automatica.fecha, tema.fecha)

    def test_tema_sin_planta_no_crea_respuesta(self):
        tema = servicios.crear_tema(self.autora, "Pregunta general", "¿Qué abono conviene usar?")

        self.assertFalse(tema.respuestas.exists())
        self.assertIsNone(crear_respuesta_automatica(tema))

    def test_no_se_duplica_si_se_vuelve_a_llamar(self):
        tema = servicios.crear_tema(self.autora, "Sobre el toronjil", "¿Cómo se usa el toronjil?",
                                    planta=self.planta)

        otra = crear_respuesta_automatica(tema)

        self.assertEqual(Respuesta.objects.filter(tema=tema, automatica=True).count(), 1)
        self.assertEqual(otra, tema.respuestas.get())

    def test_no_adivina_la_planta_a_partir_del_titulo(self):
        Planta.objects.create(codigo="menta_prueba", nombre_comun="Menta de prueba")

        tema = servicios.crear_tema(self.autora, "Menta o toronjil para dormir", "¿Cuál conviene más?",
                                    planta=self.planta)

        self.assertEqual(tema.respuestas.get(automatica=True).tema.planta, self.planta)

    def test_publicar_desde_el_formulario_con_planta_crea_la_respuesta(self):
        self.client.force_login(self.autora)

        self.client.post(reverse("foro:nuevo_tema"), {
            "titulo": "Toronjil para dormir", "texto": "¿Sirve para dormir mejor?", "planta": self.planta.pk,
        })

        tema = Tema.objects.get()
        self.assertTrue(tema.respuestas.filter(automatica=True).exists())


class PlantillaRespuestaAutomaticaTests(TestCase):
    """J5-02: la respuesta muestra la ficha vigente, contraindicaciones, fuentes y aviso médico."""

    @classmethod
    def setUpTestData(cls):
        cls.autora = crear_usuario("autora_plantilla")
        cls.lectora = crear_usuario("lectora_plantilla")
        cls.msp = crear_usuario("msp_plantilla", es_msp=True)
        cls.planta = Planta.objects.create(
            codigo="ruda_prueba", nombre_comun="Ruda de prueba", nombre_cientifico="Ruta graveolens",
            usos_documentados="Uso tradicional en baños de plantas.",
            contraindicaciones="No usar durante el embarazo.",
            fuentes=[{"titulo": "Lineamientos de huertos medicinales", "url": "https://example.com/msp-2017"}],
        )

    def setUp(self):
        self.tema = servicios.crear_tema(self.autora, "Sobre la ruda", "¿Para qué sirve la ruda?",
                                         planta=self.planta)
        self.automatica = self.tema.respuestas.get(automatica=True)
        self.url = reverse("foro:tema", args=[self.tema.pk])
        self.client.force_login(self.lectora)

    def test_muestra_ficha_contraindicaciones_fuentes_y_aviso(self):
        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Respuesta automática: ficha del catálogo")
        self.assertContains(respuesta, "Ruta graveolens")
        self.assertContains(respuesta, "Uso tradicional en baños de plantas.")
        self.assertContains(respuesta, "Contraindicaciones y precauciones")
        self.assertContains(respuesta, "No usar durante el embarazo.")
        self.assertContains(respuesta, 'href="https://example.com/msp-2017"')
        self.assertContains(respuesta, "Lineamientos de huertos medicinales")
        self.assertContains(respuesta, reverse("catalogo:detalle_planta", args=[self.planta.codigo]))
        self.assertContains(respuesta, "No usa inteligencia artificial")
        # El aviso médico aparece en el tema y otra vez dentro de la respuesta automática.
        self.assertContains(respuesta, "no reemplaza la atención médica", count=2)
        self.assertContains(respuesta, "Respuestas (1)")

    def test_muestra_los_datos_vigentes_de_la_ficha(self):
        Planta.objects.filter(pk=self.planta.pk).update(contraindicaciones="Corregido por el MSP.")

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Corregido por el MSP.")
        self.assertNotContains(respuesta, "No usar durante el embarazo.")

    def test_sin_contraindicaciones_ni_fuentes_lo_indica(self):
        Planta.objects.filter(pk=self.planta.pk).update(contraindicaciones=None, fuentes=[])

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Contraindicaciones y precauciones")
        self.assertContains(respuesta, "No verificado. Consulta a personal de salud antes de usar esta planta.")
        self.assertContains(respuesta, "Fuentes pendientes.")

    def test_planta_retirada_lleva_su_etiqueta(self):
        Planta.objects.filter(pk=self.planta.pk).update(activa=False)

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Retirada del catálogo por el MSP")
        self.assertContains(respuesta, "No usar durante el embarazo.")

    def test_oculta_por_el_msp_solo_la_ve_el_msp(self):
        self.automatica.ocultar(self.msp, "Ficha en revisión.")

        lectora = self.client.get(self.url)
        self.assertContains(lectora, "Publicación ocultada por moderación del MSP")
        self.assertNotContains(lectora, "No usar durante el embarazo.")
        self.assertNotContains(lectora, "Ficha en revisión.")

        self.client.force_login(self.msp)
        msp = self.client.get(self.url)
        self.assertContains(msp, "No usar durante el embarazo.")
        self.assertContains(msp, "Ficha en revisión.")

    def test_ocultar_el_tema_oculta_tambien_la_respuesta_automatica(self):
        self.tema.ocultar(self.msp, "Tema fuera de las reglas.")

        respuesta = self.client.get(self.url)

        self.assertNotContains(respuesta, "Respuesta automática: ficha del catálogo")
        self.assertNotContains(respuesta, "Uso tradicional en baños de plantas.")

    def test_no_agrega_consultas_frente_a_una_respuesta_normal(self):
        sin_planta = servicios.crear_tema(self.autora, "Pregunta general", "¿Qué abono conviene usar?")
        servicios.responder(self.lectora, sin_planta.pk, "Compost maduro.")

        with CaptureQueriesContext(connection) as normal:
            self.client.get(reverse("foro:tema", args=[sin_planta.pk]))
        with CaptureQueriesContext(connection) as automatica:
            self.client.get(self.url)

        self.assertEqual(len(automatica), len(normal))


class PuntoFinalEnFuentesTests(TestCase):
    """Un autor o título que ya termina en punto no se muestra con dos puntos («D..»)."""

    def test_respuesta_automatica_no_repite_el_punto(self):
        autora = crear_usuario("autora_puntos")
        planta = Planta.objects.create(
            codigo="salvia_puntos", nombre_comun="Salvia de prueba",
            fuentes=[{"autor": "Yánez, D.", "titulo": "Plants of the World Online: Salvia L.",
                      "url": "https://example.com/salvia"}],
        )
        tema = servicios.crear_tema(autora, "Sobre la salvia", "¿Cómo se usa la salvia?", planta=planta)
        self.client.force_login(autora)

        respuesta = self.client.get(reverse("foro:tema", args=[tema.pk]))

        self.assertContains(respuesta, "Yánez, D. ")
        self.assertContains(respuesta, "Plants of the World Online: Salvia L</a>.")
        self.assertNotRegex(respuesta.content.decode(), r"[^.]\.\.[^.]")
