"""Pruebas de permisos, filtros, paginación, privacidad y consultas de supervisión MSP."""

from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from actividades.models import Actividad
from catalogo.models import MetodoSiembra, OpcionHuerto, Planta, TipoActividad
from comunidades.models import Comunidad, Huerto, Miembro, PlantaHuerto, RevisionHuerto
from comunidades.provincias import Provincia
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from . import servicios


def _crear_usuario(username, *, es_msp=False, **extras):
    datos = {
        "nombre_completo": f"Nombre {username}",
        "fecha_nacimiento": date(1992, 7, 19),
        "genero": Usuario.Genero.NO_INDICA,
        "talentos_ancestrales": f"Talento secreto de {username}",
        "es_msp": es_msp,
    }
    datos.update(extras)
    return con_aceptaciones_vigentes(Usuario.objects.create_user(username=username, **datos))


class SupervisionBaseTestCase(TestCase):
    """Prepara cuentas, opciones base y utilidades para pruebas del panel y ficha MSP."""

    @classmethod
    def setUpTestData(cls):
        cls.msp = _crear_usuario("supervisor_msp", es_msp=True)
        cls.responsable = _crear_usuario(
            "resp_uno",
            nombre_completo="Rosa Pilataxi",
            fecha_nacimiento=date(1987, 3, 14),
            genero=Usuario.Genero.FEMENINO,
            talentos_ancestrales="Talento-Privado-Tejido-Ancestral",
        )
        cls.participante = _crear_usuario(
            "part_uno",
            nombre_completo="Luis Gualoto",
            fecha_nacimiento=date(1998, 11, 23),
            genero=Usuario.Genero.MASCULINO,
            talentos_ancestrales="Talento-Privado-Carpinteria",
        )
        cls.opciones = {
            "diseno": OpcionHuerto.objects.create(
                codigo="sup_diseno", categoria=OpcionHuerto.Categoria.DISENO, nombre="En tierra"
            ),
            "abono": OpcionHuerto.objects.create(
                codigo="sup_abono", categoria=OpcionHuerto.Categoria.ABONO, nombre="Compost"
            ),
            "cerca": OpcionHuerto.objects.create(
                codigo="sup_cerca", categoria=OpcionHuerto.Categoria.CERCA, nombre="Cerca viva"
            ),
            "suelo": OpcionHuerto.objects.create(
                codigo="sup_suelo", categoria=OpcionHuerto.Categoria.SUELO, nombre="Suelo limoso"
            ),
            "agua": OpcionHuerto.objects.create(
                codigo="sup_agua", categoria=OpcionHuerto.Categoria.AGUA, nombre="Riego por goteo"
            ),
        }
        cls.planta = Planta.objects.create(codigo="menta_sup", nombre_comun="Menta")
        cls.tipo_preparacion = TipoActividad.objects.create(
            codigo=Actividad.Tipo.PREPARACION,
            nombre="Preparación de la tierra",
            alcance="huerto",
            puntos_base=20,
            repetible=False,
        )

    def _crear_comunidad_y_huerto(
        self,
        sufijo: str,
        *,
        nombre_comunidad: str,
        provincia: str = Provincia.PICHINCHA,
        estado: str = Huerto.EstadoValidacion.PENDIENTE,
        latitud=None,
        longitud=None,
        responsable=None,
    ) -> Huerto:
        resp = responsable or _crear_usuario(f"resp_{sufijo}")
        comunidad = Comunidad.objects.create(
            nombre=nombre_comunidad,
            tipo=Comunidad.Tipo.BARRIO,
            responsable=resp,
            contacto_nombre=f"Contacto {nombre_comunidad}",
            contacto_telefono="0991234567",
            contacto_correo=f"{sufijo}@example.com",
        )
        Miembro.objects.create(usuario=resp, comunidad=comunidad)
        huerto = Huerto.objects.create(
            comunidad=comunidad,
            provincia=provincia,
            parroquia=f"Parroquia {sufijo}",
            direccion=f"Calle {sufijo} 123",
            area_m2=Decimal("25.00"),
            cerca=self.opciones["cerca"],
            suelo=self.opciones["suelo"],
            fuente_agua=self.opciones["agua"],
            latitud=latitud,
            longitud=longitud,
            validacion_estado=estado,
        )
        huerto.disenos.set([self.opciones["diseno"]])
        huerto.abonos.set([self.opciones["abono"]])
        return huerto


