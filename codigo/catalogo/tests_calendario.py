"""Pruebas del calendario lunar con meses de dos años (J7, HU-007).

Casi todas usan eventos ficticios: no dependen de los datos de luna.py ni de la fecha de
hoy. CalendarioConDatosCargadosTests usa los datos reales de USNO (J7b).
"""
from datetime import UTC, date, datetime
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from cuentas.pruebas import con_aceptaciones_vigentes

from .models import EventoLunar
from .servicios import anio_de_mes, calendario_local, periodo_calendario
from .templatetags.presentacion import cuadricula_mes, texto_periodo


def crear_evento(codigo, tipo, anio, mes, dia, hora):
    """Evento ficticio con su instante en UTC."""
    return EventoLunar.objects.create(
        codigo=codigo, tipo=tipo, fuente="https://example.com/ficticio",
        instante=datetime(anio, mes, dia, hora, tzinfo=UTC),
    )


class PeriodoDeDosAniosTests(TestCase):
    """Período de septiembre de 2026 a marzo de 2027, deducido de los eventos."""

    @classmethod
    def setUpTestData(cls):
        crear_evento("sep", "menguante", 2026, 9, 4, 12)
        crear_evento("dic", "menguante", 2026, 12, 30, 18)
        crear_evento("ene", "llena", 2027, 1, 15, 12)
        crear_evento("mar", "nueva", 2027, 3, 20, 12)

    def test_periodo_se_deduce_de_los_eventos_en_meses_completos(self):
        periodo = periodo_calendario()
        self.assertEqual(periodo["inicio"], date(2026, 9, 1))
        self.assertEqual(periodo["fin"], date(2027, 3, 31))
        self.assertEqual(texto_periodo(periodo), "septiembre de 2026 a marzo de 2027")

    def test_enero_y_marzo_de_2027_muestran_sus_eventos(self):
        enero = calendario_local(2027, 1, date(2027, 1, 10))
        self.assertEqual([e.codigo for e in enero["eventos"]], ["ene"])
        self.assertTrue(enero["mes_dentro"])
        marzo = calendario_local(2027, 3, date(2027, 3, 31))
        self.assertEqual([e.codigo for e in marzo["eventos"]], ["mar"])
        self.assertTrue(marzo["dentro_periodo"])

    def test_fecha_de_enero_busca_vecinos_a_traves_del_cambio_de_anio(self):
        datos = calendario_local(2027, 1, date(2027, 1, 10))
        self.assertTrue(datos["dentro_periodo"])
        self.assertEqual(datos["anterior"].codigo, "dic")
        self.assertEqual(datos["siguiente"].codigo, "ene")

    def test_meses_fuera_del_periodo_no_muestran_vecinos(self):
        for anio, mes, fecha in ((2027, 4, date(2027, 4, 1)), (2026, 8, date(2026, 8, 31))):
            with self.subTest(anio=anio, mes=mes):
                datos = calendario_local(anio, mes, fecha)
                self.assertFalse(datos["mes_dentro"])
                self.assertFalse(datos["dentro_periodo"])
                self.assertIsNone(datos["anterior"])
                self.assertIsNone(datos["siguiente"])

    def test_navegacion_cruza_el_anio_y_se_detiene_en_los_extremos(self):
        diciembre = calendario_local(2026, 12, date(2026, 12, 1))["navegacion"]
        self.assertEqual(diciembre["siguiente"], {"anio": 2027, "mes": 1, "ir_a": False})
        enero = calendario_local(2027, 1, date(2027, 1, 1))["navegacion"]
        self.assertEqual(enero["anterior"], {"anio": 2026, "mes": 12, "ir_a": False})
        self.assertIsNone(calendario_local(2026, 9, date(2026, 9, 1))["navegacion"]["anterior"])
        self.assertIsNone(calendario_local(2027, 3, date(2027, 3, 1))["navegacion"]["siguiente"])

    def test_fuera_del_periodo_ofrece_ir_al_mes_mas_cercano(self):
        antes = calendario_local(2026, 8, date(2026, 8, 1))["navegacion"]
        self.assertIsNone(antes["anterior"])
        self.assertEqual(antes["siguiente"], {"anio": 2026, "mes": 9, "ir_a": True})
        despues = calendario_local(2027, 5, date(2027, 5, 1))["navegacion"]
        self.assertEqual(despues["anterior"], {"anio": 2027, "mes": 3, "ir_a": True})
        self.assertIsNone(despues["siguiente"])

    def test_mes_sin_anio_toma_el_anio_del_periodo(self):
        periodo = periodo_calendario()
        hoy = date(2030, 6, 1)
        self.assertEqual(anio_de_mes(12, periodo, hoy), 2026)
        self.assertEqual(anio_de_mes(2, periodo, hoy), 2027)
        self.assertEqual(anio_de_mes(6, periodo, hoy), 2030)


class SinEventosTests(TestCase):
    """Sin eventos cargados no hay período ni navegación, y no se inventan fases."""

    def test_sin_eventos_no_hay_periodo(self):
        self.assertIsNone(periodo_calendario())
        datos = calendario_local(2027, 1, date(2027, 1, 1))
        self.assertFalse(datos["mes_dentro"])
        self.assertEqual(datos["navegacion"], {"anterior": None, "siguiente": None})
        self.assertEqual(texto_periodo(None), "")


