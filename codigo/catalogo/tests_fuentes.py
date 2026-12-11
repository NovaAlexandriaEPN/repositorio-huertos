"""Pruebas de la página de fuentes (J6, HU-021, alcance §9)."""
from datetime import date
from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from .models import Planta, TipoActividad
from .servicios import DOCUMENTO_MSP, _clave_fuente, _es_documento_msp, fuentes_del_producto

MSP_SIN_ENLACE = {"autor": "Ministerio de Salud Pública del Ecuador",
                  "titulo": "MSP (2017). Implementación de huertos medicinales en los establecimientos de salud"}
MSP_CON_ENLACE = {**MSP_SIN_ENLACE, "url": DOCUMENTO_MSP["url"]}


def crear_cuenta(username, es_msp=False):
    """Cuenta de prueba con las aceptaciones vigentes."""
    cuenta = con_aceptaciones_vigentes(Usuario.objects.create_user(
        username=username, nombre_completo=username, fecha_nacimiento=date(2000, 1, 1)))
    if es_msp:
        Usuario.objects.filter(pk=cuenta.pk).update(es_msp=True)
        cuenta.refresh_from_db()
    return cuenta


def crear_planta(codigo, fuentes, **extra):
    return Planta.objects.create(codigo=codigo, nombre_comun=codigo.capitalize(), fuentes=fuentes, **extra)


class FuentesConElCatalogoCompletoTests(TestCase):
    """La lista está completa con los datos reales: cada cita aparece en su sección una sola vez."""

    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        cls.datos = fuentes_del_producto()

    def test_documento_principal_reune_todas_sus_citas(self):
        principal = self.datos["principal"]
        citan_msp = {p.codigo for p in Planta.objects.all() if any(_es_documento_msp(f) for f in p.fuentes)}
        guias_msp = {g.codigo for g in TipoActividad.objects.all() if any(_es_documento_msp(f) for f in g.fuentes)}

        self.assertEqual({p.codigo for p in principal["fichas"]}, citan_msp)
        self.assertEqual({g.codigo for g in principal["guias"]}, guias_msp)
        self.assertTrue(principal["configurador"])
        self.assertEqual(principal["url"], DOCUMENTO_MSP["url"])

    def test_cada_fuente_de_las_fichas_aparece_una_vez_con_quien_la_cita(self):
        esperado = {}
        for planta in Planta.objects.all():
            for fuente in planta.fuentes:
                if not _es_documento_msp(fuente):
                    esperado.setdefault(_clave_fuente(fuente), set()).add(planta.codigo)
        obtenido = {_clave_fuente(f): {p.codigo for p in f["citada_en"]} for f in self.datos["fuentes_fichas"]}

        self.assertEqual(len(obtenido), len(self.datos["fuentes_fichas"]))
        self.assertEqual(obtenido, esperado)
        self.assertTrue(any(len(plantas) > 1 for plantas in obtenido.values()))

    def test_ninguna_cita_del_msp_queda_fuera_del_documento_principal(self):
        for seccion in ("fuentes_fichas", "fuentes_guias", "fuentes_huerto"):
            with self.subTest(seccion=seccion):
                self.assertFalse(any(_es_documento_msp(f) for f in self.datos[seccion]))

    def test_listas_en_orden_alfabetico_y_fotos_con_su_ficha(self):
        titulos = [f["titulo"].casefold() for f in self.datos["fuentes_fichas"]]
        self.assertEqual(titulos, sorted(titulos))
        con_foto = [p.codigo for p in Planta.objects.order_by("nombre_comun", "pk") if p.foto_url]
        self.assertEqual([p.codigo for p in self.datos["fotos"]], con_foto)

    def test_calendario_y_mapa(self):
        self.assertEqual(len(self.datos["fuentes_calendario"]), 1)
        self.assertIn("USNO", self.datos["fuentes_calendario"][0]["titulo"])
        self.assertEqual(self.datos["fuente_mapa"]["url"], "https://www.openstreetmap.org/copyright")


