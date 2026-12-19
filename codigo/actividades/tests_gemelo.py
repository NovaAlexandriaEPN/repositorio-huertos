"""Gemelo digital del huerto (HU-023): suelo, cerca, agua, zonas por diseño y plantas por estado."""
import re
from datetime import timedelta
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.template import Context, Template
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone, translation

from catalogo.models import OpcionHuerto
from comunidades.models import Huerto
from comunidades.servicios import configurar_huerto, crear_comunidad
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes
from supervision import servicios as supervision

from . import servicios
from .templatetags import gemelo as tag

ESTADOS_PLANTA = ("planeada", "sembrada", "creciendo", "cosechada", "secando", "empacada")
NO_ESTANDAR = ("\u2014", "\u2013", "\u2026", "\u00d7")  # raya, guion corto, elipsis y signo por


def tarjeta(nombre, estado="planeada"):
    """Lo mínimo que el gemelo lee de una tarjeta de obtener_resumen_huerto."""
    return {"nombre": nombre, "estado": estado, "etapa": estado.capitalize()}


class GemeloBase(TestCase):
    """Un huerto real, configurado con los servicios; cada prueba cambia lo que necesita."""

    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        cls.opciones = {
            categoria: list(OpcionHuerto.objects.filter(categoria=categoria).order_by("pk"))
            for categoria in OpcionHuerto.Categoria.values
        }
        cls.por_codigo = {o.codigo: o for o in OpcionHuerto.objects.all()}
        cls.responsable = responsable = con_aceptaciones_vigentes(Usuario.objects.create_user(
            username="resp_gemelo", password="ClaveDePrueba_2026!", nombre_completo="Responsable Gemelo",
            fecha_nacimiento=timezone.localdate() - timedelta(days=7000)))
        crear_comunidad(actor=responsable, nombre="Huerto Gemelo", tipo="barrio", contacto_nombre="Responsable",
                        contacto_telefono="0990000000", contacto_correo="ficticio@example.com")
        cls.huerto = configurar_huerto(
            actor=responsable, provincia="Pichincha", parroquia="Prueba", direccion="Ficticia", area_m2=10,
            disenos=[cls.por_codigo["diseno-tierra"]], cerca=cls.por_codigo["cerca-viva"],
            suelo=cls.por_codigo["suelo-arcilloso"], fuente_agua=cls.por_codigo["agua-rio"],
            abonos=[cls.opciones["abono"][0]])

    def disenos(self, *codigos):
        self.huerto.disenos.set([self.por_codigo[c] for c in codigos])

    def contexto(self, tarjetas=None):
        return tag.gemelo(self.huerto, tarjetas)

    def html(self, tarjetas=None, huerto=None):
        plantilla = Template("{% load gemelo %}{% gemelo huerto tarjetas %}")
        return plantilla.render(Context({"huerto": huerto or self.huerto, "tarjetas": tarjetas}))


class CatalogoConEstiloTests(GemeloBase):
    def test_cada_opcion_del_catalogo_tiene_su_estilo(self):
        tablas = {"suelo": tag.SUELOS, "cerca": tag.CERCAS, "agua": tag.AGUAS, "diseno": tag.DISENOS}
        for categoria, tabla in tablas.items():
            for opcion in self.opciones[categoria]:
                with self.subTest(codigo=opcion.codigo):
                    self.assertIn(opcion.codigo, tabla,
                                  "Una opción nueva del catálogo necesita su estilo en el gemelo.")

    def test_suelos_cercas_y_aguas_se_ven_distintos(self):
        self.assertEqual(len({s["textura"] for s in tag.SUELOS.values()}), len(tag.SUELOS))
        self.assertEqual(len({c["tipo"] for c in tag.CERCAS.values()}), len(tag.CERCAS))
        self.assertEqual(len({a["forma"] for a in tag.AGUAS.values()}), len(tag.AGUAS))

    def test_opciones_desconocidas_usan_el_estilo_neutro(self):
        rara = OpcionHuerto(codigo="suelo-volcanico", categoria="suelo", nombre="Volcánico")
        self.assertEqual(tag.estilo_suelo(rara)["textura"], "")
        self.assertEqual(tag.estilo_cerca(None)["tipo"], tag.CERCA_NEUTRA["tipo"])
        self.assertEqual(tag.estilo_agua(None)["forma"], "gota")


