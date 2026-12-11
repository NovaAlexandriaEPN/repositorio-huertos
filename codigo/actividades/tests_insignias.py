"""Insignias personales (HU-020): cada una con sus límites, sin guardarse y retiradas por una anulación."""
from datetime import timedelta
from io import StringIO

from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from catalogo.models import OpcionHuerto, Planta
from comunidades.servicios import configurar_huerto, crear_comunidad, elegir_planta, unirse_comunidad
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import insignias, servicios
from .models import Actividad

Tipo = Actividad.Tipo
CODIGOS = [
    "primera_siembra", "cuidador_constante", "guardian_del_saber",
    "primera_cosecha", "empaque_listo", "manos_versatiles",
]


class InsigniasPurasTests(SimpleTestCase):
    """Las seis funciones reciben conteos de actividades activas y no consultan la base."""

    def obtenida(self, insignia, conteos):
        return insignia(conteos)["obtenida"]

    def test_las_seis_en_orden_fijo_y_con_los_mismos_campos(self):
        resultado = insignias.calcular_insignias({})
        self.assertEqual([i["codigo"] for i in resultado], CODIGOS)
        for insignia in resultado:
            self.assertEqual(
                set(insignia), {"codigo", "nombre", "requisito", "obtenida", "actual", "meta", "falta", "pendiente"})
            self.assertFalse(insignia["obtenida"])

    def test_primera_siembra(self):
        self.assertFalse(self.obtenida(insignias.primera_siembra, {}))
        self.assertFalse(self.obtenida(insignias.primera_siembra, {Tipo.COSECHA: 3}))
        self.assertTrue(self.obtenida(insignias.primera_siembra, {Tipo.SIEMBRA: 1}))
        self.assertTrue(self.obtenida(insignias.primera_siembra, {Tipo.SIEMBRA: 4}))

    def test_cuidador_constante_pide_cinco_entre_cuidados_y_riegos(self):
        cuidador = insignias.cuidador_constante
        self.assertFalse(self.obtenida(cuidador, {Tipo.CUIDADOS: 1, Tipo.RIEGO: 3}))
        self.assertTrue(self.obtenida(cuidador, {Tipo.CUIDADOS: 1, Tipo.RIEGO: 4}))
        self.assertTrue(self.obtenida(cuidador, {Tipo.RIEGO: 5}))
        self.assertTrue(self.obtenida(cuidador, {Tipo.CUIDADOS: 5}))
        self.assertTrue(self.obtenida(cuidador, {Tipo.CUIDADOS: 2, Tipo.RIEGO: 9}))
        # Otros tipos no cuentan para esta insignia.
        self.assertFalse(self.obtenida(cuidador, {Tipo.CUIDADOS: 2, Tipo.BANO: 9, Tipo.SENALETICA: 9}))

    def test_guardian_del_saber_con_ritual_de_siembra_o_de_gratitud(self):
        guardian = insignias.guardian_del_saber
        self.assertFalse(self.obtenida(guardian, {}))
        self.assertFalse(self.obtenida(guardian, {Tipo.BANO: 3, Tipo.LIMPIEZA: 3}))
        self.assertTrue(self.obtenida(guardian, {Tipo.RITUAL: 1}))
        self.assertTrue(self.obtenida(guardian, {Tipo.GRATITUD: 1}))
        self.assertTrue(self.obtenida(guardian, {Tipo.RITUAL: 1, Tipo.GRATITUD: 1}))

    def test_primera_cosecha(self):
        self.assertFalse(self.obtenida(insignias.primera_cosecha, {Tipo.SIEMBRA: 2, Tipo.SECADO: 1}))
        self.assertTrue(self.obtenida(insignias.primera_cosecha, {Tipo.COSECHA: 1}))

    def test_empaque_listo(self):
        self.assertFalse(self.obtenida(insignias.empaque_listo, {Tipo.SECADO: 2, Tipo.COSECHA: 2}))
        self.assertTrue(self.obtenida(insignias.empaque_listo, {Tipo.EMPAQUETADO: 1}))

    def test_manos_versatiles_cuenta_tipos_distintos_no_actividades(self):
        manos = insignias.manos_versatiles
        cuatro = {Tipo.RIEGO: 9, Tipo.CUIDADOS: 9, Tipo.SIEMBRA: 9, Tipo.COSECHA: 1}
        self.assertFalse(self.obtenida(manos, cuatro))
        self.assertTrue(self.obtenida(manos, {**cuatro, Tipo.BANO: 1}))
        # Un tipo sin actividades activas (cantidad 0) no cuenta.
        self.assertFalse(self.obtenida(manos, {**cuatro, Tipo.BANO: 0}))
        self.assertEqual(manos(cuatro)["actual"], 4)

    def test_lo_que_falta_se_escribe_en_singular_y_en_plural(self):
        self.assertEqual(insignias.calcular_insignias({})[1]["pendiente"], "Faltan 5 cuidados o riegos más.")
        self.assertEqual(insignias.cuidador_constante({Tipo.RIEGO: 4})["pendiente"], "Falta 1 cuidado o riego más.")
        self.assertEqual(insignias.primera_siembra({})["pendiente"], "Falta 1 siembra más.")
        self.assertEqual(insignias.guardian_del_saber({})["pendiente"], "Falta 1 ritual más.")
        self.assertEqual(insignias.manos_versatiles({Tipo.RIEGO: 1})["pendiente"], "Faltan 4 tipos de actividad más.")
        self.assertEqual(
            insignias.manos_versatiles({Tipo.RIEGO: 1, Tipo.SIEMBRA: 1, Tipo.BANO: 1, Tipo.COSECHA: 1})["pendiente"],
            "Falta 1 tipo de actividad más.")

    def test_una_insignia_obtenida_no_tiene_nada_pendiente(self):
        resultado = insignias.cuidador_constante({Tipo.RIEGO: 7})
        self.assertEqual((resultado["falta"], resultado["pendiente"]), (0, ""))
        self.assertEqual((resultado["actual"], resultado["meta"]), (7, 5))

    def test_no_existe_ninguna_tabla_de_insignias(self):
        nombres = {modelo.__name__.lower() for modelo in apps.get_app_config("actividades").get_models()}
        self.assertFalse([nombre for nombre in nombres if "insignia" in nombre])


