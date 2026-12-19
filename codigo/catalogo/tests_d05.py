"""D-05: enlace roto de una fuente de la ficha de Chilca."""

import importlib
from io import StringIO

from django.apps import apps
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from catalogo import datos
from catalogo.models import Planta

migracion = importlib.import_module("catalogo.migrations.0005_enlace_fuente_chilca")


def enlaces_de_chilca(fuentes):
    return [f.get("url") for f in fuentes if isinstance(f, dict)]


class DatosChilcaTests(SimpleTestCase):
    def test_los_datos_ya_no_traen_el_enlace_roto(self):
        chilca = next(p for p in datos.PLANTAS if p["codigo"] == "chilca")
        enlaces = enlaces_de_chilca(chilca["fuentes"])
        self.assertNotIn(migracion.ENLACE_ROTO, enlaces)
        self.assertIn(migracion.ENLACE_NUEVO, enlaces)


class MigracionEnlaceChilcaTests(TestCase):
    def setUp(self):
        call_command("cargar_catalogo", stdout=StringIO())
        self.chilca = Planta.objects.get(codigo="chilca")

    def test_cambia_solo_esa_fuente_en_una_base_anterior(self):
        anteriores = [dict(f, url=migracion.ENLACE_ROTO) if f.get("url") == migracion.ENLACE_NUEVO else f
                      for f in self.chilca.fuentes]
        Planta.objects.filter(pk=self.chilca.pk).update(fuentes=anteriores)
        otra = Planta.objects.exclude(codigo="chilca").first()
        fuentes_otra = otra.fuentes

        migracion.cambiar_enlace(apps, None)

        self.chilca.refresh_from_db()
        otra.refresh_from_db()
        self.assertEqual(self.chilca.fuentes, [dict(f, url=migracion.ENLACE_NUEVO)
                                               if f.get("url") == migracion.ENLACE_ROTO else f for f in anteriores])
        self.assertNotIn(migracion.ENLACE_ROTO, enlaces_de_chilca(self.chilca.fuentes))
        self.assertEqual(otra.fuentes, fuentes_otra)

    def test_no_cambia_nada_si_la_ficha_ya_esta_al_dia(self):
        antes = self.chilca.fuentes
        migracion.cambiar_enlace(apps, None)
        self.chilca.refresh_from_db()
        self.assertEqual(self.chilca.fuentes, antes)