class SupervisionPermisosTests(SupervisionBaseTestCase):
    """Comprueba el control de acceso por perfil en panel, ficha y servicios."""

    def setUp(self):
        self.huerto = self._crear_comunidad_y_huerto(
            "perm", nombre_comunidad="Huerto Permisos", responsable=self.responsable
        )
        Miembro.objects.create(usuario=self.participante, comunidad=self.huerto.comunidad)

    def test_anonimo_redirige_a_login(self):
        for url in (
            reverse("supervision:panel"),
            reverse("supervision:ficha_huerto", args=[self.huerto.pk]),
        ):
            with self.subTest(url=url):
                respuesta = self.client.get(url)
                self.assertEqual(respuesta.status_code, 302)
                self.assertIn(reverse("cuentas:login"), respuesta["Location"])

    def test_participante_y_responsable_reciben_403(self):
        for usuario in (self.participante, self.responsable):
            self.client.force_login(usuario)
            for url in (
                reverse("supervision:panel"),
                reverse("supervision:ficha_huerto", args=[self.huerto.pk]),
            ):
                with self.subTest(usuario=usuario.username, url=url):
                    self.assertEqual(self.client.get(url).status_code, 403)
            with self.assertRaises(PermissionDenied):
                servicios.listar_huertos(usuario)
            with self.assertRaises(PermissionDenied):
                servicios.ficha_huerto(usuario, self.huerto.pk)

    def test_msp_accede_al_panel_y_ficha_y_huerto_inexistente_da_404(self):
        self.client.force_login(self.msp)
        panel = self.client.get(reverse("supervision:panel"))
        self.assertEqual(panel.status_code, 200)
        self.assertContains(panel, "Panel de huertos")
        ficha = self.client.get(reverse("supervision:ficha_huerto", args=[self.huerto.pk]))
        self.assertEqual(ficha.status_code, 200)
        self.assertEqual(
            self.client.get(reverse("supervision:ficha_huerto", args=[999999])).status_code,
            404,
        )