class FuentesSinDuplicadosTests(TestCase):
    """Reglas para reconocer una misma fuente citada de distintas maneras."""

    def test_mismo_enlace_con_otro_titulo_es_una_sola_fuente(self):
        crear_planta("anis", [{"autor": "Kew", "titulo": "Plants of the World Online", "url": "https://powo.org/x/"}])
        crear_planta("boldo", [{"autor": "Kew", "titulo": "POWO: ficha", "url": "https://POWO.org/x"}])

        fuentes = fuentes_del_producto()["fuentes_fichas"]

        self.assertEqual(len(fuentes), 1)
        self.assertEqual([p.codigo for p in fuentes[0]["citada_en"]], ["anis", "boldo"])

    def test_sin_enlace_se_comparan_autor_y_titulo_normalizados(self):
        crear_planta("anis", [{"autor": "Pérez, A.", "titulo": "Plantas  andinas"}])
        crear_planta("boldo", [{"autor": "pérez, a.", "titulo": "plantas andinas"}])
        crear_planta("cola", [{"autor": "Pérez, A.", "titulo": "Plantas de la costa"}])

        fuentes = fuentes_del_producto()["fuentes_fichas"]

        self.assertEqual(len(fuentes), 2)
        andinas = next(f for f in fuentes if "andinas" in f["titulo"].casefold())
        self.assertEqual(len(andinas["citada_en"]), 2)

    def test_una_ficha_que_cita_dos_veces_lo_mismo_aparece_una_vez(self):
        cita = {"autor": "Kew", "titulo": "POWO", "url": "https://powo.org/y"}
        crear_planta("anis", [cita, dict(cita)])

        fuentes = fuentes_del_producto()["fuentes_fichas"]

        self.assertEqual(len(fuentes), 1)
        self.assertEqual(len(fuentes[0]["citada_en"]), 1)

    def test_msp_con_y_sin_enlace_va_al_documento_principal(self):
        crear_planta("anis", [MSP_CON_ENLACE])
        crear_planta("boldo", [MSP_SIN_ENLACE])

        datos = fuentes_del_producto()

        self.assertEqual([p.codigo for p in datos["principal"]["fichas"]], ["anis", "boldo"])
        self.assertEqual(datos["fuentes_fichas"], [])

    def test_quita_el_punto_final_para_no_repetirlo(self):
        crear_planta("anis", [{"autor": "Yánez, D.", "titulo": "Estudio de campo.", "url": "https://ejemplo.org/a"}])

        fuente = fuentes_del_producto()["fuentes_fichas"][0]

        self.assertEqual((fuente["autor"], fuente["titulo"]), ("Yánez, D", "Estudio de campo"))

    def test_consultas_constantes_con_mas_plantas(self):
        def contar():
            with CaptureQueriesContext(connection) as consultas:
                fuentes_del_producto()
            return len(consultas)

        for indice in range(2):
            crear_planta(f"dos{indice}", [{"titulo": f"Fuente {indice}", "url": f"https://ejemplo.org/{indice}"}])
        con_dos = contar()
        for indice in range(2, 10):
            crear_planta(f"diez{indice}", [{"titulo": f"Fuente {indice}", "url": f"https://ejemplo.org/{indice}"}])

        self.assertEqual(contar(), con_dos)


class PaginaDeFuentesTests(TestCase):
    """La página se alcanza desde el menú, muestra las secciones y enlaza a fichas y guías."""

    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        cls.participante = crear_cuenta("lectora_fuentes")
        cls.msp = crear_cuenta("msp_fuentes", es_msp=True)
        cls.url = reverse("catalogo:fuentes")

    def setUp(self):
        self.client.force_login(self.participante)

    def test_muestra_las_secciones_y_enlaces(self):
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "catalogo/fuentes.html")
        for titulo in ("Documento principal", "Fichas de plantas", "Fotos de las fichas", "Guías de actividades",
                       "Opciones y materiales del huerto", "Calendario lunar", "Mapa"):
            with self.subTest(titulo=titulo):
                self.assertContains(respuesta, f">{titulo}</h2>")
        self.assertContains(respuesta, f'href="{DOCUMENTO_MSP["url"]}"')
        self.assertContains(respuesta, reverse("catalogo:detalle_planta", args=["menta"]))
        self.assertContains(respuesta, f'{reverse("catalogo:guia")}#siembra')
        self.assertContains(respuesta, 'href="https://www.openstreetmap.org/copyright"')
        self.assertContains(respuesta, "septiembre de 2026 a marzo de 2027")
        self.assertNotRegex(respuesta.content.decode(), r"[^.]\.\.[^.]")

    def test_planta_retirada_sigue_listada_y_marcada(self):
        Planta.objects.filter(codigo="menta").update(activa=False)

        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Menta</a> (retirada)")

    def test_enlace_en_el_menu_de_participante_y_de_msp(self):
        for cuenta in (self.participante, self.msp):
            with self.subTest(cuenta=cuenta.username):
                self.client.force_login(cuenta)
                otra = self.client.get(reverse("catalogo:guia"))
                self.assertContains(otra, f'href="{self.url}"')
                propia = self.client.get(self.url)
                self.assertRegex(propia.content.decode(),
                                 rf'class="opcion-menu activa" href="{self.url}" aria-current="page"')

    def test_sin_sesion_redirige_al_inicio_de_sesion(self):
        self.client.logout()

        respuesta = self.client.get(self.url)

        self.assertRedirects(respuesta, f'{reverse("cuentas:login")}?next={self.url}', fetch_redirect_response=False)

    def test_solo_admite_get(self):
        self.assertEqual(self.client.post(self.url).status_code, 405)


class PuntoFinalEnLaFichaTests(TestCase):
    """La ficha de una planta no muestra «D..» cuando el autor o el título ya terminan en punto."""

    def test_ficha_no_repite_el_punto(self):
        crear_planta("salvia", [{"autor": "Yánez, D.", "titulo": "Estudio de campo.", "url": "https://ejemplo.org/s"}])
        self.client.force_login(crear_cuenta("lectora_puntos"))

        respuesta = self.client.get(reverse("catalogo:detalle_planta", args=["salvia"]))

        self.assertContains(respuesta, "Yánez, D. ")
        self.assertContains(respuesta, "Estudio de campo</a>.")
        self.assertNotRegex(respuesta.content.decode(), r"[^.]\.\.[^.]")
