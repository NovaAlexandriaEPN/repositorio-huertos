"""Pruebas automáticas de la aplicación mapa (F3): visibilidad, privacidad y consultas."""

import json
import re
from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from catalogo.models import MetodoSiembra, OpcionHuerto, Planta
from comunidades.models import Comunidad, Huerto, PlantaHuerto
from comunidades.provincias import Provincia
from comunidades.servicios import configurar_huerto, crear_comunidad
from cuentas.pruebas import con_aceptaciones_vigentes


def _extraer_json_script(html: str, script_id: str) -> list[dict]:
    patron = rf'<script id="{re.escape(script_id)}" type="application/json">(.*?)</script>'
    coincidencia = re.search(patron, html, flags=re.DOTALL)
    if not coincidencia:
        raise AssertionError(f"No se encontró el json_script '{script_id}' en la respuesta.")
    return json.loads(coincidencia.group(1))


class MapaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuario_cls = get_user_model()
        cls.responsable_propio = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="resp_mapa_1",
                password="ClaveSegura2026!",
                nombre_completo="Nombre Privado Uno",
                fecha_nacimiento=date(1992, 4, 10),
            )
        )
        cls.responsable_ajeno_val = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="resp_mapa_2",
                password="ClaveSegura2026!",
                nombre_completo="Nombre Privado Dos",
                fecha_nacimiento=date(1991, 6, 15),
            )
        )
        cls.responsable_ajeno_pend = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="resp_mapa_3",
                password="ClaveSegura2026!",
                nombre_completo="Nombre Privado Tres",
                fecha_nacimiento=date(1990, 8, 20),
            )
        )
        cls.responsable_sin_coord = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="resp_mapa_4",
                password="ClaveSegura2026!",
                nombre_completo="Nombre Privado Cuatro",
                fecha_nacimiento=date(1989, 2, 5),
            )
        )
        cls.msp = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="msp_mapa",
                password="ClaveSegura2026!",
                nombre_completo="Supervisor MSP Mapa",
                fecha_nacimiento=date(1985, 1, 1),
                es_msp=True,
            )
        )

        cls.diseno = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.DISENO,
            codigo="mapa-camas",
            nombre="Camas",
        )
        cls.cerca = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.CERCA,
            codigo="mapa-madera",
            nombre="Madera",
        )
        cls.suelo = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.SUELO,
            codigo="mapa-franco",
            nombre="Franco",
        )
        cls.agua = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.AGUA,
            codigo="mapa-lluvia",
            nombre="Lluvia",
        )
        cls.abono = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.ABONO,
            codigo="mapa-compost",
            nombre="Compost",
        )
        cls.planta = Planta.objects.create(
            codigo="manzanilla-mapa",
            nombre_comun="Manzanilla",
        )

        cls.huerto_propio = cls._crear_huerto(
            actor=cls.responsable_propio,
            nombre_comunidad="Huerto Propio Pendiente",
            contacto_nombre="Contacto Secreto Propio",
            contacto_telefono="0990001111",
            contacto_correo="secreto1@example.com",
            provincia=Provincia.PICHINCHA,
            parroquia="Conocoto",
            direccion="Calle Privada Uno 123",
            latitud=Decimal("-0.180653"),
            longitud=Decimal("-78.467838"),
            estado=Huerto.EstadoValidacion.PENDIENTE,
        )
        cls.huerto_ajeno_validado = cls._crear_huerto(
            actor=cls.responsable_ajeno_val,
            nombre_comunidad="Huerto Ajeno Validado",
            contacto_nombre="Contacto Secreto Dos",
            contacto_telefono="0990002222",
            contacto_correo="secreto2@example.com",
            provincia=Provincia.GUAYAS,
            parroquia="Tarqui",
            direccion="Calle Privada Dos 456",
            latitud=Decimal("-2.170998"),
            longitud=Decimal("-79.922359"),
            estado=Huerto.EstadoValidacion.VALIDADO,
        )
        PlantaHuerto.objects.create(
            huerto=cls.huerto_ajeno_validado,
            planta=cls.planta,
            metodo_siembra=MetodoSiembra.SEMILLAS,
        )
        cls.huerto_ajeno_pendiente = cls._crear_huerto(
            actor=cls.responsable_ajeno_pend,
            nombre_comunidad="Huerto Ajeno Pendiente",
            contacto_nombre="Contacto Secreto Tres",
            contacto_telefono="0990003333",
            contacto_correo="secreto3@example.com",
            provincia=Provincia.AZUAY,
            parroquia="Baños",
            direccion="Calle Privada Tres 789",
            latitud=Decimal("-2.900128"),
            longitud=Decimal("-79.005896"),
            estado=Huerto.EstadoValidacion.RECHAZADO,
        )
        cls.huerto_sin_coordenadas = cls._crear_huerto(
            actor=cls.responsable_sin_coord,
            nombre_comunidad="Huerto Sin Coordenadas",
            contacto_nombre="Contacto Secreto Cuatro",
            contacto_telefono="0990004444",
            contacto_correo="secreto4@example.com",
            provincia=Provincia.LOJA,
            parroquia="El Valle",
            direccion="Calle Privada Cuatro 000",
            latitud=None,
            longitud=None,
            estado=Huerto.EstadoValidacion.VALIDADO,
        )
        cls.url = reverse("mapa:mapa")

    @classmethod
    def _crear_huerto(
        cls,
        *,
        actor,
        nombre_comunidad,
        contacto_nombre,
        contacto_telefono,
        contacto_correo,
        provincia,
        parroquia,
        direccion,
        latitud,
        longitud,
        estado,
    ):
        crear_comunidad(
            actor=actor,
            nombre=nombre_comunidad,
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre=contacto_nombre,
            contacto_telefono=contacto_telefono,
            contacto_correo=contacto_correo,
        )
        huerto = configurar_huerto(
            actor=actor,
            provincia=provincia,
            parroquia=parroquia,
            direccion=direccion,
            latitud=latitud,
            longitud=longitud,
            area_m2=Decimal("20.00"),
            disenos=[cls.diseno],
            cerca=cls.cerca,
            suelo=cls.suelo,
            fuente_agua=cls.agua,
            abonos=[cls.abono],
        )
        if estado != Huerto.EstadoValidacion.PENDIENTE:
            Huerto.objects.filter(pk=huerto.pk).update(validacion_estado=estado)
            huerto.refresh_from_db()
        return huerto

    def test_anonimo_redirige_a_login(self):
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("cuentas:login"), respuesta.url)

    def test_participante_ve_validados_y_su_propio_huerto_con_privacidad_y_redondeo(self):
        self.client.force_login(self.responsable_propio)
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.content.decode("utf-8")

        # Visibilidad: ve su huerto (pendiente, marcado como Tu huerto) y el ajeno validado.
        self.assertIn("Huerto Propio Pendiente", html)
        self.assertIn("Tu huerto", html)
        self.assertIn("Huerto Ajeno Validado", html)
        self.assertNotIn("Huerto Ajeno Pendiente", html)
        self.assertNotIn("Huerto Sin Coordenadas", html)

        # Privacidad: nunca aparecen direcciones, contactos ni nombres de personas.
        for dato_sensible in (
            "Calle Privada Uno 123",
            "Calle Privada Dos 456",
            "Contacto Secreto Propio",
            "Contacto Secreto Dos",
            "0990001111",
            "0990002222",
            "secreto1@example.com",
            "secreto2@example.com",
            "Nombre Privado Uno",
            "Nombre Privado Dos",
        ):
            self.assertNotIn(dato_sensible, html)

        # Coordenadas: propio exacto (6 decimales), ajeno redondeado a 2 decimales.
        datos = _extraer_json_script(html, "datos-mapa-huertos")
        por_nombre = {item["comunidad"]: item for item in datos}
        self.assertEqual(set(por_nombre), {"Huerto Propio Pendiente", "Huerto Ajeno Validado"})

        propio = por_nombre["Huerto Propio Pendiente"]
        self.assertTrue(propio["es_propio"])
        self.assertFalse(propio["coordenadas_aproximadas"])
        self.assertEqual(propio["latitud"], -0.180653)
        self.assertEqual(propio["longitud"], -78.467838)

        ajeno = por_nombre["Huerto Ajeno Validado"]
        self.assertFalse(ajeno["es_propio"])
        self.assertTrue(ajeno["coordenadas_aproximadas"])
        self.assertEqual(ajeno["latitud"], -2.17)
        self.assertEqual(ajeno["longitud"], -79.92)
        self.assertEqual(ajeno["plantas"], 1)

        # Enlace del menú presente.
        self.assertIn(f'href="{self.url}"', html)

    def test_msp_ve_todos_los_huertos_con_ubicacion_y_coordenadas_exactas(self):
        self.client.force_login(self.msp)
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.content.decode("utf-8")

        datos = _extraer_json_script(html, "datos-mapa-huertos")
        por_nombre = {item["comunidad"]: item for item in datos}
        self.assertEqual(
            set(por_nombre),
            {"Huerto Propio Pendiente", "Huerto Ajeno Validado", "Huerto Ajeno Pendiente"},
        )
        self.assertEqual(por_nombre["Huerto Ajeno Validado"]["latitud"], -2.170998)
        self.assertEqual(por_nombre["Huerto Ajeno Validado"]["longitud"], -79.922359)
        self.assertFalse(por_nombre["Huerto Ajeno Validado"]["coordenadas_aproximadas"])
        self.assertEqual(por_nombre["Huerto Ajeno Pendiente"]["estado"], "rechazado")

        # Privacidad: tampoco expone direcciones ni contactos en el mapa.
        self.assertNotIn("Calle Privada Dos 456", html)
        self.assertNotIn("secreto2@example.com", html)
        self.assertIn(f'href="{self.url}"', html)

    def test_numero_de_consultas_constante_entre_2_y_10_huertos(self):
        self.client.force_login(self.msp)
        with CaptureQueriesContext(connection) as consultas_base:
            respuesta_base = self.client.get(self.url)
        self.assertEqual(respuesta_base.status_code, 200)

        usuario_cls = get_user_model()
        for indice in range(8):
            usuario = usuario_cls.objects.create_user(
                username=f"resp_escala_{indice}",
                password="ClaveSegura2026!",
                nombre_completo=f"Responsable Escala {indice}",
                fecha_nacimiento=date(1993, 1, 1),
            )
            self._crear_huerto(
                actor=usuario,
                nombre_comunidad=f"Comunidad Escala {indice}",
                contacto_nombre=f"Contacto {indice}",
                contacto_telefono="0991112233",
                contacto_correo=f"escala{indice}@example.com",
                provincia=Provincia.IMBABURA,
                parroquia="Otavalo",
                direccion=f"Calle Escala {indice}",
                latitud=Decimal("0.234567"),
                longitud=Decimal("-78.261234"),
                estado=Huerto.EstadoValidacion.VALIDADO,
            )

        with self.assertNumQueries(len(consultas_base)):
            respuesta_diez = self.client.get(self.url)
        self.assertEqual(respuesta_diez.status_code, 200)

    def test_script_mapa_existe_y_usa_capa_osm_sin_bloqueo(self):
        ruta_js = settings.BASE_DIR / "static" / "js" / "mapa.js"
        self.assertTrue(ruta_js.is_file())
        contenido = ruta_js.read_text(encoding="utf-8")
        self.assertIn("https://tile.openstreetmap.org/{z}/{x}/{y}.png", contenido)
        self.assertNotIn("{s}.tile.openstreetmap.org", contenido)
        self.assertIn("referrerPolicy: 'strict-origin-when-cross-origin'", contenido)
