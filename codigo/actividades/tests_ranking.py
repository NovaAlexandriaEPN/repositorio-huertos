"""Rankings nacional y de la comunidad (HU-020): validación, empates, anulaciones y consultas acotadas."""
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from catalogo.models import OpcionHuerto
from comunidades.models import Huerto
from comunidades.servicios import configurar_huerto, crear_comunidad, unirse_comunidad
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import servicios
from .models import Actividad

Tipo = Actividad.Tipo
# Tres actividades generales de 10 puntos cada una: sirven para armar puntajes de 0, 10, 20 y 30.
GENERALES = (Tipo.PREPARACION, Tipo.DISENO, Tipo.RITUAL)


class RankingBase(TestCase):
    """Arma comunidades, huertos y actividades reales con los servicios de la aplicación."""

    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        cls.opciones = {c: OpcionHuerto.objects.filter(categoria=c).first() for c in OpcionHuerto.Categoria.values}
        cls.base = timezone.now().replace(second=0, microsecond=0) - timedelta(days=30)

    def cuenta(self, nombre, **extra):
        return con_aceptaciones_vigentes(Usuario.objects.create_user(
            username=nombre, password="ClaveDePrueba_2026!", nombre_completo=nombre.capitalize(),
            fecha_nacimiento=timezone.localdate() - timedelta(days=7000), **extra))

    def comunidad(self, nombre, generales=0, estado="validado", provincia="Pichincha"):
        """Crea una comunidad con huerto; el responsable registra `generales` actividades de 10 puntos."""
        responsable = self.cuenta(f"resp_{nombre.lower().replace(' ', '_')}")
        crear_comunidad(actor=responsable, nombre=nombre, tipo="barrio", contacto_nombre="Responsable",
                        contacto_telefono="0990000000", contacto_correo="ficticio@example.com")
        huerto = configurar_huerto(
            actor=responsable, provincia=provincia, parroquia="Prueba", direccion="Ficticia", area_m2=10,
            disenos=[self.opciones["diseno"]], cerca=self.opciones["cerca"], suelo=self.opciones["suelo"],
            fuente_agua=self.opciones["agua"], abonos=[self.opciones["abono"]])
        for dias, tipo in enumerate(GENERALES[:generales]):
            self.registrar(huerto, responsable, tipo, dias)
        # El estado de validación no se edita por formulario: lo cambia el MSP (B1).
        Huerto.objects.filter(pk=huerto.pk).update(validacion_estado=estado)
        huerto.refresh_from_db()
        return huerto, responsable

    def registrar(self, huerto, usuario, tipo, dias=0):
        return servicios.registrar_actividad(huerto, usuario, tipo, self.base + timedelta(days=dias))[0]

    def miembro(self, huerto, nombre):
        usuario = self.cuenta(nombre)
        unirse_comunidad(actor=usuario, codigo_invitacion=huerto.comunidad.codigo_invitacion)
        return usuario

    def tabla(self, filas):
        return [(f["puesto"], f["comunidad"], f["puntos"]) for f in filas]

    def consultas(self, funcion):
        with CaptureQueriesContext(connection) as capturadas:
            funcion()
        return len(capturadas)


