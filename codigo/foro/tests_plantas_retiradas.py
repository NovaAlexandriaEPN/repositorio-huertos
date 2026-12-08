"""Foro con plantas retiradas del catálogo por el MSP (M3b)."""
from unittest import mock

from django.core.exceptions import ValidationError
from django.urls import reverse

from catalogo import servicios as servicios_catalogo
from catalogo.models import Planta
from catalogo.tests_gestion import GestionCatalogoBase

from . import servicios as servicios_foro
from .forms import TemaForm
from .models import Tema


class PlantaRetiradaEnForoTests(GestionCatalogoBase):
    def setUp(self):
        self.ruda = Planta.objects.create(codigo="ruda", nombre_comun="Ruda", fuentes=[{"titulo": "F"}])
        servicios_catalogo.retirar_planta(self.msp, "ruda")

    def test_foro_no_permite_elegir_una_planta_retirada(self):
        form = TemaForm()
        self.assertNotIn(self.ruda, form.fields["planta"].queryset)
        self.assertIn(self.planta, form.fields["planta"].queryset)
        enviado = TemaForm({"titulo": "Sobre la ruda", "texto": "Texto suficiente del tema", "planta": self.ruda.pk})
        self.assertFalse(enviado.is_valid())
        self.assertIn("planta", enviado.errors)
        with self.assertRaises(ValidationError):
            servicios_foro.crear_tema(self.participante, "Sobre la ruda", "Texto suficiente", planta=self.ruda)

    def test_foro_avisa_si_la_planta_se_retira_mientras_se_escribe_el_tema(self):
        self.client.force_login(self.participante)
        datos = {"titulo": "Sobre el matico", "texto": "Texto suficiente del tema", "planta": self.planta.pk}
        with mock.patch.object(servicios_foro, "crear_tema", side_effect=ValidationError("Esa planta fue retirada")):
            respuesta = self.client.post(reverse("foro:nuevo_tema"), datos)
        self.assertContains(respuesta, "Esa planta fue retirada")
        self.assertFalse(Tema.objects.filter(titulo="Sobre el matico").exists())

    def test_temas_existentes_con_planta_retirada_la_muestran_con_etiqueta(self):
        tema = Tema.objects.create(autor=self.participante, titulo="Ruda en casa", texto="Texto suficiente",
                                   planta=self.ruda)
        self.client.force_login(self.participante)
        for url in (reverse("foro:lista"), reverse("foro:tema", args=[tema.pk])):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), "Retirada del catálogo por el MSP")