class SueloCercaYAguaTests(GemeloBase):
    def test_dibuja_el_suelo_la_cerca_y_el_agua_configurados(self):
        html = self.html()
        self.assertIn(tag.SUELOS["suelo-arcilloso"]["color"], html)
        self.assertIn(tag.SUELOS["suelo-arcilloso"]["lado"], html)  # grosor de la tierra
        self.assertIn(f'fill="{tag.CERCAS["cerca-viva"]["color"]}"', html)
        self.assertIn("cerca-pieza", html)
        self.assertIn("agua-rio", html)
        self.assertIn("Fuente de agua: río", html)

    def test_cada_cerca_se_arma_con_sus_piezas(self):
        anteriores = set()
        for opcion in self.opciones["cerca"]:
            with self.subTest(codigo=opcion.codigo):
                self.huerto.cerca = opcion
                piezas = [p for p in self.contexto()["piezas"] if p.get("clase") == "cerca-pieza"]
                self.assertTrue(piezas)
                firma = tuple(sorted({p["tipo"] for p in piezas})) + (len(piezas),)
                self.assertNotIn(firma, anteriores)
                anteriores.add(firma)

    def test_cada_fuente_de_agua_cambia_el_icono(self):
        for opcion in self.opciones["agua"]:
            with self.subTest(codigo=opcion.codigo):
                self.huerto.fuente_agua = opcion
                html = self.html()
                self.assertIn(f'agua-{tag.AGUAS[opcion.codigo]["forma"]}', html)
                self.assertIn(f"Fuente de agua: {opcion.nombre.lower()}", html)


class ZonasPorDisenoTests(GemeloBase):
    def test_una_zona_por_diseno_en_orden_fijo(self):
        self.disenos("diseno-piso", "diseno-tierra", "diseno-colgante", "diseno-vertical")
        zonas = self.contexto()["zonas"]
        self.assertEqual([z["forma"] for z in zonas], ["tierra", "vertical", "colgante", "piso"])
        html = self.html()
        for forma in ("tierra", "vertical", "colgante", "piso"):
            self.assertIn(f"zona-{forma}", html)
            self.assertEqual(html.count(f">{forma.capitalize()}</text>"), 1)  # su rótulo

    def test_las_zonas_no_se_cruzan_y_caben_en_el_dibujo(self):
        for cantidad in range(1, 5):
            codigos = ["diseno-tierra", "diseno-vertical", "diseno-colgante", "diseno-piso"][:cantidad]
            with self.subTest(zonas=cantidad):
                self.disenos(*codigos)
                contexto = self.contexto([tarjeta(f"Planta {n}") for n in range(cantidad * 2)])
                zonas = contexto["zonas"]
                self.assertEqual(len(zonas), cantidad)
                for i, una in enumerate(zonas):
                    for otra in zonas[i + 1:]:
                        separadas = (una["u1"] <= otra["u0"] or otra["u1"] <= una["u0"]
                                     or una["v1"] <= otra["v0"] or otra["v1"] <= una["v0"])
                        self.assertTrue(separadas, f'{una["nombre"]} y {otra["nombre"]} se cruzan')
                    self.assertGreaterEqual(min(una["u0"], una["v0"]), tag.MARGEN)
                    self.assertLessEqual(una["u1"], contexto["terreno_ancho"] - tag.MARGEN)
                    self.assertLessEqual(una["v1"], contexto["terreno_fondo"] - tag.MARGEN)
                    self.assertGreaterEqual(una["v0"], tag.MARGEN + tag.AGUA_FONDO)  # el agua va detrás

    def test_distintos_disenos_dan_dibujos_distintos(self):
        self.disenos("diseno-tierra")
        solo_tierra = self.html([tarjeta("Menta")])
        self.disenos("diseno-vertical", "diseno-colgante")
        vertical_y_colgante = self.html([tarjeta("Menta")])
        self.assertNotEqual(solo_tierra, vertical_y_colgante)
        self.assertIn("zona-tierra", solo_tierra)
        self.assertNotIn("zona-tierra", vertical_y_colgante)

    def test_sin_diseno_una_zona_neutra_recibe_las_plantas(self):
        self.huerto.disenos.clear()
        zonas = self.contexto([tarjeta("Menta"), tarjeta("Ruda")])["zonas"]
        self.assertEqual(len(zonas), 1)
        self.assertEqual(zonas[0]["nombre"], "Sin diseño elegido")
        self.assertEqual(len(zonas[0]["plantas"]), 2)
        descripcion = self.contexto([tarjeta("Menta")])["descripcion"]
        self.assertIn("Zona sin diseño elegido, un espacio de cultivo sin estructura: Menta (planeada).", descripcion)

    def test_planta_sin_estado_no_deja_parentesis_vacios(self):
        descripcion = self.contexto([{"nombre": "Menta", "estado": ""}])["descripcion"]
        self.assertIn("Menta (sin estado)", descripcion)
        self.assertNotIn("()", descripcion)


