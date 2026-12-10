"""Pruebas de M3b: foto de la ficha, retirar y reactivar, y solo plantas activas para elegir."""
import shutil
import tempfile
from io import BytesIO, StringIO
from unittest import mock

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError
from django.test import override_settings
from django.urls import reverse
from PIL import Image

from comunidades.forms import ElegirPlantaForm
from comunidades.models import Huerto
from huertos.imagenes import procesar_imagen

from . import servicios
from .forms import PlantaForm
from .models import Planta
from .tests_gestion import CREDITOS_MATICO, GestionCatalogoBase, _crear_usuario, _post_edicion, _post_valido

MEDIA_PRUEBAS = tempfile.mkdtemp(prefix="huertos_m3b_")


def _png(nombre="hoja.png", color=(40, 120, 60)):
    contenido = BytesIO()
    Image.new("RGB", (64, 48), color).save(contenido, "PNG")
    return SimpleUploadedFile(nombre, contenido.getvalue(), content_type="image/png")


CREDITOS_NUEVOS = {
    "imagen_descripcion": "Hojas verdes de toronjil en maceta",
    "imagen_autor": "Equipo MSP",
    "imagen_fuente": "https://ejemplo.org/foto",
    "imagen_licencia": "CC BY 4.0 - https://creativecommons.org/licenses/by/4.0/",
}