class SupervisionPanelYFichaTests(SupervisionBaseTestCase):
    """Comprueba orden, filtros, paginación, privacidad y consultas acotadas."""

    def test_panel_ordena_pendientes_primero_filtra_y_pagina_de_20(self):
        h_validado_a = self._crear_comunidad_y_huerto(
            "va",
            nombre_comunidad="Albahaca Norte",
            provincia=Provincia.AZUAY,
            estado=Huerto.EstadoValidacion.VALIDADO,
            latitud=Decimal("-2.900128"),
            longitud=Decimal("-79.005896"),
        )
        h_pendiente_z = self._crear_comunidad_y_huerto(
            "pz",
            nombre_comunidad="Zarzamora Sur",
            provincia=Provincia.PICHINCHA,
            estado=Huerto.EstadoValidacion.PENDIENTE,
        )
        h_pendiente_b = self._crear_comunidad_y_huerto(
            "pb",
            nombre_comunidad="Borraja Centro",
            provincia=Provincia.PICHINCHA,
            estado=Huerto.EstadoValidacion.PENDIENTE,
        )
        RevisionHuerto.objects.create(
            huerto=h_validado_a,
            estado_resultante=Huerto.EstadoValidacion.VALIDADO,
            motivo="Verificado en territorio",
            autor=self.msp,
        )

        self.client.force_login(self.msp)
        respuesta = self.client.get(reverse("supervision:panel"))
        huertos = list(respuesta.context["page_obj"].object_list)
        self.assertEqual(
            [h.pk for h in huertos],
            [h_pendiente_b.pk, h_pendiente_z.pk, h_validado_a.pk],
        )
        self.assertContains(respuesta, "Con ubicación")
        self.assertContains(respuesta, "Sin ubicación")

        filtrado = self.client.get(
            reverse("supervision:panel"),
            {"provincia": Provincia.AZUAY, "estado": Huerto.EstadoValidacion.VALIDADO},
        )
        self.assertEqual(
            [h.pk for h in filtrado.context["page_obj"].object_list],
            [h_validado_a.pk],
        )

        # Con 22 huertos en total, la página 1 muestra 20 y la página 2 muestra 2.
        for indice in range(19):
            self._crear_comunidad_y_huerto(
                f"extra_{indice}",
                nombre_comunidad=f"Comunidad Extra {indice:02d}",
                provincia=Provincia.LOJA,
                estado=Huerto.EstadoValidacion.RECHAZADO,
            )
        pagina_1 = self.client.get(reverse("supervision:panel"))
        pagina_2 = self.client.get(reverse("supervision:panel"), {"page": 2})
        self.assertEqual(len(pagina_1.context["page_obj"].object_list), 20)
        self.assertEqual(len(pagina_2.context["page_obj"].object_list), 2)

    def test_ficha_es_solo_lectura_y_no_expone_datos_personales(self):
        huerto = self._crear_comunidad_y_huerto(
            "ficha",
            nombre_comunidad="Huerto San Juan",
            provincia=Provincia.PICHINCHA,
            latitud=Decimal("-0.220164"),
            longitud=Decimal("-78.512327"),
            responsable=self.responsable,
        )
        Miembro.objects.create(usuario=self.participante, comunidad=huerto.comunidad)
        PlantaHuerto.objects.create(
            huerto=huerto, planta=self.planta, metodo_siembra=MetodoSiembra.SEMILLAS
        )
        Actividad.objects.create(
            huerto=huerto,
            tipo=self.tipo_preparacion,
            fecha=timezone.now() - timedelta(days=2),
            actor_original=self.responsable,
            detalles="Limpieza y abonado inicial",
            puntos_base=20,
            repetible=False,
            puntos=20,
        )
        RevisionHuerto.objects.create(
            huerto=huerto,
            estado_resultante=Huerto.EstadoValidacion.RECHAZADO,
            motivo="Falta precisar parroquia",
            autor=self.msp,
        )

        self.client.force_login(self.msp)
        respuesta = self.client.get(reverse("supervision:ficha_huerto", args=[huerto.pk]))
        html = respuesta.content.decode()
        contenido_principal = html[html.index("<main") :]

        # Datos esperados en la ficha.
        for texto in (
            "Huerto San Juan",
            "Contacto Huerto San Juan",
            "0991234567",
            "ficha@example.com",
            "-0.220164",
            "-78.512327",
            "Menta",
            "Rosa Pilataxi",
            "Luis Gualoto",
            "Limpieza y abonado inicial",
            "Falta precisar parroquia",
        ):
            self.assertIn(texto, contenido_principal)

        # Sin formularios de edición dentro de <main>.
        self.assertNotIn("<form", contenido_principal)

        # Nunca se muestran fecha de nacimiento, género ni talentos ancestrales.
        for dato_privado in (
            "1987",
            "1998",
            "Femenino",
            "Masculino",
            "Talento-Privado-Tejido-Ancestral",
            "Talento-Privado-Carpinteria",
        ):
            self.assertNotIn(dato_privado, html)

    def test_panel_mantiene_mismo_numero_de_consultas_con_2_y_10_huertos(self):
        self.client.force_login(self.msp)
        for indice in range(2):
            self._crear_comunidad_y_huerto(
                f"q2_{indice}", nombre_comunidad=f"Huerto Q {indice:02d}"
            )
        with CaptureQueriesContext(connection) as consultas_2:
            respuesta_2 = self.client.get(reverse("supervision:panel"))
        self.assertEqual(respuesta_2.status_code, 200)

        for indice in range(2, 10):
            self._crear_comunidad_y_huerto(
                f"q10_{indice}", nombre_comunidad=f"Huerto Q {indice:02d}"
            )
        with self.assertNumQueries(len(consultas_2)):
            respuesta_10 = self.client.get(reverse("supervision:panel"))
        self.assertEqual(respuesta_10.status_code, 200)
        self.assertEqual(len(respuesta_10.context["page_obj"].object_list), 10)