class CuadriculaTests(TestCase):
    """La cuadrícula coloca cada evento en su día de hora local, aunque cambie de año."""

    def test_evento_del_1_de_enero_utc_cae_el_31_de_diciembre_en_guayaquil(self):
        evento = crear_evento("cambio", "llena", 2027, 1, 1, 2)
        filas = [{"evento": evento}]
        dias = [dia for semana in cuadricula_mes(filas, "2026-12") for dia in semana]
        self.assertEqual([d["dia"] for d in dias if d["eventos"]], [31])
        enero = [dia for semana in cuadricula_mes(filas, "2027-01") for dia in semana]
        self.assertFalse(any(d["eventos"] for d in enero))

    def test_clave_de_mes_invalida_devuelve_cuadricula_vacia(self):
        self.assertEqual(cuadricula_mes([], "2027-13"), [])
        self.assertEqual(cuadricula_mes([], "enero"), [])


class VistaCalendarioTests(TestCase):
    """La pantalla recibe el año, conserva los enlaces antiguos y rechaza valores inválidos."""

    @classmethod
    def setUpTestData(cls):
        crear_evento("dic", "nueva", 2026, 12, 9, 0)
        crear_evento("ene", "llena", 2027, 1, 15, 12)
        cls.usuario = con_aceptaciones_vigentes(get_user_model().objects.create_user(
            username="lectora-calendario", password="clave-segura-123",
            nombre_completo="Lectora", fecha_nacimiento=date(2000, 1, 1)))

    def setUp(self):
        self.client.force_login(self.usuario)

    def test_enero_de_2027_muestra_el_anio_y_la_navegacion(self):
        respuesta = self.client.get(reverse("catalogo:calendario"),
                                    {"anio": 2027, "mes": 1, "fecha": "2027-01-10"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Enero de 2027")
        self.assertContains(respuesta, "15/01/2027")
        self.assertContains(respuesta, "diciembre de 2026 a enero de 2027")
        self.assertContains(respuesta, "?anio=2026&amp;mes=12")
        self.assertNotContains(respuesta, "fuera del período")

    def test_enlace_antiguo_sin_anio_usa_el_anio_del_periodo(self):
        respuesta = self.client.get(reverse("catalogo:calendario"), {"mes": 12, "fecha": "2026-12-08"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Diciembre de 2026")
        self.assertContains(respuesta, "08/12/2026 19:00")

    def test_mes_fuera_del_periodo_muestra_aviso(self):
        respuesta = self.client.get(reverse("catalogo:calendario"),
                                    {"anio": 2027, "mes": 4, "fecha": "2027-04-01"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Abril de 2027 está fuera del período cargado")

    def test_valores_invalidos_responden_400(self):
        for parametros in ({"anio": "dos mil", "mes": 1}, {"anio": 2027, "mes": 13},
                           {"anio": 1800, "mes": 1}, {"anio": 2027, "mes": 1, "fecha": "2027-02-30"}):
            with self.subTest(parametros=parametros):
                respuesta = self.client.get(reverse("catalogo:calendario"), parametros)
                self.assertEqual(respuesta.status_code, 400)


class CalendarioConDatosCargadosTests(TestCase):
    """J7b: con los eventos de luna.py, el calendario llega hasta marzo de 2027."""

    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        cls.usuario = con_aceptaciones_vigentes(get_user_model().objects.create_user(
            username="lectora-datos", password="clave-segura-123",
            nombre_completo="Lectora", fecha_nacimiento=date(2000, 1, 1)))

    def setUp(self):
        self.client.force_login(self.usuario)

    def test_periodo_cargado_va_de_septiembre_de_2026_a_marzo_de_2027(self):
        self.assertEqual(EventoLunar.objects.count(), 29)
        periodo = periodo_calendario()
        self.assertEqual((periodo["inicio"], periodo["fin"]), (date(2026, 9, 1), date(2027, 3, 31)))
        for anio, mes in ((2027, 1), (2027, 2), (2027, 3)):
            with self.subTest(mes=mes):
                self.assertEqual(calendario_local(anio, mes, date(anio, mes, 1))["eventos"].count(), 4)

    def test_marzo_de_2027_muestra_el_cambio_de_dia_en_guayaquil(self):
        respuesta = self.client.get(reverse("catalogo:calendario"),
                                    {"anio": 2027, "mes": 3, "fecha": "2027-03-29"})

        self.assertEqual(respuesta.status_code, 200)
        # 2027-03-30 00:54 UTC es el 29 de marzo de 2027 a las 19:54 en Guayaquil.
        self.assertContains(respuesta, "29/03/2027 19:54")
        self.assertContains(respuesta, "septiembre de 2026 a marzo de 2027")
        self.assertNotContains(respuesta, "fuera del período")

    def test_diciembre_enlaza_con_enero_y_abril_queda_fuera(self):
        diciembre = self.client.get(reverse("catalogo:calendario"),
                                    {"anio": 2026, "mes": 12, "fecha": "2026-12-01"})
        self.assertContains(diciembre, "?anio=2027&amp;mes=1")
        abril = self.client.get(reverse("catalogo:calendario"),
                                {"anio": 2027, "mes": 4, "fecha": "2027-04-01"})
        self.assertContains(abril, "Abril de 2027 está fuera del período cargado")

    def test_volver_a_cargar_no_duplica_los_eventos(self):
        call_command("cargar_catalogo", stdout=StringIO())

        self.assertEqual(EventoLunar.objects.count(), 29)