class PlantasPorEstadoTests(GemeloBase):
    def test_las_plantas_se_reparten_entre_las_zonas_en_orden(self):
        self.disenos("diseno-tierra", "diseno-vertical")
        nombres = ["Albahaca", "Cedrón", "Manzanilla", "Menta", "Ruda"]
        zonas = self.contexto([tarjeta(n) for n in nombres])["zonas"]
        self.assertEqual([p["nombre"] for p in zonas[0]["plantas"]], ["Albahaca", "Manzanilla", "Ruda"])
        self.assertEqual([p["nombre"] for p in zonas[1]["plantas"]], ["Cedrón", "Menta"])

    def test_cada_estado_tiene_color_forma_y_texto_propios(self):
        self.assertEqual(len({tag.ESTADOS[e]["color"] for e in ESTADOS_PLANTA}), 6)
        self.assertEqual(len({tag.ESTADOS[e]["forma"] for e in ESTADOS_PLANTA}), 6)
        html = self.html([tarjeta(f"Planta {e}", e) for e in ESTADOS_PLANTA])
        for estado in ESTADOS_PLANTA:
            with self.subTest(estado=estado):
                self.assertIn(f"estado-{estado}", html)
                self.assertIn(f">{estado.capitalize()}</text>", html)
                self.assertIn(f"<title>Planta {estado}: {estado}</title>", html)

    def test_un_cambio_de_estado_cambia_el_dibujo(self):
        antes = self.html([tarjeta("Menta", "sembrada")])
        despues = self.html([tarjeta("Menta", "creciendo")])
        self.assertNotEqual(antes, despues)

    def test_los_colores_son_los_de_estilos_css(self):
        css = (Path(settings.BASE_DIR) / "static" / "css" / "estilos.css").read_text(encoding="utf-8")
        for estado in ESTADOS_PLANTA:
            with self.subTest(estado=estado):
                color = re.search(rf"--estado-{estado}:\s*(#[0-9a-fA-F]{{6}})", css).group(1)
                fondo = re.search(rf"--estado-{estado}-fondo:\s*(#[0-9a-fA-F]{{6}})", css).group(1)
                self.assertEqual(tag.ESTADOS[estado]["color"].lower(), color.lower())
                self.assertEqual(tag.ESTADOS[estado]["fondo"].lower(), fondo.lower())

    def test_estado_desconocido_no_rompe_el_dibujo(self):
        html = self.html([{"nombre": "Menta", "estado": "rara"}])
        self.assertIn("estado-rara", html)
        self.assertIn(tag.ESTADO_NEUTRO["color"], html)

    def test_nombre_largo_se_acorta_con_tres_puntos(self):
        planta = tag.estilo_planta(tarjeta("Hierba luisa de monte"))
        self.assertLessEqual(len(planta["nombre_corto"]), tag.NOMBRE_MAXIMO + 2)
        self.assertTrue(planta["nombre_corto"].endswith("..."))
        self.assertEqual(planta["nombre"], "Hierba luisa de monte")

    def test_muchas_plantas_agrandan_el_dibujo_sin_salirse_de_la_zona(self):
        self.disenos("diseno-tierra", "diseno-vertical", "diseno-colgante", "diseno-piso")
        pocas = self.contexto([tarjeta(f"Planta {n}") for n in range(4)])
        muchas = self.contexto([tarjeta(f"Planta {n}") for n in range(20)])
        self.assertGreater(muchas["alto"], pocas["alto"])
        self.assertGreater(muchas["ancho"], pocas["ancho"])
        for zona in muchas["zonas"]:
            for planta in zona["plantas"]:
                self.assertGreaterEqual(planta["u"] - tag.CELDA / 2, zona["u0"])
                self.assertLessEqual(planta["u"] + tag.CELDA / 2, zona["u1"])
                self.assertGreaterEqual(planta["v"] - tag.CELDA / 2, zona["v0"])
                self.assertLessEqual(planta["v"] + tag.CELDA / 2, zona["v1"])

    def test_las_plantas_se_dibujan_de_atras_hacia_adelante(self):
        self.disenos("diseno-tierra")
        piezas = [p for p in self.contexto([tarjeta(f"Planta {n}") for n in range(6)])["piezas"]
                  if p["tipo"] == "planta"]
        profundidades = [p["u"] + p["v"] for p in piezas]
        self.assertEqual(profundidades, sorted(profundidades))

    def test_cada_diseno_ubica_la_planta_a_su_manera(self):
        formas = {}
        for codigo in ("diseno-tierra", "diseno-vertical", "diseno-colgante", "diseno-piso"):
            self.disenos(codigo)
            planta = next(p for p in self.contexto([tarjeta("Menta")])["piezas"] if p["tipo"] == "planta")
            formas[codigo] = (planta["alzado"], planta["maceta"], planta["hilo"])
        self.assertIsNotNone(formas["diseno-colgante"][2])  # cuelga de la pérgola
        self.assertTrue(formas["diseno-piso"][1])           # va en maceta
        self.assertEqual(len(set(formas.values())), 3)      # tierra y vertical solo cambian la estructura

    def test_sin_plantas_muestra_el_aviso(self):
        self.assertIn("Sin plantas elegidas", self.html([]))
        self.assertNotIn("Sin plantas elegidas", self.html([tarjeta("Menta")]))