@override_settings(MEDIA_ROOT=MEDIA_PRUEBAS)
class FotoTests(GestionCatalogoBase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_PRUEBAS, ignore_errors=True)

    def setUp(self):
        self.client.force_login(self.msp)

    def _existe(self, nombre):
        return Planta._meta.get_field("imagen_archivo").storage.exists(nombre)

    def test_crear_con_foto_la_procesa_y_la_muestra_con_sus_creditos(self):
        respuesta = self.client.post(self.url_crear, {**_post_valido(), **CREDITOS_NUEVOS, "foto": _png()})
        self.assertEqual(respuesta.status_code, 302)
        planta = Planta.objects.get(codigo="toronjil")
        self.assertRegex(planta.imagen_archivo.name, r"^catalogo/\d{4}/\d{2}/[0-9a-f]{32}\.(png|jpg)$")
        self.assertTrue(self._existe(planta.imagen_archivo.name))
        self.assertEqual(planta.imagen_descripcion, CREDITOS_NUEVOS["imagen_descripcion"])
        ficha = self.client.get(respuesta["Location"])
        self.assertContains(ficha, f'src="{planta.imagen_archivo.url}"')
        self.assertContains(ficha, f'alt="{CREDITOS_NUEVOS["imagen_descripcion"]}"')
        self.assertContains(ficha, "Foto: Equipo MSP")
        self.assertContains(ficha, 'href="https://creativecommons.org/licenses/by/4.0/"')
        self.assertNotContains(ficha, "copia reducida")
        lista = self.client.get(reverse("catalogo:lista_plantas"))
        self.assertContains(lista, f'src="{planta.imagen_archivo.url}"')

    def test_foto_exige_descripcion_autor_fuente_y_licencia(self):
        respuesta = self.client.post(self.url_crear, {**_post_valido(), "foto": _png()})
        self.assertEqual(respuesta.status_code, 400)
        self.assertContains(respuesta, "Describe la foto en 5 a 150 caracteres.", status_code=400)
        self.assertContains(
            respuesta, '<p class="error-campo">Obligatorio si la ficha tiene foto.</p>', count=3, status_code=400
        )
        self.assertContains(respuesta, "Vuelve a elegir la foto", status_code=400)
        self.assertFalse(Planta.objects.filter(codigo="toronjil").exists())

    def test_creditos_sin_foto_se_rechazan(self):
        respuesta = self.client.post(self.url_crear, {**_post_valido(), "imagen_autor": "Alguien"})
        self.assertContains(respuesta, "Sube la foto a la que corresponden estos datos", status_code=400)

    def test_archivo_que_no_es_imagen_se_rechaza(self):
        falso = SimpleUploadedFile("hoja.png", b"<?php echo 1; ?>", content_type="image/png")
        respuesta = self.client.post(self.url_crear, {**_post_valido(), **CREDITOS_NUEVOS, "foto": falso})
        self.assertEqual(respuesta.status_code, 400)
        self.assertFalse(Planta.objects.filter(codigo="toronjil").exists())

    def test_enlaces_de_fuente_y_licencia_deben_ser_web(self):
        casos = {
            "imagen_fuente": ("javascript:alert(1)", "que empiece con https:// o http://"),
            "imagen_licencia": ("CC BY - javascript:alert(1)", "El enlace de la licencia"),
        }
        for campo, (valor, mensaje) in casos.items():
            with self.subTest(campo=campo):
                datos = {**_post_valido(), **CREDITOS_NUEVOS, campo: valor, "foto": _png()}
                self.assertContains(self.client.post(self.url_crear, datos), mensaje, status_code=400)

    def test_reemplazar_la_foto_borra_la_anterior_al_confirmar(self):
        self.client.post(self.url_editar, {**_post_edicion(nombre_comun="Matico"), **CREDITOS_NUEVOS, "foto": _png()})
        primera = Planta.objects.get(codigo="matico").imagen_archivo.name
        with self.captureOnCommitCallbacks(execute=True):
            respuesta = self.client.post(self.url_editar, {
                **_post_edicion(nombre_comun="Matico", version=self._version()), **CREDITOS_NUEVOS,
                "imagen_fuente": "https://ejemplo.org/otra-foto", "foto": _png("otra.png", (200, 30, 30)),
            })
        self.assertEqual(respuesta.status_code, 302)
        segunda = Planta.objects.get(codigo="matico").imagen_archivo.name
        self.assertNotEqual(primera, segunda)
        self.assertFalse(self._existe(primera))
        self.assertTrue(self._existe(segunda))

    def test_foto_nueva_reemplaza_la_foto_inicial_y_pide_sus_propios_creditos(self):
        # Con los créditos de la foto inicial (fuente igual) no se acepta: serían de otra foto.
        repetidos = {**_post_edicion(nombre_comun="Matico"), "imagen_descripcion": "Hojas de matico",
                     "foto": _png()}
        respuesta = self.client.post(self.url_editar, repetidos)
        self.assertContains(respuesta, "Es la fuente de la foto anterior", status_code=400)
        respuesta = self.client.post(self.url_editar, {**_post_edicion(nombre_comun="Matico"), **CREDITOS_NUEVOS,
                                                       "foto": _png()})
        self.assertEqual(respuesta.status_code, 302)
        planta = Planta.objects.get(codigo="matico")
        self.assertIsNone(planta.imagen_ruta)
        self.assertEqual(planta.imagen_autor, CREDITOS_NUEVOS["imagen_autor"])
        self.assertEqual(planta.foto_url, planta.imagen_archivo.url)

    def test_quitar_la_foto_deja_la_ficha_sin_foto_ni_creditos(self):
        self.client.post(self.url_editar, {**_post_edicion(nombre_comun="Matico"), **CREDITOS_NUEVOS, "foto": _png()})
        subida = Planta.objects.get(codigo="matico").imagen_archivo.name
        formulario = self.client.get(self.url_editar)
        self.assertContains(formulario, "Quitar la foto")
        with self.captureOnCommitCallbacks(execute=True):
            respuesta = self.client.post(self.url_editar, {
                **_post_edicion(nombre_comun="Matico", version=self._version()), **CREDITOS_NUEVOS,
                "quitar_foto": "on", "imagen_fuente": "no es un enlace",
            })
        self.assertEqual(respuesta.status_code, 302)
        planta = Planta.objects.get(codigo="matico")
        self.assertFalse(planta.imagen_archivo)
        self.assertIsNone(planta.imagen_ruta)
        self.assertEqual(planta.imagen_descripcion, "")
        self.assertIsNone(planta.imagen_autor)
        self.assertIsNone(planta.imagen_licencia)
        self.assertFalse(self._existe(subida))
        self.assertIsNone(planta.foto_url)
        ficha = self.client.get(reverse("catalogo:detalle_planta", args=["matico"]))
        self.assertContains(ficha, "Foto pendiente")
        self.assertNotContains(self.client.get(self.url_editar), 'name="quitar_foto"')

    def test_quitar_la_foto_inicial(self):
        self.client.post(self.url_editar, {**_post_edicion(nombre_comun="Matico"), "quitar_foto": "on"})
        planta = Planta.objects.get(codigo="matico")
        self.assertIsNone(planta.imagen_ruta)
        self.assertIsNone(planta.imagen_autor)
        self.assertIsNone(planta.foto_url)

    def test_si_falla_el_guardado_no_queda_la_foto_nueva_en_el_disco(self):
        guardar = Planta.save
        guardadas = []

        def guardar_y_fallar(planta, *args, **kwargs):
            guardar(planta, *args, **kwargs)
            guardadas.append(planta.imagen_archivo.name)
            raise IntegrityError("simulado")

        datos = _post_valido()
        datos.update(CREDITOS_NUEVOS)
        form = PlantaForm({**datos}, {"foto": _png()})
        self.assertTrue(form.is_valid(), form.errors)
        with mock.patch.object(Planta, "save", guardar_y_fallar), self.assertRaises(ValidationError):
            servicios.crear_planta(self.msp, form.datos_ficha())
        self.assertEqual(len(guardadas), 1)
        self.assertFalse(self._existe(guardadas[0]))

    def test_foto_marcada_como_no_verificada_no_se_muestra(self):
        Planta.objects.filter(pk=self.planta.pk).update(campos_no_verificados=["imagen_ruta"])
        ficha = self.client.get(reverse("catalogo:detalle_planta", args=["matico"]))
        self.assertContains(ficha, "Foto pendiente de verificar.")
        self.assertNotContains(ficha, "img/plantas/matico.jpg")
        self.assertContains(self.client.get(self.url_editar), "está marcada como no verificada")

    def test_doble_envio_con_foto_no_da_error_ni_deja_otra_foto(self):
        datos = {**_post_edicion(nombre_comun="Matico", version=self._version()), **CREDITOS_NUEVOS}
        self.assertEqual(self.client.post(self.url_editar, {**datos, "foto": _png()}).status_code, 302)
        guardada = Planta.objects.get(codigo="matico")
        almacen = Planta._meta.get_field("imagen_archivo").storage
        carpeta = guardada.imagen_archivo.name.rsplit("/", 1)[0]
        archivos_antes = set(almacen.listdir(carpeta)[1])
        segundo = self.client.post(self.url_editar, {**datos, "foto": _png()})
        self.assertEqual(segundo.status_code, 302)
        actual = Planta.objects.get(codigo="matico")
        self.assertEqual(actual.imagen_archivo.name, guardada.imagen_archivo.name)
        self.assertEqual(actual.actualizada_fecha, guardada.actualizada_fecha)
        self.assertEqual(set(almacen.listdir(carpeta)[1]), archivos_antes)

    def test_otra_foto_desde_otra_pestana_avisa_del_conflicto(self):
        datos = {**_post_edicion(nombre_comun="Matico", version=self._version()), **CREDITOS_NUEVOS}
        self.assertEqual(self.client.post(self.url_editar, {**datos, "foto": _png()}).status_code, 302)
        guardada = Planta.objects.get(codigo="matico").imagen_archivo.name
        otra = self.client.post(self.url_editar, {**datos, "foto": _png("b.png", (200, 30, 30))})
        self.assertContains(otra, "Esta ficha se guardó de nuevo mientras la editabas", status_code=400)
        self.assertEqual(Planta.objects.get(codigo="matico").imagen_archivo.name, guardada)

    def test_licencia_con_raya_tambien_valida_su_enlace(self):
        datos = {**_post_valido(), **CREDITOS_NUEVOS, "foto": _png(),
                 "imagen_licencia": "CC BY \u2014 ftp://ejemplo.org"}
        self.assertContains(self.client.post(self.url_crear, datos), "El enlace de la licencia", status_code=400)

    def test_solo_se_borran_fotos_de_la_carpeta_del_catalogo(self):
        almacen = Planta._meta.get_field("imagen_archivo").storage
        with mock.patch.object(almacen, "delete") as borrar:
            servicios._borrar_foto("foro/2026/12/a.jpg")
            servicios._borrar_foto("")
            borrar.assert_not_called()
            servicios._borrar_foto("catalogo/2026/12/a.jpg")
            borrar.assert_called_once_with("catalogo/2026/12/a.jpg")

    def _version(self):
        return servicios.version_ficha(Planta.objects.get(codigo="matico"))


