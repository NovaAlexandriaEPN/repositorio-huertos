"""Pruebas de las aceptaciones de términos, aviso de datos y reglas del foro (J4, HU-001)."""
from datetime import date

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .aviso import AVISO_DATOS_VERSION, REGLAS_FORO_VERSION, TERMINOS_VERSION
from .models import Usuario
from .pruebas import con_aceptaciones_vigentes
from .servicios import aceptaciones_pendientes, aceptar_condiciones, registrar_usuario


def usuario_base(**cambios):
    """Cuenta sin guardar con los datos mínimos del perfil."""
    datos = {
        "username": "persona_prueba",
        "nombre_completo": "Persona de prueba",
        "fecha_nacimiento": date(2000, 1, 1),
    }
    datos.update(cambios)
    return Usuario(**datos)


class CamposDeAceptacionTests(TestCase):
    """J4-01: cada aceptación guarda su fecha y su versión juntas."""

    def test_cuenta_nueva_empieza_sin_aceptaciones(self):
        usuario = usuario_base()
        usuario.set_password("Rama!Rio42Cobre")
        usuario.save()

        for prefijo in ("terminos", "reglas_foro"):
            with self.subTest(prefijo=prefijo):
                self.assertIsNone(getattr(usuario, f"{prefijo}_fecha"))
                self.assertEqual(getattr(usuario, f"{prefijo}_version"), "")

    def test_guarda_fecha_y_version_de_cada_aceptacion(self):
        ahora = timezone.now()
        usuario = usuario_base(
            terminos_fecha=ahora, terminos_version="1.0",
            reglas_foro_fecha=ahora, reglas_foro_version="1.0",
        )
        usuario.full_clean(exclude=["password"])
        usuario.save()

        usuario.refresh_from_db()
        self.assertEqual(usuario.terminos_version, "1.0")
        self.assertEqual(usuario.reglas_foro_version, "1.0")
        self.assertEqual(usuario.terminos_fecha, ahora)
        self.assertEqual(usuario.reglas_foro_fecha, ahora)

    def test_fecha_sin_version_o_version_sin_fecha_se_rechazan(self):
        ahora = timezone.now()
        casos = [
            {"terminos_fecha": ahora},
            {"terminos_version": "1.0"},
            {"reglas_foro_fecha": ahora},
            {"reglas_foro_version": "1.0"},
        ]
        for cambios in casos:
            with self.subTest(cambios=cambios):
                usuario = usuario_base(**cambios)
                with self.assertRaises(ValidationError):
                    usuario.full_clean(exclude=["password"])
                with self.assertRaises(IntegrityError), transaction.atomic():
                    usuario.save()
                self.assertFalse(Usuario.objects.exists())

    def test_campos_de_aceptacion_no_son_editables_en_formularios(self):
        for nombre in ("terminos_fecha", "terminos_version", "reglas_foro_fecha", "reglas_foro_version"):
            with self.subTest(campo=nombre):
                self.assertFalse(Usuario._meta.get_field(nombre).editable)


