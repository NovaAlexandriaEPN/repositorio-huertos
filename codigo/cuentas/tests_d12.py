"""D-12 (CP-20, paso 4): contenido de los cuatro puntos nuevos del aviso de datos 2.0.

Alcance V2, sección de cuentas: además de lo de V1, el aviso 2.0 informa que el MSP consulta
la información de los huertos, el contacto de la comunidad, los nombres del historial y las
fotos de evidencia; que el mapa muestra una ubicación aproximada; que las publicaciones del
foro muestran el nombre de su autor, y que las fotos no deben mostrar rostros ni datos personales.
"""

from datetime import date

from django.test import TestCase
from django.urls import reverse

from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes

from .aviso import AVISO_DATOS_SECCIONES, AVISO_DATOS_VERSION

# Cada punto del alcance con las frases que deben estar en el aviso.
PUNTOS_AVISO_2_0 = {
    "El MSP consulta huertos, contacto, nombres del historial y fotos de evidencia": (
        "Una cuenta de supervisión del MSP consulta la información de los huertos",
        "el contacto del responsable de la comunidad",
        "los nombres que aparecen en el historial",
        "actividades con sus fotos de evidencia",
    ),
    "El mapa muestra una ubicación aproximada del huerto": (
        "el mapa muestra a otras comunidades una ubicación aproximada",
    ),
    "Las publicaciones del foro muestran el nombre de su autor": (
        "Cada tema o respuesta que publiques muestra tu nombre",
    ),
    "Las fotos no deben mostrar rostros ni datos personales": (
        "no deben mostrar rostros ni datos personales",
    ),
}


def _texto_aviso():
    return " ".join(f"{titulo} {texto}" for titulo, texto in AVISO_DATOS_SECCIONES)


class ContenidoAvisoDatos20Tests(TestCase):
    def test_la_version_vigente_es_2_0(self):
        self.assertEqual(AVISO_DATOS_VERSION, "2.0")

    def test_el_aviso_incluye_los_cuatro_puntos_nuevos(self):
        texto = _texto_aviso()
        for punto, frases in PUNTOS_AVISO_2_0.items():
            for frase in frases:
                with self.subTest(punto=punto, frase=frase):
                    self.assertIn(frase, texto)

    def test_el_registro_muestra_los_cuatro_puntos_antes_de_aceptar(self):
        respuesta = self.client.get(reverse("cuentas:registro"))
        for punto, frases in PUNTOS_AVISO_2_0.items():
            with self.subTest(punto=punto):
                self.assertContains(respuesta, frases[0])

    def test_el_perfil_permite_consultar_los_cuatro_puntos_despues(self):
        usuario = con_aceptaciones_vigentes(
            Usuario.objects.create_user(
                username="aviso_d12", nombre_completo="Aviso Prueba", fecha_nacimiento=date(2000, 1, 1)
            )
        )
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("cuentas:perfil"))
        for punto, frases in PUNTOS_AVISO_2_0.items():
            with self.subTest(punto=punto):
                self.assertContains(respuesta, frases[0])