class RankingNacionalTests(RankingBase):
    def test_solo_aparecen_los_huertos_validados(self):
        self.comunidad("Validada", 1)
        self.comunidad("Pendiente", 3, estado="pendiente")
        self.comunidad("Rechazada", 3, estado="rechazado")
        self.assertEqual(self.tabla(servicios.ranking_nacional()), [(1, "Validada", 10)])

    def test_sin_huertos_validados_el_ranking_esta_vacio(self):
        self.comunidad("Pendiente", 2, estado="pendiente")
        self.assertEqual(servicios.ranking_nacional(), [])

    def test_un_huerto_que_deja_de_estar_validado_desaparece(self):
        huerto, _ = self.comunidad("Cambiante", 2)
        self.assertEqual(len(servicios.ranking_nacional()), 1)
        Huerto.objects.filter(pk=huerto.pk).update(validacion_estado="rechazado")
        self.assertEqual(servicios.ranking_nacional(), [])

    def test_los_empates_comparten_puesto_y_se_ordenan_por_nombre(self):
        self.comunidad("Beta", 2)
        self.comunidad("Alfa", 2)
        self.comunidad("Gamma", 1)
        self.assertEqual(self.tabla(servicios.ranking_nacional()),
                         [(1, "Alfa", 20), (1, "Beta", 20), (3, "Gamma", 10)])

    def test_tres_empatados_y_el_siguiente_salta_al_cuarto_puesto(self):
        for nombre in ("Uno", "Dos", "Tres"):
            self.comunidad(nombre, 2)
        self.comunidad("Cuatro", 1)
        self.assertEqual([f["puesto"] for f in servicios.ranking_nacional()], [1, 1, 1, 4])

    def test_un_huerto_validado_sin_actividades_aparece_con_cero_puntos(self):
        self.comunidad("Con puntos", 1)
        self.comunidad("Sin puntos", 0)
        self.assertEqual(self.tabla(servicios.ranking_nacional()), [(1, "Con puntos", 10), (2, "Sin puntos", 0)])

    def test_una_anulacion_recalcula_puntos_orden_y_empates(self):
        lider, responsable = self.comunidad("Lider", 3)
        self.comunidad("Segunda", 2)
        self.assertEqual(self.tabla(servicios.ranking_nacional()), [(1, "Lider", 30), (2, "Segunda", 20)])
        ultima = Actividad.objects.filter(huerto=lider).order_by("fecha", "id").last()
        servicios.anular_actividad(ultima.pk, responsable, "Registro equivocado")
        # Con 20 puntos cada una, ahora empatan.
        self.assertEqual(self.tabla(servicios.ranking_nacional()), [(1, "Lider", 20), (1, "Segunda", 20)])
        primera = Actividad.objects.filter(huerto=lider, estado=Actividad.Estado.ACTIVA).order_by("fecha", "id").last()
        servicios.anular_actividad(primera.pk, responsable, "Otro registro equivocado")
        self.assertEqual(self.tabla(servicios.ranking_nacional()), [(1, "Segunda", 20), (2, "Lider", 10)])

    def test_cada_fila_expone_solo_datos_de_la_comunidad(self):
        self.comunidad("Publica", 1, provincia="Azuay")
        fila = servicios.ranking_nacional()[0]
        self.assertEqual(set(fila), {"puesto", "comunidad_id", "comunidad", "provincia", "puntos"})
        self.assertEqual(fila["provincia"], "Azuay")

    def test_una_sola_consulta_con_2_y_con_10_comunidades(self):
        for indice in range(2):
            self.comunidad(f"Comunidad {indice:02d}", 1)
        with self.assertNumQueries(1):
            self.assertEqual(len(servicios.ranking_nacional()), 2)
        for indice in range(2, 10):
            self.comunidad(f"Comunidad {indice:02d}", 1)
        with self.assertNumQueries(1):
            self.assertEqual(len(servicios.ranking_nacional()), 10)