class DescripcionYConsultasTests(GemeloBase):
    def test_la_descripcion_resume_todo_el_huerto(self):
        self.disenos("diseno-tierra", "diseno-vertical")
        descripcion = self.contexto([tarjeta("Menta", "creciendo"), tarjeta("Ruda", "planeada")])["descripcion"]
        self.assertIn("Suelo arcilloso", descripcion)
        self.assertIn("Cerca viva", descripcion)
        self.assertIn("Fuente de agua río: una corriente de agua al fondo del terreno.", descripcion)
        self.assertIn("2 zonas de diseño, 2 plantas.", descripcion)
        self.assertIn("Zona tierra, un cantero de madera con surcos: Menta (creciendo).", descripcion)
        self.assertIn("Zona vertical, una plataforma con un estante de repisas: Ruda (planeada).", descripcion)
        for caracter in NO_ESTANDAR:
            self.assertNotIn(caracter, descripcion)

    def test_la_descripcion_dice_lo_mismo_que_el_dibujo(self):
        """Cada zona del dibujo aparece en la descripción con exactamente las plantas que tiene dibujadas."""
        self.disenos("diseno-tierra", "diseno-vertical", "diseno-colgante", "diseno-piso")
        estados = ["planeada", "sembrada", "creciendo", "cosechada", "secando", "empacada"]
        nombres = ["Albahaca", "Cedrón", "Hierba luisa de monte", "Manzanilla", "Menta", "Ruda", "Toronjil"]
        contexto = self.contexto([tarjeta(n, estados[i % 6]) for i, n in enumerate(nombres)])
        descripcion = contexto["descripcion"]
        oraciones = {o.split(",")[0]: o for o in descripcion.split(". ") if o.startswith("Zona ")}
        self.assertEqual(len(oraciones), len(contexto["zonas"]))
        for zona in contexto["zonas"]:
            oracion = oraciones[f"Zona {zona['nombre'].lower()}"]
            self.assertIn(zona["aspecto"], oracion)
            dibujadas = [p for p in contexto["piezas"] if p["tipo"] == "planta"
                         and zona["u0"] <= p["u"] <= zona["u1"] and zona["v0"] <= p["v"] <= zona["v1"]]
            self.assertEqual(len(dibujadas), len(zona["plantas"]))
            for planta in dibujadas:
                self.assertIn(f"{planta['nombre']} ({planta['etapa'].lower()})", oracion)
        # El nombre completo va en la descripción aunque el dibujo lo acorte.
        self.assertIn("Hierba luisa de monte", descripcion)

    def test_zona_sin_plantas_y_huerto_sin_plantas(self):
        self.disenos("diseno-tierra", "diseno-piso")
        descripcion = self.contexto([tarjeta("Menta")])["descripcion"]
        self.assertIn("Zona piso, un piso de baldosas con las plantas en macetas: sin plantas.", descripcion)
        vacio = self.contexto([])["descripcion"]
        self.assertIn("2 zonas de diseño, todavía sin plantas elegidas.", vacio)
        self.assertIn("Zona tierra, un cantero de madera con surcos: sin plantas.", vacio)

    def test_enumerar_une_con_comas_y_la_ultima_con_y(self):
        self.assertEqual(tag.enumerar([]), "")
        self.assertEqual(tag.enumerar(["a"]), "a")
        self.assertEqual(tag.enumerar(["a", "b"]), "a y b")
        self.assertEqual(tag.enumerar(["a", "b", "c"]), "a, b y c")


