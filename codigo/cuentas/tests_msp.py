"""Pruebas del perfil MSP, permisos, comando crear_cuenta_msp y restricciones (B1-03)."""
import datetime
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.core.management.base import CommandError
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from comunidades.servicios import crear_comunidad, rechazar_si_es_msp, unirse_comunidad
from cuentas.aviso import AVISO_DATOS_VERSION
from cuentas.forms import RegistroForm
from cuentas.permisos import es_msp, msp_requerido, url_inicio_para
from cuentas.pruebas import con_aceptaciones_vigentes

Usuario = get_user_model()


class PerfilMSPPermisosTests(TestCase):
    def setUp(self):
        self.participante = Usuario.objects.create_user(
            username="ana_huerto",
            password="ClaveSegura2026!",
            nombre_completo="Ana Participante",
            fecha_nacimiento=datetime.date(1998, 5, 10),
            consentimiento_fecha=timezone.now(),
            consentimiento_version=AVISO_DATOS_VERSION,
        )
        self.msp = Usuario.objects.create_user(
            username="msp_supervisor",
            password="ClaveSegura2026!",
            nombre_completo="Supervisor MSP",
            fecha_nacimiento=datetime.date(1985, 3, 20),
            es_msp=True,
            consentimiento_fecha=timezone.now(),
            consentimiento_version=AVISO_DATOS_VERSION,
        )
        con_aceptaciones_vigentes(self.participante)
        con_aceptaciones_vigentes(self.msp)

    def test_usuario_por_defecto_no_es_msp_y_no_se_expone_en_registro(self):
        self.assertFalse(self.participante.es_msp)
        self.assertNotIn("es_msp", RegistroForm().fields)

    def test_es_msp_y_decorador_msp_requerido(self):
        self.assertTrue(es_msp(self.msp))
        self.assertFalse(es_msp(self.participante))

        @msp_requerido
        def vista_protegida(request):
            return HttpResponse("ok")

        rf = RequestFactory()
        req_msp = rf.get("/supervision/")
        req_msp.user = self.msp
        self.assertEqual(vista_protegida(req_msp).status_code, 200)

        req_part = rf.get("/supervision/")
        req_part.user = self.participante
        with self.assertRaises(PermissionDenied):
            vista_protegida(req_part)

    def test_comando_crear_cuenta_msp_crea_cuenta_y_valida_clave(self):
        salida = StringIO()
        with mock.patch("getpass.getpass", side_effect=["ClaveMspFuerte2026!", "ClaveMspFuerte2026!"]):
            call_command(
                "crear_cuenta_msp",
                username="msp_nuevo",
                nombre="Dra. Elena Torres",
                stdout=salida,
            )
        creado = Usuario.objects.get(username="msp_nuevo")
        self.assertTrue(creado.es_msp)
        self.assertTrue(creado.is_active)
        self.assertTrue(creado.check_password("ClaveMspFuerte2026!"))
        self.assertIn("msp_nuevo", salida.getvalue())

    def test_comando_crear_cuenta_msp_rechaza_claves_debiles_o_distintas(self):
        with mock.patch("getpass.getpass", side_effect=["ClaveA2026!", "ClaveB2026!"]):
            with self.assertRaises(CommandError):
                call_command("crear_cuenta_msp", username="msp_err1", nombre="Error Uno")

        with mock.patch("getpass.getpass", side_effect=["1234", "1234"]):
            with self.assertRaises(CommandError):
                call_command("crear_cuenta_msp", username="msp_err2", nombre="Error Dos")

    def test_comando_crear_cuenta_msp_no_acepta_argumento_password(self):
        with self.assertRaises(TypeError):
            call_command(
                "crear_cuenta_msp",
                username="msp_arg",
                nombre="No Permitido",
                password="ClaveNoPermitida2026!",
            )

    def test_msp_no_puede_crear_ni_unirse_a_comunidad(self):
        with self.assertRaises(PermissionDenied):
            rechazar_si_es_msp(self.msp)

        with self.assertRaises(PermissionDenied):
            crear_comunidad(
                actor=self.msp,
                nombre="Comunidad MSP",
                tipo="rural",
                contacto_nombre="Supervisor",
                contacto_telefono="0999999999",
                contacto_correo="msp@ejemplo.ec",
            )

        with self.assertRaises(PermissionDenied):
            unirse_comunidad(actor=self.msp, codigo_invitacion="ABCDEF123456")

        self.client.force_login(self.msp)
        self.assertEqual(self.client.get(reverse("comunidades:crear")).status_code, 403)
        self.assertEqual(self.client.get(reverse("comunidades:unirse")).status_code, 403)
        self.assertEqual(self.client.get(reverse("comunidades:mi_comunidad")).status_code, 403)

    def test_msp_entra_por_su_ruta_de_inicio(self):
        self.client.force_login(self.msp)
        resp = self.client.get(reverse("inicio"))
        self.assertRedirects(resp, reverse(url_inicio_para(self.msp)))
