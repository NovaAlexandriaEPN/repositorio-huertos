"""Pruebas de la configuración por entorno (B1-01)."""
import importlib
import os
from unittest import mock

from django.test import SimpleTestCase

from huertos import settings as huertos_settings


class ConfiguracionPorEntornoTests(SimpleTestCase):
    def _recargar_settings(self, entorno):
        base = {'DJANGO_SECRET_KEY': 'clave-prueba-no-productiva-1234567890-abcdef'}
        base.update(entorno)
        with mock.patch.dict(os.environ, base, clear=True):
            return importlib.reload(huertos_settings)

    def tearDown(self):
        # Restaura la configuración original del proceso de pruebas.
        importlib.reload(huertos_settings)

    def test_valores_por_defecto_en_desarrollo(self):
        mod = self._recargar_settings({})
        self.assertTrue(mod.DEBUG)
        self.assertFalse(mod.SESSION_COOKIE_SECURE)
        self.assertFalse(mod.CSRF_COOKIE_SECURE)
        self.assertEqual(mod.SECURE_HSTS_SECONDS, 0)
        self.assertFalse(mod.SECURE_SSL_REDIRECT)
        self.assertEqual(mod.CSRF_TRUSTED_ORIGINS, [])
        self.assertEqual(mod.STATIC_ROOT, mod.BASE_DIR / 'staticfiles')

    def test_valores_seguros_en_produccion_sin_ssl_redirect(self):
        mod = self._recargar_settings(
            {
                'DJANGO_DEBUG': '0',
                'DJANGO_ALLOWED_HOSTS': 'huertosnova.pythonanywhere.com',
                'DJANGO_CSRF_TRUSTED_ORIGINS': 'https://huertosnova.pythonanywhere.com, https://otro.ejemplo.com ',
                'DJANGO_SSL_REDIRECT': '0',
            }
        )
        self.assertFalse(mod.DEBUG)
        self.assertIn('huertosnova.pythonanywhere.com', mod.ALLOWED_HOSTS)
        self.assertEqual(
            mod.CSRF_TRUSTED_ORIGINS,
            ['https://huertosnova.pythonanywhere.com', 'https://otro.ejemplo.com'],
        )
        self.assertTrue(mod.SESSION_COOKIE_SECURE)
        self.assertTrue(mod.CSRF_COOKIE_SECURE)
        self.assertEqual(mod.SECURE_HSTS_SECONDS, 3600)
        self.assertFalse(mod.SECURE_SSL_REDIRECT)

    def test_produccion_con_ssl_redirect_activa_proxy_header(self):
        mod = self._recargar_settings(
            {
                'DJANGO_DEBUG': '0',
                'DJANGO_SSL_REDIRECT': '1',
            }
        )
        self.assertTrue(mod.SECURE_SSL_REDIRECT)
        self.assertEqual(mod.SECURE_PROXY_SSL_HEADER, ('HTTP_X_FORWARDED_PROTO', 'https'))

    def test_ssl_redirect_ignorado_si_debug_esta_activo(self):
        mod = self._recargar_settings(
            {
                'DJANGO_DEBUG': '1',
                'DJANGO_SSL_REDIRECT': '1',
            }
        )
        self.assertTrue(mod.DEBUG)
        self.assertFalse(mod.SECURE_SSL_REDIRECT)