class RetiroTests(GestionCatalogoBase):
    def setUp(self):
        self.url_retirar = reverse("catalogo:retirar_planta", args=["matico"])
        self.url_reactivar = reverse("catalogo:reactivar_planta", args=["matico"])

    def test_retirar_pide_confirmacion_y_luego_retira(self):
        self.client.force_login(self.msp)
        confirmacion = self.client.get(self.url_retirar)
        self.assertContains(confirmacion, "¿Retirar Matico del catálogo?")
        self.assertContains(confirmacion, "Huertos que la tienen")
        self.assertContains(confirmacion, "No se borra nada")
        self.assertContains(confirmacion, "Confirmar retiro")
        self.assertTrue(Planta.objects.get(codigo="matico").activa)
        respuesta = self.client.post(self.url_retirar)
        self.assertRedirects(respuesta, self.url_lista, fetch_redirect_response=False)
        planta = Planta.objects.get(codigo="matico")
        self.assertFalse(planta.activa)
        self.assertEqual(planta.actualizada_por, self.msp)
        lista = self.client.get(self.url_lista)
        self.assertContains(lista, "Matico se retiró del catálogo.")
        self.assertContains(lista, "Retirada")
        self.assertContains(lista, self.url_reactivar)

    def test_planta_retirada_no_sale_en_el_catalogo_pero_su_ficha_sigue_con_etiqueta(self):
        servicios.retirar_planta(self.msp, "matico")
        self.client.force_login(self.participante)
        self.assertNotContains(self.client.get(reverse("catalogo:lista_plantas")), "Matico")
        ficha = self.client.get(reverse("catalogo:detalle_planta", args=["matico"]))
        self.assertEqual(ficha.status_code, 200)
        self.assertContains(ficha, "Retirada del catálogo por el MSP")

    def test_reactivar_la_devuelve_al_catalogo(self):
        servicios.retirar_planta(self.msp, "matico")
        self.client.force_login(self.msp)
        self.assertContains(self.client.get(self.url_reactivar), "Confirmar reactivación")
        self.client.post(self.url_reactivar)
        self.assertTrue(Planta.objects.get(codigo="matico").activa)
        self.assertContains(self.client.get(reverse("catalogo:lista_plantas")), "Matico")

    def test_doble_envio_o_estado_repetido_no_da_error(self):
        self.client.force_login(self.msp)
        self.client.post(self.url_retirar)
        segundo = self.client.post(self.url_retirar)
        self.assertRedirects(segundo, self.url_lista, fetch_redirect_response=False)
        self.assertContains(self.client.get(self.url_lista), "ya estaba retirada")
        # Abrir otra vez la confirmación de algo que ya pasó lleva a la lista.
        self.assertRedirects(self.client.get(self.url_retirar), self.url_lista, fetch_redirect_response=False)
        with self.assertRaises(ValidationError):
            servicios.retirar_planta(self.msp, "matico")

    def test_otros_perfiles_no_pueden_retirar_ni_reactivar(self):
        self.client.force_login(self.participante)
        for url in (self.url_retirar, self.url_reactivar):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url).status_code, 403)
        self.assertTrue(Planta.objects.get(codigo="matico").activa)
        for usuario in (None, self.participante):
            with self.assertRaises(PermissionDenied):
                servicios.retirar_planta(usuario, "matico")
            with self.assertRaises(PermissionDenied):
                servicios.reactivar_planta(usuario, "matico")

    def test_anonimo_va_al_inicio_de_sesion(self):
        respuesta = self.client.post(self.url_retirar)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("cuentas:login"), respuesta["Location"])
        self.assertTrue(Planta.objects.get(codigo="matico").activa)

    def test_planta_inexistente_da_404(self):
        self.client.force_login(self.msp)
        self.assertEqual(self.client.get(reverse("catalogo:retirar_planta", args=["no-existe"])).status_code, 404)

    def test_editar_sigue_disponible_para_una_planta_retirada(self):
        servicios.retirar_planta(self.msp, "matico")
        self.client.force_login(self.msp)
        version = servicios.version_ficha(Planta.objects.get(codigo="matico"))
        respuesta = self.client.post(self.url_editar, _post_edicion(nombre_comun="Matico", version=version))
        self.assertEqual(respuesta.status_code, 302)
        self.assertFalse(Planta.objects.get(codigo="matico").activa)


