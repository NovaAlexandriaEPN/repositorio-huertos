"""D-03: los errores del registro y del configurador también se muestran junto a cada campo."""

import re
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from comunidades.servicios import crear_comunidad
from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes


def errores_junto_al_campo(html, nombre):
    """Errores que aparecen después del campo `nombre` y antes del siguiente campo del formulario."""
    inicio = html.rfind(f'name="{nombre}"')  # en las casillas múltiples, la última casilla del grupo
    if inicio < 0:
        return []
    siguiente = re.search(r'name="|</fieldset>', html[inicio + len(nombre) + 7:])
    bloque = html[inicio:inicio + len(nombre) + 7 + (siguiente.start() if siguiente else len(html))]
    return re.findall(r'<p class="error-campo">(.*?)</p>', bloque)


class ErroresJuntoAlCampoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        cls.responsable = con_aceptaciones_vigentes(Usuario.objects.create_user(
            username="responsable_d03", password="ClaveDePrueba_2026!", nombre_completo="Responsable D03",
            fecha_nacimiento=timezone.localdate() - timedelta(days=7000)))
        crear_comunidad(actor=cls.responsable, nombre="Comunidad D03", tipo="barrio", contacto_nombre="Responsable",
                        contacto_telefono="0990000000", contacto_correo="ficticio@example.com")

    def test_registro_vacio_muestra_cada_error_junto_a_su_campo(self):
        respuesta = self.client.post(reverse("cuentas:registro"), {})
        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.content.decode()
        self.assertIn("Revisa estos datos", html)
        form = respuesta.context["form"]
        for nombre in ("nombre_completo", "fecha_nacimiento", "username", "password1", "password2",
                       "acepta_terminos", "acepta_aviso", "acepta_reglas_foro"):
            with self.subTest(campo=nombre):
                self.assertTrue(form.errors.get(nombre))
                self.assertEqual(errores_junto_al_campo(html, nombre), list(form.errors[nombre]))

    def test_configurador_vacio_muestra_cada_error_junto_a_su_campo_incluidos_los_disenos(self):
        self.client.force_login(self.responsable)
        respuesta = self.client.post(reverse("comunidades:configurar_huerto"), {})
        self.assertEqual(respuesta.status_code, 200)
        html = respuesta.content.decode()
        self.assertIn("Revisa estos datos", html)
        form = respuesta.context["form"]
        for nombre in ("provincia", "parroquia", "direccion", "area_m2", "disenos", "cerca", "suelo",
                       "fuente_agua", "abonos"):
            with self.subTest(campo=nombre):
                self.assertTrue(form.errors.get(nombre))
                self.assertEqual(errores_junto_al_campo(html, nombre), list(form.errors[nombre]))

    def test_sin_errores_no_hay_mensajes_junto_a_los_campos(self):
        self.client.force_login(self.responsable)
        self.assertNotContains(self.client.get(reverse("comunidades:configurar_huerto")), 'class="error-campo"')
        self.client.logout()
        self.assertNotContains(self.client.get(reverse("cuentas:registro")), 'class="error-campo"')