class LeyendaTests(GemeloBase):
    def test_la_leyenda_explica_los_seis_estados_con_icono_y_texto(self):
        html = self.html([tarjeta("Menta", "creciendo")])
        leyenda = html[html.index("<figcaption"):html.index("</figcaption>")]
        prefijo = f"gemelo-{self.huerto.pk}"
        for estado in ESTADOS_PLANTA:
            with self.subTest(estado=estado):
                forma = tag.ESTADOS[estado]["forma"]
                self.assertIn(f'href="#{prefijo}-icono-{forma}"', leyenda)
                self.assertIn(f"estado-{estado}", leyenda)          # etiqueta de estado del sitio
                self.assertIn(f">{estado.capitalize()}</span>", leyenda)
        posiciones = [leyenda.index(f">{e.capitalize()}</span>") for e in ESTADOS_PLANTA]
        self.assertEqual(posiciones, sorted(posiciones))  # en orden de avance

    def test_el_dibujo_y_la_leyenda_usan_los_mismos_iconos(self):
        html = self.html([tarjeta(f"Planta {e}", e) for e in ESTADOS_PLANTA])
        dibujo = html[:html.index("</svg>")]
        prefijo = f"gemelo-{self.huerto.pk}"
        for estado in ESTADOS_PLANTA:
            forma = tag.ESTADOS[estado]["forma"]
            self.assertIn(f'<symbol id="{prefijo}-icono-{forma}"', dibujo)
            self.assertIn(f'href="#{prefijo}-icono-{forma}"', dibujo)

    def test_la_leyenda_muestra_la_configuracion_dibujada(self):
        self.disenos("diseno-tierra", "diseno-colgante")
        html = self.html()
        leyenda = html[html.index("<figcaption"):html.index("</figcaption>")]
        self.assertIn("Arcilloso: tierra rojiza que se agrieta al secarse.", leyenda)
        self.assertIn("Viva: arbustos y plantas que crecen alrededor.", leyenda)
        self.assertIn("Río: una corriente de agua al fondo del terreno.", leyenda)
        self.assertIn("Tierra: un cantero de madera con surcos.", leyenda)
        self.assertIn("Colgante: una pérgola de la que cuelgan las plantas.", leyenda)
        self.assertIn("solo para dibujarlas", leyenda)

    def test_los_iconos_de_la_leyenda_no_se_leen_dos_veces(self):
        html = self.html()
        leyenda = html[html.index("<figcaption"):html.index("</figcaption>")]
        self.assertEqual(leyenda.count("<svg"), leyenda.count('aria-hidden="true"'))

    def test_titulo_y_descripcion_van_en_el_svg(self):
        html = self.html([tarjeta("Menta")])
        self.assertIn('role="img"', html)
        self.assertIn("<title id=\"gemelo-", html)
        self.assertIn("<desc id=\"gemelo-", html)
        self.assertIn("Gemelo digital del huerto de Huerto Gemelo", html)

    def test_el_dibujo_no_usa_animaciones_ni_javascript(self):
        """El gemelo digital se dibuja en SVG y HTML estático, sin JavaScript ni animaciones."""
        self.disenos("diseno-tierra", "diseno-vertical", "diseno-colgante", "diseno-piso")
        html = self.html([tarjeta(f"Planta {e}", e) for e in ESTADOS_PLANTA])
        self.assertIsNone(re.search(r"<script\b", html, re.IGNORECASE))
        self.assertIsNone(re.search(r"<(?:animate|animateTransform|animateMotion|set)\b", html, re.IGNORECASE))
        self.assertIsNone(re.search(r"\bon[a-z]+\s*=", html, re.IGNORECASE))
        self.assertIsNone(re.search(r"javascript:", html, re.IGNORECASE))

    def test_las_medidas_usan_punto_decimal_aunque_el_sitio_este_en_espanol(self):
        self.disenos("diseno-tierra", "diseno-vertical", "diseno-colgante")
        with translation.override("es"):
            html = self.html([tarjeta(f"Planta {n}") for n in range(7)])
        self.assertRegex(html, r'cx="\d+\.\d+"')
        atributos = r"(?:x|y|cx|cy|x1|y1|x2|y2|width|height|transform|viewBox|patternTransform)"
        self.assertIsNone(re.search(atributos + r'="[^"]*\d,\d', html))
        for puntos in re.findall(r'points="([^"]+)"', html):
            for par in puntos.split():
                self.assertRegex(par, r"^-?\d+\.\d,-?\d+\.\d$")

    def test_sin_consultas_si_la_vista_precarga_el_huerto(self):
        huerto = (
            Huerto.objects.select_related("comunidad", "cerca", "suelo", "fuente_agua")
            .prefetch_related("disenos").get(pk=self.huerto.pk)
        )
        with self.assertNumQueries(0):
            self.html([tarjeta("Menta", "creciendo")], huerto=huerto)