class PlantasActivasTests(GestionCatalogoBase):
    def setUp(self):
        self.ruda = Planta.objects.create(codigo="ruda", nombre_comun="Ruda", fuentes=[{"titulo": "F"}])
        servicios.retirar_planta(self.msp, "ruda")

    def test_plantas_activas_excluye_las_retiradas(self):
        self.assertEqual(list(servicios.plantas_activas()), [self.planta])
        self.assertEqual(list(servicios.listar_plantas()), [self.planta])

    def test_retirar_conserva_los_datos_y_cargar_catalogo_no_la_reactiva(self):
        call_command("cargar_catalogo", stdout=StringIO())
        self.assertFalse(Planta.objects.get(codigo="ruda").activa)
        self.assertEqual(Planta.objects.get(codigo="ruda").fuentes, [{"titulo": "F"}])

    def test_msp_inactiva_no_puede_retirar(self):
        inactiva = _crear_usuario("msp_inactiva_m3b", es_msp=True)
        inactiva.is_active = False
        inactiva.save(update_fields=["is_active"])
        with self.assertRaises(PermissionDenied):
            servicios.reactivar_planta(inactiva, "ruda")


class CreditosExistentesTests(GestionCatalogoBase):
    def test_editar_una_ficha_con_foto_inicial_exige_mantener_sus_creditos(self):
        self.client.force_login(self.msp)
        datos = _post_edicion(nombre_comun="Matico", imagen_autor="")
        respuesta = self.client.post(self.url_editar, datos)
        self.assertContains(respuesta, "Obligatorio si la ficha tiene foto.", status_code=400)
        self.assertEqual(Planta.objects.get(codigo="matico").imagen_autor, CREDITOS_MATICO["imagen_autor"])