class RankingComunidadTests(RankingBase):
    def filas(self, usuario):
        return [(f["puesto"], f["nombre"], f["puntos"]) for f in servicios.ranking_de_comunidad(usuario)["filas"]]

    def test_cada_miembro_suma_solo_sus_propias_actividades(self):
        huerto, responsable = self.comunidad("Los Andes")
        beto = self.miembro(huerto, "beto")
        carla = self.miembro(huerto, "carla")
        self.registrar(huerto, responsable, Tipo.PREPARACION, 0)
        self.registrar(huerto, beto, Tipo.DISENO, 1)
        self.registrar(huerto, carla, Tipo.RITUAL, 2)
        self.assertEqual(self.filas(responsable), [(1, "Beto", 10), (1, "Carla", 10), (1, "Resp_los_andes", 10)])

    def test_los_empates_comparten_puesto_y_el_siguiente_salta(self):
        huerto, responsable = self.comunidad("Empate", 2)
        beto = self.miembro(huerto, "beto")
        self.miembro(huerto, "carla")
        self.registrar(huerto, beto, Tipo.RITUAL, 3)
        self.assertEqual(self.filas(responsable), [(1, "Resp_empate", 20), (2, "Beto", 10), (3, "Carla", 0)])

    def test_el_nivel_sale_de_los_puntos_y_del_nombramiento(self):
        huerto, responsable = self.comunidad("Niveles")
        oficial = self.miembro(huerto, "oficial")
        maestra = self.miembro(huerto, "maestra")
        actividad_oficial = self.registrar(huerto, oficial, Tipo.PREPARACION, 0)
        actividad_maestra = self.registrar(huerto, maestra, Tipo.DISENO, 1)
        # Llegar a 100 puntos exige un ciclo completo de siembra: se fijan para probar solo el nivel.
        Actividad.objects.filter(pk__in=[actividad_oficial.pk, actividad_maestra.pk]).update(puntos=100)
        servicios.nombrar_maestro(huerto, responsable, huerto.comunidad.miembros.get(usuario=maestra),
                                  "Guía del huerto", maestro_esperado_id=None)
        filas = {f["nombre"]: f for f in servicios.ranking_de_comunidad(responsable)["filas"]}
        self.assertEqual(filas["Oficial"]["nivel"]["nombre"], "Oficial")
        self.assertEqual(filas["Maestra"]["nivel"]["nombre"], "Maestro")
        self.assertTrue(filas["Maestra"]["es_maestro"])
        self.assertEqual(filas["Resp_niveles"]["nivel"]["nombre"], "Aprendiz")
        self.assertTrue(filas["Resp_niveles"]["es_responsable"])

    def test_una_anulacion_recalcula_los_puntos_y_el_orden(self):
        huerto, responsable = self.comunidad("Anula")
        beto = self.miembro(huerto, "beto")
        self.registrar(huerto, responsable, Tipo.PREPARACION, 0)
        diseno = self.registrar(huerto, beto, Tipo.DISENO, 1)
        self.registrar(huerto, beto, Tipo.RITUAL, 2)
        self.assertEqual(self.filas(responsable), [(1, "Beto", 20), (2, "Resp_anula", 10)])
        servicios.anular_actividad(diseno.pk, responsable, "Registro equivocado")
        self.assertEqual(self.filas(responsable), [(1, "Beto", 10), (1, "Resp_anula", 10)])

    def test_las_anuladas_no_suman_aunque_conserven_su_autor(self):
        huerto, responsable = self.comunidad("Historial")
        actividad = self.registrar(huerto, responsable, Tipo.PREPARACION)
        servicios.anular_actividad(actividad.pk, responsable, "Prueba")
        self.assertEqual(self.filas(responsable), [(1, "Resp_historial", 0)])

    def test_solo_se_ve_la_propia_comunidad(self):
        huerto, responsable = self.comunidad("Propia", 1)
        otro_huerto, otro_responsable = self.comunidad("Ajena", 3)
        self.miembro(otro_huerto, "ajeno")
        datos = servicios.ranking_de_comunidad(responsable)
        self.assertEqual(datos["comunidad"], huerto.comunidad)
        self.assertEqual([f["nombre"] for f in datos["filas"]], ["Resp_propia"])
        self.assertEqual(servicios.ranking_de_comunidad(otro_responsable)["comunidad"], otro_huerto.comunidad)

    def test_una_cuenta_sin_comunidad_no_tiene_ranking(self):
        self.assertIsNone(servicios.ranking_de_comunidad(self.cuenta("sin_comunidad")))

    def test_las_consultas_no_crecen_con_2_y_con_10_miembros(self):
        huerto, responsable = self.comunidad("Escala", 1)
        self.miembro(huerto, "miembro00")
        con_2 = self.consultas(lambda: servicios.ranking_de_comunidad(responsable))
        for indice in range(1, 9):
            self.miembro(huerto, f"miembro{indice:02d}")
        self.assertEqual(len(servicios.ranking_de_comunidad(responsable)["filas"]), 10)
        con_10 = self.consultas(lambda: servicios.ranking_de_comunidad(responsable))
        self.assertEqual(con_2, con_10)