class PantallasTests(GemeloBase):
    """El gemelo aparece en «Mi huerto» y en la ficha MSP, sin consultas propias (D3-04)."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.huerto.disenos.set([cls.por_codigo["diseno-tierra"], cls.por_codigo["diseno-colgante"]])
        cls.msp = con_aceptaciones_vigentes(Usuario.objects.create_user(
            username="msp_gemelo", password="ClaveDePrueba_2026!", nombre_completo="Supervisora Gemelo",
            fecha_nacimiento=timezone.localdate() - timedelta(days=9000), es_msp=True))

    def test_mi_huerto_muestra_el_gemelo_encima_de_las_tarjetas(self):
        self.client.force_login(self.responsable)
        respuesta = self.client.get(reverse("actividades:inicio_huerto_virtual", args=[self.huerto.pk]))
        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.content.decode()
        self.assertEqual(html.count('class="gemelo-dibujo"'), 1)
        self.assertIn("Leyenda del gemelo", html)
        self.assertIn("Gemelo digital del huerto de Huerto Gemelo", html)
        self.assertLess(html.index('class="gemelo-dibujo"'), html.index('id="titulo-plantas"'))

    def test_la_ficha_msp_muestra_el_gemelo(self):
        self.client.force_login(self.msp)
        respuesta = self.client.get(reverse("supervision:ficha_huerto", args=[self.huerto.pk]))
        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.content.decode()
        self.assertEqual(html.count('class="gemelo-dibujo"'), 1)
        self.assertIn("Zona colgante, una pérgola de la que cuelgan las plantas", html)
        self.assertNotIn("D3 (Doménica)", html)

    def test_quien_no_es_de_la_comunidad_no_ve_el_gemelo(self):
        ajeno = con_aceptaciones_vigentes(Usuario.objects.create_user(
            username="ajeno_gemelo", password="ClaveDePrueba_2026!", nombre_completo="Persona Ajena",
            fecha_nacimiento=timezone.localdate() - timedelta(days=7000)))
        self.client.force_login(ajeno)
        respuesta = self.client.get(reverse("actividades:inicio_huerto_virtual", args=[self.huerto.pk]))
        self.assertNotEqual(respuesta.status_code, 200)
        self.assertNotIn("gemelo-dibujo", respuesta.content.decode())

    def test_mi_huerto_trae_la_configuracion_para_que_el_gemelo_no_consulte(self):
        resumen = servicios.obtener_resumen_huerto(self.huerto, self.responsable)
        with self.assertNumQueries(0):
            self.html(resumen["tarjetas"], huerto=resumen["huerto"])

    def test_la_ficha_msp_trae_la_configuracion_para_que_el_gemelo_no_consulte(self):
        ficha = supervision.ficha_huerto(self.msp, self.huerto.pk)
        with self.assertNumQueries(0):
            self.html(ficha["tarjetas"], huerto=ficha["huerto"])


class CombinacionesTests(GemeloBase):
    """Suelo, cerca, agua, diseños y estados probados juntos, no solo uno por uno (CP-22)."""

    GRUPOS_DE_DISENOS = (
        (),
        ("diseno-tierra",),
        ("diseno-vertical", "diseno-piso"),
        ("diseno-colgante", "diseno-tierra", "diseno-piso"),
        ("diseno-tierra", "diseno-vertical", "diseno-colgante", "diseno-piso"),
    )

    def test_cada_suelo_con_cada_cerca_da_un_dibujo_distinto(self):
        vistos = set()
        for suelo in self.opciones["suelo"]:
            for cerca in self.opciones["cerca"]:
                with self.subTest(suelo=suelo.codigo, cerca=cerca.codigo):
                    self.huerto.suelo, self.huerto.cerca = suelo, cerca
                    html = self.html([tarjeta("Menta", "creciendo")])
                    self.assertIn(f'fill="{tag.SUELOS[suelo.codigo]["color"]}"', html)
                    self.assertIn("cerca-pieza", html)
                    self.assertIn(f"Suelo {suelo.nombre.lower()}: {tag.SUELOS[suelo.codigo]['aspecto']}.", html)
                    self.assertIn(f"Cerca {cerca.nombre.lower()}: {tag.CERCAS[cerca.codigo]['aspecto']}.", html)
                    self.assertNotIn(html, vistos)
                    vistos.add(html)
        self.assertEqual(len(vistos), len(self.opciones["suelo"]) * len(self.opciones["cerca"]))

    def test_disenos_agua_y_estados_combinados_se_dibujan_y_describen_igual(self):
        for indice, grupo in enumerate(self.GRUPOS_DE_DISENOS):
            for cantidad in (0, 1, 6, 9):
                with self.subTest(disenos=grupo, plantas=cantidad):
                    if grupo:
                        self.disenos(*grupo)
                    else:
                        self.huerto.disenos.clear()
                    agua = self.opciones["agua"][indice % len(self.opciones["agua"])]
                    self.huerto.fuente_agua = agua
                    tarjetas = [tarjeta(f"Planta {n}", ESTADOS_PLANTA[(n + indice) % 6]) for n in range(cantidad)]
                    contexto = self.contexto(tarjetas)
                    html = self.html(tarjetas)
                    descripcion = contexto["descripcion"]

                    self.assertEqual(len(contexto["zonas"]), max(1, len(grupo)))
                    for codigo in grupo:
                        self.assertIn(f"zona-{tag.DISENOS[codigo]['forma']}", html)
                    self.assertIn(f"agua-{tag.AGUAS[agua.codigo]['forma']}", html)
                    self.assertIn(f"Fuente de agua {agua.nombre.lower()}", descripcion)

                    dibujadas = [p for p in contexto["piezas"] if p["tipo"] == "planta"]
                    self.assertEqual(sorted(p["nombre"] for p in dibujadas), sorted(t["nombre"] for t in tarjetas))
                    for estado in ESTADOS_PLANTA:
                        esperadas = sum(t["estado"] == estado for t in tarjetas)
                        self.assertEqual(html.count(f'class="gemelo-planta estado-{estado}"'), esperadas)
                    for planta in tarjetas:
                        self.assertIn(f"{planta['nombre']} ({planta['estado']})", descripcion)
                    if cantidad:
                        self.assertNotIn("Sin plantas elegidas", html)
                    else:
                        self.assertIn("Sin plantas elegidas", html)