class EleccionDelHuertoSoloPlantasActivasTests(GestionCatalogoBase):
    """La línea de M3b en comunidades/forms.py. Vive aquí para no agregar archivos en comunidades."""

    def setUp(self):
        self.ruda = Planta.objects.create(codigo="ruda", nombre_comun="Ruda", fuentes=[{"titulo": "F"}])
        servicios.retirar_planta(self.msp, "ruda")

    def test_eleccion_de_plantas_del_huerto_solo_ofrece_activas(self):
        form = ElegirPlantaForm(huerto=Huerto(pk=987654))
        self.assertIn(self.planta, form.fields["planta"].queryset)
        self.assertNotIn(self.ruda, form.fields["planta"].queryset)


@override_settings(MEDIA_ROOT=MEDIA_PRUEBAS)
class EtiquetaEnPantallasDelHuertoTests(GestionCatalogoBase):
    """Una planta retirada sigue en los huertos que la tienen, con su etiqueta (alcance §5)."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        from datetime import timedelta

        from django.utils import timezone

        from actividades import servicios as actividades
        from actividades.models import Actividad
        from catalogo.models import OpcionHuerto
        from comunidades.servicios import configurar_huerto, crear_comunidad, elegir_planta

        call_command("cargar_catalogo", stdout=StringIO())
        cls.responsable = _crear_usuario("responsable_m3b")
        crear_comunidad(
            actor=cls.responsable, nombre="Comunidad ficticia M3b", tipo="barrio",
            contacto_nombre="Responsable", contacto_telefono="0990000000", contacto_correo="ficticio@example.com")
        opciones = {c: OpcionHuerto.objects.filter(categoria=c).first() for c in OpcionHuerto.Categoria.values}
        cls.huerto = configurar_huerto(
            actor=cls.responsable, provincia="Pichincha", parroquia="Ficticia", direccion="Calle ficticia",
            area_m2=12, disenos=[opciones["diseno"]], cerca=opciones["cerca"], suelo=opciones["suelo"],
            fuente_agua=opciones["agua"], abonos=[opciones["abono"]])
        seleccion = elegir_planta(actor=cls.responsable, planta=Planta.objects.get(codigo="menta"),
                                  metodo_siembra="semillas")
        ahora = timezone.now().replace(second=0, microsecond=0)
        actividades.registrar_actividad(cls.huerto, cls.responsable, Actividad.Tipo.PREPARACION,
                                        ahora - timedelta(days=20))
        actividades.registrar_actividad(cls.huerto, cls.responsable, Actividad.Tipo.SIEMBRA,
                                        ahora - timedelta(days=1), planta=seleccion)
        servicios.retirar_planta(cls.msp, "menta")

    def test_huerto_historial_y_ficha_del_msp_muestran_la_etiqueta(self):
        self.client.force_login(self.responsable)
        for url in (reverse("comunidades:mi_huerto"),
                    reverse("actividades:inicio_huerto_virtual", args=[self.huerto.pk]),
                    reverse("actividades:historial_actividades", args=[self.huerto.pk])):
            with self.subTest(url=url):
                respuesta = self.client.get(url)
                self.assertContains(respuesta, "Menta")
                self.assertContains(respuesta, "Retirada del catálogo por el MSP")
        self.client.force_login(self.msp)
        ficha = self.client.get(reverse("supervision:ficha_huerto", args=[self.huerto.pk]))
        self.assertContains(ficha, "Retirada del catálogo por el MSP")

    def test_pantallas_del_huerto_muestran_la_foto_que_sube_el_msp(self):
        # Antes de cambiarla se ve la foto inicial; después, la subida. Ninguna queda sin foto.
        self.client.force_login(self.responsable)
        pantallas = (
            reverse("comunidades:mi_huerto"),
            reverse("actividades:inicio_huerto_virtual", args=[self.huerto.pk]),
            reverse("comunidades:cambiar_metodo", args=[self.huerto.plantas.get().pk]),  # seleccion_resumen
        )
        for url in pantallas:
            with self.subTest(url=url, foto="inicial"):
                self.assertContains(self.client.get(url), "/static/img/plantas/menta")
        servicios.editar_planta(self.msp, "menta", {
            "imagen_archivo": procesar_imagen(_png(), "catalogo"), "imagen_ruta": None, **CREDITOS_NUEVOS,
        })
        url_foto = Planta.objects.get(codigo="menta").imagen_archivo.url
        for url in pantallas:
            with self.subTest(url=url, foto="subida"):
                respuesta = self.client.get(url)
                self.assertContains(respuesta, url_foto)
                self.assertContains(respuesta, CREDITOS_NUEVOS["imagen_descripcion"])
