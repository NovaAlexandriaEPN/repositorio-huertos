"""Pruebas de las aceptaciones de términos, aviso de datos y reglas del foro (J4, HU-001)."""
from datetime import date

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from .models import Usuario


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