class RegistroConTresAceptacionesTests(TestCase):
    """J4-02: no se crea una cuenta sin marcar las tres casillas en su versión vigente."""

    def setUp(self):
        self.url = reverse("cuentas:registro")

    def datos(self, **cambios):
        datos = {
            "username": "nueva_cuenta",
            "nombre_completo": "Nueva Cuenta",
            "fecha_nacimiento": "2000-01-01",
            "genero": "",
            "talentos_ancestrales": "",
            "password1": "Rama!Rio42Cobre",
            "password2": "Rama!Rio42Cobre",
            "acepta_terminos": "on",
            "terminos_version": TERMINOS_VERSION,
            "acepta_aviso": "on",
            "aviso_version": AVISO_DATOS_VERSION,
            "acepta_reglas_foro": "on",
            "reglas_foro_version": REGLAS_FORO_VERSION,
        }
        datos.update(cambios)
        return datos

    def test_formulario_muestra_los_tres_textos_y_casillas_sin_marcar(self):
        respuesta = self.client.get(self.url)

        self.assertContains(respuesta, "Términos y condiciones de uso")
        self.assertContains(respuesta, "Aviso sobre el uso de tus datos")
        self.assertContains(respuesta, "Reglas de participación en el foro")
        formulario = respuesta.context["form"]
        for casilla in ("acepta_terminos", "acepta_aviso", "acepta_reglas_foro"):
            with self.subTest(casilla=casilla):
                self.assertFalse(formulario[casilla].value())
                self.assertContains(respuesta, f'name="{casilla}"')

    def test_registro_guarda_las_tres_versiones_con_la_misma_fecha(self):
        antes = timezone.now()

        respuesta = self.client.post(self.url, self.datos())

        self.assertRedirects(respuesta, reverse("cuentas:login"), fetch_redirect_response=False)
        usuario = Usuario.objects.get()
        self.assertEqual(usuario.terminos_version, TERMINOS_VERSION)
        self.assertEqual(usuario.consentimiento_version, AVISO_DATOS_VERSION)
        self.assertEqual(usuario.reglas_foro_version, REGLAS_FORO_VERSION)
        self.assertGreaterEqual(usuario.terminos_fecha, antes)
        self.assertEqual(usuario.terminos_fecha, usuario.consentimiento_fecha)
        self.assertEqual(usuario.reglas_foro_fecha, usuario.consentimiento_fecha)

    def test_falta_cualquiera_de_las_tres_casillas_y_no_se_crea_la_cuenta(self):
        mensajes = {
            "acepta_terminos": "Para crear tu cuenta debes aceptar los términos y condiciones.",
            "acepta_aviso": "Para crear tu cuenta debes aceptar el aviso de datos.",
            "acepta_reglas_foro": "Para crear tu cuenta debes aceptar las reglas del foro.",
        }
        for casilla, mensaje in mensajes.items():
            with self.subTest(casilla=casilla):
                datos = self.datos()
                del datos[casilla]

                respuesta = self.client.post(self.url, datos)

                self.assertEqual(respuesta.status_code, 200)
                self.assertFormError(respuesta.context["form"], casilla, mensaje)
                self.assertFalse(Usuario.objects.exists())

    def test_version_anterior_de_un_texto_exige_revisar_la_actual(self):
        casos = {
            "terminos_version": "Los términos y condiciones cambiaron.",
            "aviso_version": "El aviso de datos cambió.",
            "reglas_foro_version": "Las reglas del foro cambiaron.",
        }
        for campo, mensaje in casos.items():
            with self.subTest(campo=campo):
                respuesta = self.client.post(self.url, self.datos(**{campo: "0.9"}))

                self.assertContains(respuesta, mensaje)
                self.assertFalse(Usuario.objects.exists())

    def test_campos_extra_no_falsifican_las_aceptaciones(self):
        self.client.post(self.url, self.datos(
            terminos_fecha="2000-01-01T00:00:00Z", reglas_foro_fecha="2000-01-01T00:00:00Z",
        ))

        usuario = Usuario.objects.get()
        self.assertEqual(usuario.terminos_fecha.date(), timezone.now().date())
        self.assertEqual(usuario.reglas_foro_fecha.date(), timezone.now().date())

    def test_servicio_exige_cada_aceptacion_y_su_version_vigente(self):
        base = {
            "username": "servicio", "password": "Rama!Rio42Cobre",
            "nombre_completo": "Servicio", "fecha_nacimiento": date(2000, 1, 1),
            "acepta_terminos": True, "terminos_version": TERMINOS_VERSION,
            "acepta_aviso": True, "aviso_version": AVISO_DATOS_VERSION,
            "acepta_reglas_foro": True, "reglas_foro_version": REGLAS_FORO_VERSION,
        }
        for cambios in ({"acepta_terminos": False}, {"terminos_version": "0.9"},
                        {"acepta_reglas_foro": False}, {"reglas_foro_version": "0.9"},
                        {"acepta_aviso": False}, {"aviso_version": "0.9"}):
            with self.subTest(cambios=cambios):
                with self.assertRaises(ValidationError):
                    registrar_usuario(**{**base, **cambios})
                self.assertFalse(Usuario.objects.exists())