class InsigniasBase(TestCase):
    """Una comunidad con responsable, un miembro y plantas, armada con los servicios de la aplicación."""

    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        opciones = {c: OpcionHuerto.objects.filter(categoria=c).first() for c in OpcionHuerto.Categoria.values}
        cls.base = timezone.now().replace(second=0, microsecond=0) - timedelta(days=60)
        cls.responsable = cls.cuenta("resp_insignias")
        crear_comunidad(
            actor=cls.responsable, nombre="Huerto de Insignias", tipo="barrio", contacto_nombre="Responsable",
            contacto_telefono="0990000000", contacto_correo="ficticio@example.com")
        cls.huerto = configurar_huerto(
            actor=cls.responsable, provincia="Pichincha", parroquia="Prueba", direccion="Ficticia", area_m2=10,
            disenos=[opciones["diseno"]], cerca=opciones["cerca"], suelo=opciones["suelo"],
            fuente_agua=opciones["agua"], abonos=[opciones["abono"]])
        cls.miembro = cls.cuenta("miembro_insignias")
        unirse_comunidad(actor=cls.miembro, codigo_invitacion=cls.huerto.comunidad.codigo_invitacion)
        cls.menta = elegir_planta(
            actor=cls.responsable, planta=Planta.objects.get(codigo="menta"), metodo_siembra="semillas")
        cls.oregano = elegir_planta(
            actor=cls.responsable, planta=Planta.objects.get(codigo="oregano"), metodo_siembra="semillas")

    @staticmethod
    def cuenta(nombre):
        return con_aceptaciones_vigentes(Usuario.objects.create_user(
            username=nombre, password="ClaveDePrueba_2026!", nombre_completo=nombre.capitalize(),
            fecha_nacimiento=timezone.localdate() - timedelta(days=7000)))

    def registrar(self, usuario, tipo, dias, horas=0, planta=None):
        fecha = self.base + timedelta(days=dias, hours=horas)
        return servicios.registrar_actividad(self.huerto, usuario, tipo, fecha, planta=planta)[0]

    def anular(self, actividad):
        servicios.anular_actividad(actividad.pk, self.responsable, "Prueba de insignias")

    def estado(self, usuario):
        """{código de la insignia: obtenida} de la persona."""
        return {i["codigo"]: i["obtenida"] for i in insignias.insignias_de(usuario)}

    def obtenidas(self, usuario):
        return sorted(codigo for codigo, obtenida in self.estado(usuario).items() if obtenida)

    def puntos(self, usuario):
        return sum(Actividad.objects.filter(actor_original=usuario, estado="activa").values_list("puntos", flat=True))

    def consultas(self, funcion):
        with CaptureQueriesContext(connection) as capturadas:
            funcion()
        return len(capturadas)


