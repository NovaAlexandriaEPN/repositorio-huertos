"""D-04 (CP-17, paso 9, y CP-20, paso 10): el panel del MSP se lee sin cortes en pantallas angostas."""

from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse

from .tests import SupervisionBaseTestCase

COLUMNAS = ("Comunidad", "Tipo", "Provincia y parroquia", "Estado", "Ubicación en el mapa", "Última revisión")


class PanelResponsivoTests(SupervisionBaseTestCase):
    def test_cada_dato_lleva_su_nombre_para_mostrarse_en_bloque(self):
        self._crear_comunidad_y_huerto("d04", nombre_comunidad="Huerto Panel D04")
        self.client.force_login(self.msp)
        respuesta = self.client.get(reverse("supervision:panel"))
        self.assertContains(respuesta, 'class="tabla-calendario tabla-panel"')
        for columna in COLUMNAS:
            with self.subTest(columna=columna):
                self.assertContains(respuesta, f'data-titulo="{columna}"')
        self.assertContains(respuesta, 'class="celda-accion"')
        self.assertContains(respuesta, "Ver ficha")


class EstilosPanelTests(SimpleTestCase):
    def test_el_boton_no_se_parte_y_la_tabla_se_apila_antes_de_desbordar(self):
        css = Path(settings.BASE_DIR, "static", "css", "estilos.css").read_text(encoding="utf-8")
        self.assertIn(".tabla-panel .celda-accion, .tabla-panel .celda-accion .boton", css)
        bloque = css.split("@media (max-width: 1100px) {", 1)[1].split("\n}\n", 1)[0]
        self.assertIn(".tabla-panel, .tabla-panel tbody, .tabla-panel tr, .tabla-panel td { display: block; }", bloque)
        self.assertIn(".tabla-panel td::before { content: attr(data-titulo);", bloque)
