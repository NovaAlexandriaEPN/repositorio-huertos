"""Pruebas de las aceptaciones de términos, aviso de datos y reglas del foro (J4, HU-001)."""
from datetime import date

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .aviso import AVISO_DATOS_VERSION, REGLAS_FORO_VERSION, TERMINOS_VERSION
from .models import Usuario
from .servicios import registrar_usuario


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