class InsigniasCalculadasTests(InsigniasBase):
    """Cada insignia desde actividades reales, y quién cuenta las suyas."""

    def test_quien_no_registro_nada_tiene_las_seis_pendientes(self):
        self.assertEqual(self.obtenidas(self.miembro), [])
        self.assertEqual([i["codigo"] for i in insignias.insignias_de(self.miembro)], CODIGOS)

    def test_primera_siembra(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.assertFalse(self.estado(self.responsable)["primera_siembra"])
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.assertTrue(self.estado(self.responsable)["primera_siembra"])

    def test_cuidador_constante_con_cuatro_no_y_con_cinco_si(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.miembro, Tipo.CUIDADOS, 16, planta=self.menta)
        for hora in range(3):
            self.registrar(self.miembro, Tipo.RIEGO, 17, hora, planta=self.menta)
        self.assertFalse(self.estado(self.miembro)["cuidador_constante"])
        self.assertEqual(insignias.insignias_de(self.miembro)[1]["pendiente"], "Falta 1 cuidado o riego más.")
        self.registrar(self.miembro, Tipo.RIEGO, 17, 3, planta=self.menta)
        self.assertTrue(self.estado(self.miembro)["cuidador_constante"])

    def test_guardian_del_saber_con_el_ritual_de_siembra_o_el_de_gratitud(self):
        self.registrar(self.responsable, Tipo.RITUAL, 1)
        self.assertTrue(self.estado(self.responsable)["guardian_del_saber"])
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.miembro, Tipo.CUIDADOS, 16, planta=self.menta)
        self.registrar(self.miembro, Tipo.GRATITUD, 17, planta=self.menta)
        self.assertTrue(self.estado(self.miembro)["guardian_del_saber"])

    def test_primera_cosecha_y_empaque_listo_con_el_ciclo_completo(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.miembro, Tipo.CUIDADOS, 16, planta=self.menta)
        self.registrar(self.miembro, Tipo.COSECHA, 20, planta=self.menta)
        self.assertEqual(self.obtenidas(self.miembro), ["primera_cosecha"])
        self.registrar(self.miembro, Tipo.SECADO, 22, planta=self.menta)
        self.registrar(self.miembro, Tipo.EMPAQUETADO, 33, planta=self.menta)
        self.assertEqual(self.obtenidas(self.miembro), ["empaque_listo", "primera_cosecha"])

    def test_manos_versatiles_con_cuatro_tipos_no_y_con_cinco_si(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.DISENO, 1)
        self.registrar(self.responsable, Tipo.RITUAL, 2)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.assertFalse(self.estado(self.responsable)["manos_versatiles"])
        self.registrar(self.responsable, Tipo.SENALETICA, 15, 1, planta=self.menta)
        self.assertTrue(self.estado(self.responsable)["manos_versatiles"])

    def test_repetir_un_tipo_no_suma_tipos_distintos(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, 1, planta=self.oregano)
        self.registrar(self.responsable, Tipo.CUIDADOS, 16, planta=self.menta)
        for hora in range(3):
            self.registrar(self.responsable, Tipo.RIEGO, 17, hora, planta=self.menta)
        # Seis actividades de tres tipos más Preparación: cuatro tipos, no seis.
        self.assertEqual(insignias.insignias_de(self.responsable)[5]["actual"], 4)
        self.assertFalse(self.estado(self.responsable)["manos_versatiles"])

    def test_cada_persona_cuenta_solo_lo_que_registro(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.miembro, Tipo.CUIDADOS, 16, planta=self.menta)
        self.assertEqual(self.obtenidas(self.responsable), ["primera_siembra"])
        self.assertEqual(self.obtenidas(self.miembro), [])
        self.assertEqual(insignias.insignias_de(self.miembro)[1]["actual"], 1)

    def test_conteos_por_persona_solo_cuentan_las_activas_de_quien_se_pide(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        diseno = self.registrar(self.responsable, Tipo.DISENO, 1)
        self.registrar(self.miembro, Tipo.RITUAL, 2)
        self.anular(diseno)
        conteos = insignias.conteos_por_persona([self.responsable.pk, self.miembro.pk])
        self.assertEqual(conteos[self.responsable.pk], {Tipo.PREPARACION: 1})
        self.assertEqual(conteos[self.miembro.pk], {Tipo.RITUAL: 1})
        solo_uno = insignias.conteos_por_persona([self.miembro.pk])
        self.assertEqual(list(solo_uno), [self.miembro.pk])

    def test_quien_no_registro_nada_aparece_con_un_conteo_vacio(self):
        self.assertEqual(insignias.conteos_por_persona([self.miembro.pk]), {self.miembro.pk: {}})

    def test_una_sola_consulta_con_2_y_con_10_personas(self):
        personas = [self.responsable, self.miembro]
        con_2 = self.consultas(lambda: insignias.insignias_de_miembros([u.pk for u in personas]))
        personas += [self.cuenta(f"extra_{n}") for n in range(8)]
        con_10 = self.consultas(lambda: insignias.insignias_de_miembros([u.pk for u in personas]))
        self.assertEqual((con_2, con_10), (1, 1))
        self.assertEqual(len(insignias.insignias_de_miembros([u.pk for u in personas])), 10)


class InsigniasYAnulacionTests(InsigniasBase):
    """Una anulación retira la insignia que dependía de ella y no toca puntos, niveles ni maestro."""

    def ciclo_completo(self, usuario):
        """Preparación, siembra, cuidados, cosecha, secado y empaquetado de Menta; devuelve cada registro."""
        pasos = {}
        pasos["preparacion"] = self.registrar(self.responsable, Tipo.PREPARACION, 0)
        pasos["siembra"] = self.registrar(usuario, Tipo.SIEMBRA, 15, planta=self.menta)
        pasos["cuidados"] = self.registrar(usuario, Tipo.CUIDADOS, 16, planta=self.menta)
        pasos["cosecha"] = self.registrar(usuario, Tipo.COSECHA, 20, planta=self.menta)
        pasos["secado"] = self.registrar(usuario, Tipo.SECADO, 22, planta=self.menta)
        pasos["empaquetado"] = self.registrar(usuario, Tipo.EMPAQUETADO, 33, planta=self.menta)
        return pasos

    def test_anular_el_empaquetado_retira_empaque_listo(self):
        pasos = self.ciclo_completo(self.miembro)
        self.assertIn("empaque_listo", self.obtenidas(self.miembro))
        self.anular(pasos["empaquetado"])
        self.assertNotIn("empaque_listo", self.obtenidas(self.miembro))
        self.assertIn("primera_cosecha", self.obtenidas(self.miembro))

    def test_anular_en_cadena_retira_cosecha_y_despues_siembra(self):
        pasos = self.ciclo_completo(self.miembro)
        for paso in ("empaquetado", "secado", "cosecha"):
            self.anular(pasos[paso])
        self.assertNotIn("primera_cosecha", self.obtenidas(self.miembro))
        self.assertIn("primera_siembra", self.obtenidas(self.miembro))
        self.anular(pasos["cuidados"])
        self.anular(pasos["siembra"])
        self.assertEqual(self.obtenidas(self.miembro), [])

    def test_anular_un_riego_retira_cuidador_constante(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.miembro, Tipo.CUIDADOS, 16, planta=self.menta)
        riegos = [self.registrar(self.miembro, Tipo.RIEGO, 17, hora, planta=self.menta) for hora in range(4)]
        self.assertTrue(self.estado(self.miembro)["cuidador_constante"])
        self.anular(riegos[-1])
        self.assertFalse(self.estado(self.miembro)["cuidador_constante"])
        self.assertEqual(insignias.insignias_de(self.miembro)[1]["pendiente"], "Falta 1 cuidado o riego más.")

    def test_anular_el_ritual_retira_guardian_del_saber_si_no_hay_otro(self):
        ritual = self.registrar(self.responsable, Tipo.RITUAL, 1)
        self.assertTrue(self.estado(self.responsable)["guardian_del_saber"])
        self.anular(ritual)
        self.assertFalse(self.estado(self.responsable)["guardian_del_saber"])

    def test_el_ritual_de_gratitud_sostiene_guardian_del_saber_tras_anular_el_de_siembra(self):
        ritual = self.registrar(self.responsable, Tipo.RITUAL, 1)
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.responsable, Tipo.CUIDADOS, 16, planta=self.menta)
        self.registrar(self.responsable, Tipo.GRATITUD, 17, planta=self.menta)
        self.anular(ritual)
        self.assertTrue(self.estado(self.responsable)["guardian_del_saber"])

    def test_anular_una_siembra_no_retira_primera_siembra_si_queda_otra(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        otra = self.registrar(self.responsable, Tipo.SIEMBRA, 15, 1, planta=self.oregano)
        self.anular(otra)
        self.assertTrue(self.estado(self.responsable)["primera_siembra"])

    def test_anular_un_tipo_deja_cuatro_y_retira_manos_versatiles(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.DISENO, 1)
        self.registrar(self.responsable, Tipo.RITUAL, 2)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        senaletica = self.registrar(self.responsable, Tipo.SENALETICA, 15, 1, planta=self.menta)
        self.assertTrue(self.estado(self.responsable)["manos_versatiles"])
        self.anular(senaletica)
        self.assertFalse(self.estado(self.responsable)["manos_versatiles"])
        self.assertEqual(insignias.insignias_de(self.responsable)[5]["pendiente"], "Falta 1 tipo de actividad más.")

    def test_la_anulacion_de_otra_persona_no_cambia_mis_insignias(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        ritual = self.registrar(self.miembro, Tipo.RITUAL, 1)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        antes = self.obtenidas(self.responsable)
        self.anular(ritual)
        self.assertEqual(self.obtenidas(self.responsable), antes)
        self.assertEqual(self.obtenidas(self.miembro), [])

    def test_ganar_o_perder_una_insignia_no_cambia_puntos_ni_nivel_ni_maestro(self):
        pasos = self.ciclo_completo(self.miembro)
        maestro_antes = self.huerto.maestro_id
        puntos_antes = self.puntos(self.miembro)
        insignias_antes = self.obtenidas(self.miembro)
        # Leer las insignias no escribe nada.
        filas = Actividad.objects.count()
        insignias.insignias_de(self.miembro)
        self.assertEqual(Actividad.objects.count(), filas)
        # Anular el empaquetado retira una insignia y solo quita los puntos de esa actividad.
        self.anular(pasos["empaquetado"])
        self.assertNotEqual(self.obtenidas(self.miembro), insignias_antes)
        self.assertEqual(self.puntos(self.miembro), puntos_antes - pasos["empaquetado"].puntos)
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.maestro_id, maestro_antes)
        ranking = servicios.ranking_de_comunidad(self.miembro)
        fila = next(f for f in ranking["filas"] if f["es_usuario"])
        self.assertEqual(fila["puntos"], self.puntos(self.miembro))
        self.assertEqual(fila["nivel"]["nombre"], "Aprendiz")


class InsigniasEnPantallasTests(InsigniasBase):
    """«Mi huerto» y el ranking de la comunidad leen las insignias del momento."""

    def preparar_ciclo(self):
        self.registrar(self.responsable, Tipo.PREPARACION, 0)
        self.registrar(self.responsable, Tipo.SIEMBRA, 15, planta=self.menta)
        self.registrar(self.miembro, Tipo.CUIDADOS, 16, planta=self.menta)
        return [self.registrar(self.miembro, Tipo.RIEGO, 17, hora, planta=self.menta) for hora in range(4)]

    def mi_huerto(self, usuario):
        self.client.force_login(usuario)
        return self.client.get(reverse("actividades:inicio_huerto_virtual", args=[self.huerto.pk]))

    def test_mi_huerto_muestra_obtenidas_pendientes_y_lo_que_falta(self):
        self.preparar_ciclo()
        respuesta = self.mi_huerto(self.responsable)
        self.assertContains(respuesta, "Tus insignias")
        self.assertContains(respuesta, "Primera siembra")
        self.assertContains(respuesta, "Obtenida")
        self.assertContains(respuesta, "Pendiente")
        self.assertContains(respuesta, "Faltan 5 cuidados o riegos más.")
        self.assertContains(respuesta, "Falta 1 cosecha más.")

    def test_mi_huerto_de_cada_persona_muestra_sus_propias_insignias(self):
        self.preparar_ciclo()
        del_miembro = {i["codigo"]: i["obtenida"] for i in self.mi_huerto(self.miembro).context["insignias"]}
        de_la_responsable = {i["codigo"]: i["obtenida"] for i in self.mi_huerto(self.responsable).context["insignias"]}
        # Quien registró los cuidados tiene el cuidador constante; quien registró la siembra, la primera siembra.
        self.assertEqual([c for c, o in del_miembro.items() if o], ["cuidador_constante"])
        self.assertEqual([c for c, o in de_la_responsable.items() if o], ["primera_siembra"])
        self.assertContains(self.mi_huerto(self.miembro), "Falta 1 siembra más.")
        self.assertContains(self.mi_huerto(self.responsable), "Faltan 5 cuidados o riegos más.")

    def test_el_ranking_muestra_solo_las_obtenidas_de_cada_miembro(self):
        self.preparar_ciclo()
        self.client.force_login(self.miembro)
        respuesta = self.client.get(reverse("actividades:ranking"))
        self.assertContains(respuesta, "Insignias")
        filas = {f["nombre"]: [i["codigo"] for i in f["insignias"]]
                 for f in respuesta.context["propia"]["filas"]}
        self.assertEqual(filas["Miembro_insignias"], ["cuidador_constante"])
        self.assertEqual(filas["Resp_insignias"], ["primera_siembra"])
        self.assertNotContains(respuesta, "Faltan 5 cuidados")

    def test_una_anulacion_retira_la_insignia_del_ranking_y_de_mi_huerto(self):
        riegos = self.preparar_ciclo()
        self.anular(riegos[-1])
        self.client.force_login(self.miembro)
        filas = {f["nombre"]: f["insignias"]
                 for f in self.client.get(reverse("actividades:ranking")).context["propia"]["filas"]}
        self.assertEqual(filas["Miembro_insignias"], [])
        self.assertContains(self.mi_huerto(self.miembro), "Falta 1 cuidado o riego más.")

    def test_el_ranking_de_la_comunidad_no_suma_consultas_con_mas_miembros(self):
        self.preparar_ciclo()
        con_2 = self.consultas(lambda: servicios.ranking_de_comunidad(self.responsable))
        for numero in range(8):
            unirse_comunidad(
                actor=self.cuenta(f"nuevo_{numero}"), codigo_invitacion=self.huerto.comunidad.codigo_invitacion)
        con_10 = self.consultas(lambda: servicios.ranking_de_comunidad(self.responsable))
        self.assertEqual(con_2, con_10)