class RankingVistaTests(RankingBase):
    def setUp(self):
        self.huerto, self.responsable = self.comunidad("Los Andes", 2)
        self.participante = self.miembro(self.huerto, "beto")
        self.otro_huerto, self.otro_responsable = self.comunidad("Jardin Ajeno", 3, provincia="Azuay")
        self.msp = self.cuenta("supervisor", es_msp=True)
        self.url = reverse("actividades:ranking")

    def abrir(self, usuario):
        self.client.force_login(usuario)
        return self.client.get(self.url)

    def test_exige_iniciar_sesion(self):
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("cuentas:login"), respuesta["Location"])

    def test_el_participante_ve_los_dos_rankings(self):
        respuesta = self.abrir(self.participante)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ranking nacional")
        self.assertContains(respuesta, "Ranking de Los Andes")
        self.assertContains(respuesta, "Tu comunidad")
        self.assertEqual([f["comunidad"] for f in respuesta.context["nacional"]], ["Jardin Ajeno", "Los Andes"])

    def test_nunca_muestra_personas_de_otras_comunidades(self):
        self.miembro(self.otro_huerto, "intruso")
        respuesta = self.abrir(self.participante)
        self.assertContains(respuesta, "Jardin Ajeno")
        self.assertNotContains(respuesta, "Intruso")
        self.assertNotContains(respuesta, "Resp_jardin_ajeno")

    def test_el_msp_solo_ve_el_ranking_nacional(self):
        respuesta = self.abrir(self.msp)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ranking nacional")
        self.assertNotContains(respuesta, "Ranking de ")
        self.assertNotContains(respuesta, "Aún no perteneces")
        self.assertNotContains(respuesta, "Beto")

    def test_una_cuenta_sin_comunidad_ve_el_nacional_y_un_aviso(self):
        respuesta = self.abrir(self.cuenta("sin_comunidad"))
        self.assertContains(respuesta, "Ranking nacional")
        self.assertContains(respuesta, "Aún no perteneces a una comunidad")

    def test_avisa_si_el_huerto_propio_aun_no_esta_validado(self):
        Huerto.objects.filter(pk=self.huerto.pk).update(validacion_estado="pendiente")
        respuesta = self.abrir(self.participante)
        self.assertNotContains(respuesta, "Tu comunidad")
        self.assertContains(respuesta, "aparecerá aquí cuando el MSP lo valide")

    def test_el_menu_ofrece_rankings_al_participante_y_al_msp(self):
        for usuario in (self.participante, self.msp):
            with self.subTest(usuario=usuario.username):
                respuesta = self.abrir(usuario)
                self.assertContains(respuesta, f'<a class="opcion-menu activa" href="{self.url}" aria-current="page">')

    def test_las_consultas_de_la_pagina_no_crecen_con_2_y_con_10_comunidades(self):
        self.client.force_login(self.participante)
        self.client.get(self.url)
        con_2 = self.consultas(lambda: self.client.get(self.url))
        for indice in range(8):
            self.comunidad(f"Comunidad extra {indice}", 1)
            self.miembro(self.huerto, f"extra{indice}")
        self.assertEqual(len(self.client.get(self.url).context["nacional"]), 10)
        con_10 = self.consultas(lambda: self.client.get(self.url))
        self.assertEqual(con_2, con_10)