class SupervisionValidacionYVueltaPendienteTests(SupervisionBaseTestCase):
    """Pruebas de B3: validar, rechazar, revisión desactualizada y vuelta a pendiente."""

    def setUp(self):
        self.huerto = self._crear_comunidad_y_huerto(
            "b3",
            nombre_comunidad="Huerto Validación",
            provincia=Provincia.PICHINCHA,
            responsable=self.responsable,
        )
        Miembro.objects.create(usuario=self.participante, comunidad=self.huerto.comunidad)

    def test_otros_perfiles_reciben_403_en_revisar(self):
        url = reverse("supervision:revisar", args=[self.huerto.pk])
        for usuario in (self.participante, self.responsable):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.post(url, {"decision": "validado"}).status_code, 403)

    def test_msp_valida_y_rechaza_con_confirmacion_y_motivo(self):
        self.client.force_login(self.msp)
        url_revisar = reverse("supervision:revisar", args=[self.huerto.pk])

        # GET muestra pantalla de confirmación antes de guardar.
        pantalla = self.client.get(url_revisar, {"decision": "validado"})
        self.assertEqual(pantalla.status_code, 200)
        self.assertContains(pantalla, "Confirmar validación")

        # POST valida con observación opcional y guarda revisión.
        marca = servicios.marca_configuracion(self.huerto)
        resp_val = self.client.post(
            url_revisar,
            {
                "decision": Huerto.EstadoValidacion.VALIDADO,
                "motivo": "Documentación completa",
                "configuracion_vista": marca,
            },
        )
        self.assertRedirects(resp_val, reverse("supervision:ficha_huerto", args=[self.huerto.pk]))
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.VALIDADO)
        self.assertEqual(self.huerto.revisiones.count(), 1)

        # Rechazar sin motivo falla y conserva estado validado (tras recargar la ficha).
        marca = servicios.marca_configuracion(self.huerto)
        resp_err = self.client.post(
            url_revisar,
            {
                "decision": Huerto.EstadoValidacion.RECHAZADO,
                "motivo": "   ",
                "configuracion_vista": marca,
            },
        )
        self.assertEqual(resp_err.status_code, 200)
        self.assertContains(resp_err, "Explica el motivo del rechazo.")
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.VALIDADO)

        # Rechazar con motivo sí actualiza el estado y agrega al historial.
        resp_rec = self.client.post(
            url_revisar,
            {
                "decision": Huerto.EstadoValidacion.RECHAZADO,
                "motivo": "Corregir coordenadas del predio",
                "configuracion_vista": marca,
            },
        )
        self.assertRedirects(resp_rec, reverse("supervision:ficha_huerto", args=[self.huerto.pk]))
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.RECHAZADO)
        self.assertEqual(self.huerto.revisiones.count(), 2)

        # El responsable ve el estado y el último motivo en Mi huerto.
        self.client.force_login(self.responsable)
        mi_huerto = self.client.get(reverse("actividades:inicio_huerto_virtual", args=[self.huerto.pk]))
        self.assertContains(mi_huerto, "Rechazado")
        self.assertContains(mi_huerto, "Corregir coordenadas del predio")

    def test_revision_desactualizada_se_rechaza_si_el_huerto_cambio(self):
        from comunidades.servicios import configurar_huerto

        marca_vieja = servicios.marca_configuracion(self.huerto)
        configurar_huerto(
            actor=self.responsable,
            provincia=self.huerto.provincia,
            parroquia=self.huerto.parroquia,
            direccion="Nueva dirección real 456",
            area_m2=self.huerto.area_m2,
            disenos=list(self.huerto.disenos.all()),
            cerca=self.huerto.cerca,
            suelo=self.huerto.suelo,
            fuente_agua=self.huerto.fuente_agua,
            abonos=list(self.huerto.abonos.all()),
        )

        self.client.force_login(self.msp)
        respuesta = self.client.post(
            reverse("supervision:revisar", args=[self.huerto.pk]),
            {
                "decision": Huerto.EstadoValidacion.VALIDADO,
                "motivo": "",
                "configuracion_vista": marca_vieja,
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "El huerto cambió mientras lo revisabas; vuelve a cargar la ficha.")
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.PENDIENTE)

    def test_revision_desactualizada_se_rechaza_si_otro_msp_reviso_antes(self):
        otro_msp = con_aceptaciones_vigentes(
            Usuario.objects.create_user(
                username="msp_concurrente",
                password="ClaveSegura2026!",
                nombre_completo="Supervisor MSP Dos",
                fecha_nacimiento=date(1984, 6, 15),
                es_msp=True,
            )
        )
        # Ambos supervisores abren la ficha antes de cualquier revisión.
        marca_inicial = servicios.marca_configuracion(self.huerto)

        # El primer MSP rechaza el huerto.
        servicios.revisar_huerto(
            self.msp,
            self.huerto.pk,
            decision=Huerto.EstadoValidacion.RECHAZADO,
            motivo="No se pudo comprobar la dirección",
            configuracion_vista=marca_inicial,
        )

        # El segundo MSP intenta validar sin recargar la ficha (con la marca inicial).
        self.client.force_login(otro_msp)
        respuesta = self.client.post(
            reverse("supervision:revisar", args=[self.huerto.pk]),
            {
                "decision": Huerto.EstadoValidacion.VALIDADO,
                "motivo": "Intento sin recargar",
                "configuracion_vista": marca_inicial,
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(
            respuesta, "El huerto cambió mientras lo revisabas; vuelve a cargar la ficha."
        )
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.RECHAZADO)
        self.assertEqual(self.huerto.revisiones.count(), 1)

    def test_vuelta_a_pendiente_solo_con_cambio_real_y_aviso_en_configurador(self):
        from comunidades.servicios import configurar_huerto

        servicios.revisar_huerto(
            self.msp,
            self.huerto.pk,
            decision=Huerto.EstadoValidacion.VALIDADO,
            motivo="Validado inicial",
            configuracion_vista=servicios.marca_configuracion(self.huerto),
        )
        self.huerto.refresh_from_db()
        marca_antes = self.huerto.configuracion_actualizada

        # El configurador avisa antes de guardar mientras el huerto esté validado.
        self.client.force_login(self.responsable)
        pagina_conf = self.client.get(reverse("comunidades:configurar_huerto"))
        self.assertContains(pagina_conf, "volverá a estado pendiente de validación")

        # Guardar sin cambios reales (solo espacios) NO devuelve a pendiente ni crea revisión.
        configurar_huerto(
            actor=self.responsable,
            provincia=f" {self.huerto.provincia} ",
            parroquia=f" {self.huerto.parroquia} ",
            direccion=f" {self.huerto.direccion} ",
            area_m2=self.huerto.area_m2,
            disenos=list(self.huerto.disenos.all()),
            cerca=self.huerto.cerca,
            suelo=self.huerto.suelo,
            fuente_agua=self.huerto.fuente_agua,
            abonos=list(self.huerto.abonos.all()),
        )
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.VALIDADO)
        self.assertEqual(self.huerto.configuracion_actualizada, marca_antes)
        self.assertEqual(self.huerto.revisiones.count(), 1)

        # Un cambio real sí devuelve a pendiente y registra revisión con el responsable.
        configurar_huerto(
            actor=self.responsable,
            provincia=self.huerto.provincia,
            parroquia=self.huerto.parroquia,
            direccion=self.huerto.direccion,
            area_m2=Decimal("30.00"),
            disenos=list(self.huerto.disenos.all()),
            cerca=self.huerto.cerca,
            suelo=self.huerto.suelo,
            fuente_agua=self.huerto.fuente_agua,
            abonos=list(self.huerto.abonos.all()),
        )
        self.huerto.refresh_from_db()
        self.assertEqual(self.huerto.validacion_estado, Huerto.EstadoValidacion.PENDIENTE)
        self.assertGreater(self.huerto.configuracion_actualizada, marca_antes)
        ultima = self.huerto.revisiones.first()
        self.assertEqual(ultima.estado_resultante, Huerto.EstadoValidacion.PENDIENTE)
        self.assertEqual(ultima.motivo, "Cambio de configuración por el responsable")
        self.assertEqual(ultima.autor, self.responsable)