class PantallaDeAceptacionTests(TestCase):
    """J4-03: una cuenta sin las versiones vigentes acepta primero y luego sigue normalmente."""

    password = "Rama!Rio42Cobre"

    def setUp(self):
        self.url = reverse("cuentas:aceptar_condiciones")
        self.mi_huerto = reverse("actividades:mi_huerto")
        # Cuenta como las de V1: solo aceptó el aviso de datos 1.0.
        self.cuenta_v1 = Usuario.objects.create_user(
            username="cuenta_v1", password=self.password, nombre_completo="Cuenta de V1",
            fecha_nacimiento=date(1995, 3, 1), consentimiento_fecha=timezone.now(),
            consentimiento_version="1.0",
        )
        self.client.force_login(self.cuenta_v1)

    def datos(self, claves=("terminos", "aviso_datos", "reglas_foro"), **cambios):
        versiones = {"terminos": TERMINOS_VERSION, "aviso_datos": AVISO_DATOS_VERSION,
                     "reglas_foro": REGLAS_FORO_VERSION}
        datos = {}
        for clave in claves:
            datos[f"acepta_{clave}"] = "on"
            datos[f"version_{clave}"] = versiones[clave]
        datos.update(cambios)
        return datos

    def test_cuenta_de_v1_es_enviada_a_la_pantalla_con_su_destino(self):
        respuesta = self.client.get(self.mi_huerto)

        self.assertRedirects(respuesta, f"{self.url}?next=%2Factividades%2F", fetch_redirect_response=False)
        pantalla = self.client.get(respuesta.url)
        self.assertEqual(pantalla.status_code, 200)
        self.assertTemplateUsed(pantalla, "cuentas/aceptar_condiciones.html")
        self.assertIn("no-store", pantalla["Cache-Control"])

    def test_aceptar_todo_lleva_al_destino_y_luego_navega_normalmente(self):
        antes = timezone.now()

        respuesta = self.client.post(self.url, self.datos(next=self.mi_huerto))

        self.assertRedirects(respuesta, self.mi_huerto, fetch_redirect_response=False)
        self.cuenta_v1.refresh_from_db()
        self.assertEqual(self.cuenta_v1.terminos_version, TERMINOS_VERSION)
        self.assertEqual(self.cuenta_v1.consentimiento_version, AVISO_DATOS_VERSION)
        self.assertEqual(self.cuenta_v1.reglas_foro_version, REGLAS_FORO_VERSION)
        self.assertGreaterEqual(self.cuenta_v1.terminos_fecha, antes)
        siguiente = self.client.get(self.mi_huerto, follow=True)
        self.assertNotIn(self.url, [url for url, _ in siguiente.redirect_chain])
        self.assertEqual(siguiente.status_code, 200)

    def test_pantalla_muestra_solo_los_textos_pendientes(self):
        con_aviso_vigente = Usuario.objects.create_user(
            username="solo_aviso", password=self.password, nombre_completo="Solo aviso",
            fecha_nacimiento=date(1995, 3, 1), consentimiento_fecha=timezone.now(),
            consentimiento_version=AVISO_DATOS_VERSION,
        )
        self.client.force_login(con_aviso_vigente)

        respuesta = self.client.get(self.url)

        campos = respuesta.context["form"].fields
        self.assertIn("acepta_terminos", campos)
        self.assertIn("acepta_reglas_foro", campos)
        self.assertNotIn("acepta_aviso_datos", campos)
        self.assertContains(respuesta, "Términos y condiciones de uso")
        self.assertContains(respuesta, "Reglas de participación en el foro")

    def test_falta_una_casilla_o_version_anterior_no_guarda_nada(self):
        casos = [
            self.datos(claves=("terminos", "aviso_datos")),
            self.datos(version_reglas_foro="0.9"),
        ]
        for datos in casos:
            with self.subTest(datos=sorted(datos)):
                respuesta = self.client.post(self.url, datos)

                self.assertEqual(respuesta.status_code, 200)
                self.assertTrue(respuesta.context["form"].errors)
                self.cuenta_v1.refresh_from_db()
                self.assertEqual(self.cuenta_v1.terminos_version, "")
                self.assertEqual(self.cuenta_v1.consentimiento_version, "1.0")

    def test_otras_paginas_y_escrituras_quedan_bloqueadas_hasta_aceptar(self):
        for ruta in (reverse("cuentas:perfil"), reverse("catalogo:lista_plantas"),
                     reverse("comunidades:mi_comunidad")):
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 302)
                self.assertTrue(respuesta.url.startswith(self.url))

        respuesta = self.client.post(reverse("cuentas:perfil"), {"nombre_completo": "Cambiado"})
        self.assertRedirects(respuesta, self.url, fetch_redirect_response=False)
        self.cuenta_v1.refresh_from_db()
        self.assertEqual(self.cuenta_v1.nombre_completo, "Cuenta de V1")

    def test_puede_cerrar_sesion_sin_aceptar(self):
        respuesta = self.client.post(reverse("cuentas:logout"))

        self.assertRedirects(respuesta, reverse("cuentas:login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_archivos_subidos_no_se_redirigen(self):
        respuesta = self.client.get("/media/foro/no-existe.jpg")

        self.assertNotEqual(respuesta.status_code, 302)

    def test_destino_externo_se_ignora(self):
        respuesta = self.client.post(self.url, self.datos(next="https://sitio-ajeno.example/"))

        self.assertRedirects(respuesta, self.mi_huerto, fetch_redirect_response=False)

    def test_cuenta_al_dia_no_ve_la_pantalla(self):
        self.client.post(self.url, self.datos())

        respuesta = self.client.get(self.url)

        self.assertRedirects(respuesta, self.mi_huerto, fetch_redirect_response=False)

    def test_cuenta_msp_nueva_tambien_acepta_y_luego_va_a_su_inicio(self):
        msp = Usuario.objects.create_user(
            username="msp_nuevo", password=self.password, nombre_completo="MSP",
            fecha_nacimiento=date(1985, 1, 1), es_msp=True,
        )
        self.client.force_login(msp)

        self.assertEqual(self.client.get(reverse("catalogo:lista_plantas")).status_code, 302)
        respuesta = self.client.post(self.url, self.datos())

        self.assertEqual(respuesta.status_code, 302)
        self.assertNotIn(self.url, respuesta.url)
        msp.refresh_from_db()
        self.assertEqual(msp.reglas_foro_version, REGLAS_FORO_VERSION)

    def test_sin_sesion_no_interviene(self):
        self.client.logout()

        self.assertEqual(self.client.get(reverse("cuentas:login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("cuentas:registro")).status_code, 200)


class ServicioDeAceptacionesTests(TestCase):
    """Reglas de aceptaciones_pendientes y aceptar_condiciones sin pasar por las vistas."""

    def setUp(self):
        self.usuario = usuario_base()
        self.usuario.set_password("Rama!Rio42Cobre")
        self.usuario.save()

    def test_cuenta_sin_aceptaciones_tiene_los_tres_textos_pendientes(self):
        self.assertEqual(aceptaciones_pendientes(self.usuario), ["terminos", "aviso_datos", "reglas_foro"])

    def test_version_anterior_vuelve_a_quedar_pendiente(self):
        con_aceptaciones_vigentes(self.usuario)
        self.usuario.consentimiento_version = "1.0"

        self.assertEqual(aceptaciones_pendientes(self.usuario), ["aviso_datos"])

    def test_aceptar_solo_cambia_lo_pendiente(self):
        con_aceptaciones_vigentes(self.usuario)
        fecha_terminos = self.usuario.terminos_fecha
        Usuario.objects.filter(pk=self.usuario.pk).update(reglas_foro_version="0.9")
        self.usuario.refresh_from_db()

        aceptar_condiciones(actor=self.usuario, aceptadas={"reglas_foro": REGLAS_FORO_VERSION})

        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.reglas_foro_version, REGLAS_FORO_VERSION)
        self.assertEqual(self.usuario.terminos_fecha, fecha_terminos)
        self.assertEqual(aceptaciones_pendientes(self.usuario), [])

    def test_aceptar_exige_cada_pendiente_en_su_version_vigente(self):
        for aceptadas in ({"terminos": TERMINOS_VERSION, "aviso_datos": AVISO_DATOS_VERSION},
                          {"terminos": TERMINOS_VERSION, "aviso_datos": AVISO_DATOS_VERSION, "reglas_foro": "0.9"}):
            with self.subTest(aceptadas=aceptadas):
                with self.assertRaises(ValidationError):
                    aceptar_condiciones(actor=self.usuario, aceptadas=aceptadas)
                self.usuario.refresh_from_db()
                self.assertEqual(self.usuario.terminos_version, "")


class PerfilConTextosLegalesTests(TestCase):
    """J4-04: el perfil muestra qué versión aceptó la persona, cuándo, y los textos vigentes."""

    def test_perfil_muestra_version_y_fecha_de_cada_aceptacion(self):
        usuario = usuario_base()
        usuario.set_password("Rama!Rio42Cobre")
        usuario.save()
        con_aceptaciones_vigentes(usuario)
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse("cuentas:perfil"))

        self.assertEqual(respuesta.status_code, 200)
        fecha = timezone.localtime(usuario.terminos_fecha).strftime("%d/%m/%Y %H:%M")
        for titulo, version in (("Términos y condiciones de uso", TERMINOS_VERSION),
                                ("Aviso sobre el uso de tus datos", AVISO_DATOS_VERSION),
                                ("Reglas de participación en el foro", REGLAS_FORO_VERSION)):
            with self.subTest(titulo=titulo):
                self.assertContains(respuesta, f"<h3>{titulo}</h3>", html=True)
                self.assertContains(respuesta, f"Aceptaste la versión {version} el {fecha}.")
        self.assertEqual(len(respuesta.context["aceptaciones"]), 3)
        self.assertTrue(all(item["vigente"] for item in respuesta.context["aceptaciones"]))
