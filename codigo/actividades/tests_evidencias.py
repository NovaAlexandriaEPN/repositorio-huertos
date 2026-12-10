"""Pruebas automáticas de evidencias fotográficas en actividades (F4, HU-024)."""

import tempfile
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from io import BytesIO, StringIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import ExifTags, Image

from actividades.models import Actividad
from actividades.servicios import anular_actividad, registrar_actividad
from catalogo.models import MetodoSiembra, OpcionHuerto, Planta
from comunidades.models import Comunidad, PlantaHuerto
from comunidades.provincias import Provincia
from comunidades.servicios import configurar_huerto, crear_comunidad
from cuentas.pruebas import con_aceptaciones_vigentes
from huertos.imagenes import LADO_MAYOR_SALIDA, TAMANO_MAXIMO_BYTES


def _jpeg_bytes(ancho=800, alto=600, exif=None):
    imagen = Image.new("RGB", (ancho, alto), color=(45, 130, 65))
    salida = BytesIO()
    argumentos = {"format": "JPEG"}
    if exif is not None:
        argumentos["exif"] = exif
    imagen.save(salida, **argumentos)
    return salida.getvalue()


def _png_bytes(ancho=600, alto=400):
    imagen = Image.new("RGBA", (ancho, alto), color=(50, 140, 80, 255))
    salida = BytesIO()
    imagen.save(salida, format="PNG")
    return salida.getvalue()


class EvidenciasFotograficasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("cargar_catalogo", stdout=StringIO())
        usuario_cls = get_user_model()
        cls.responsable = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="resp_evidencia",
                password="ClaveSegura2026!",
                nombre_completo="Gema Responsable",
                fecha_nacimiento=date(1991, 7, 7),
            )
        )
        cls.msp = con_aceptaciones_vigentes(
            usuario_cls.objects.create_user(
                username="msp_evidencia",
                password="ClaveSegura2026!",
                nombre_completo="Supervisión MSP",
                fecha_nacimiento=date(1988, 3, 15),
                es_msp=True,
            )
        )
        crear_comunidad(
            actor=cls.responsable,
            nombre="Huerto Evidencia",
            tipo=Comunidad.Tipo.FAMILIA,
            contacto_nombre="Gema Responsable",
            contacto_telefono="0987654321",
            contacto_correo="gema@example.com",
        )
        diseno = OpcionHuerto.objects.filter(categoria=OpcionHuerto.Categoria.DISENO).first()
        cerca = OpcionHuerto.objects.filter(categoria=OpcionHuerto.Categoria.CERCA).first()
        suelo = OpcionHuerto.objects.filter(categoria=OpcionHuerto.Categoria.SUELO).first()
        agua = OpcionHuerto.objects.filter(categoria=OpcionHuerto.Categoria.AGUA).first()
        abono = OpcionHuerto.objects.filter(categoria=OpcionHuerto.Categoria.ABONO).first()
        cls.huerto = configurar_huerto(
            actor=cls.responsable,
            provincia=Provincia.AZUAY,
            parroquia="San Sebastián",
            direccion="Calle Ficticia 1",
            area_m2=Decimal("12.00"),
            disenos=[diseno],
            cerca=cerca,
            suelo=suelo,
            fuente_agua=agua,
            abonos=[abono],
        )
        planta = Planta.objects.order_by("pk").first()
        cls.seleccion = PlantaHuerto.objects.create(
            huerto=cls.huerto,
            planta=planta,
            metodo_siembra=MetodoSiembra.SEMILLAS,
        )
        cls.fecha_base = timezone.make_aware(datetime(2026, 10, 1, 8, 0))
        cls.url_registrar = reverse("actividades:registrar_actividad", args=[cls.huerto.pk])
        cls.url_historial = reverse("actividades:historial_actividades", args=[cls.huerto.pk])
        cls.url_ficha_msp = reverse("supervision:ficha_huerto", args=[cls.huerto.pk])

    def setUp(self):
        self._media_tmp = tempfile.TemporaryDirectory()
        self._override = override_settings(MEDIA_ROOT=self._media_tmp.name)
        self._override.enable()
        self.addCleanup(self._override.disable)
        self.addCleanup(self._media_tmp.cleanup)

    def _post_actividad(self, *, tipo, fecha, planta="", detalles="", evidencia=None, descripcion="", envio=None):
        datos = {
            "uuid": str(envio or uuid.uuid4()),
            "tipo": tipo,
            "planta": str(planta) if planta else "",
            "fecha": timezone.localtime(fecha).strftime("%Y-%m-%dT%H:%M"),
            "detalles": detalles,
            "evidencia_descripcion": descripcion,
        }
        if evidencia is not None:
            datos["evidencia"] = evidencia
        return self.client.post(self.url_registrar, datos)

    def test_formulario_incluye_multipart_y_aviso_sin_rostros(self):
        self.client.force_login(self.responsable)
        respuesta = self.client.get(self.url_registrar)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'enctype="multipart/form-data"')
        self.assertContains(respuesta, 'name="evidencia"')
        self.assertContains(respuesta, 'name="evidencia_descripcion"')
        self.assertContains(respuesta, "Sin rostros ni datos personales.")

    def test_registra_actividad_con_jpg_limpia_gps_reduce_y_muestra_en_historial_y_ficha_msp(self):
        self.client.force_login(self.responsable)
        exif = Image.Exif()
        exif[ExifTags.Base.Make] = "CamaraSecreta"
        exif[ExifTags.IFD.GPSInfo] = {1: "S", 2: (0.0, 13.0, 0.0), 3: "W", 4: (78.0, 30.0, 0.0)}
        foto = SimpleUploadedFile(
            "foto_original_privada.jpg",
            _jpeg_bytes(ancho=2400, alto=1200, exif=exif.tobytes()),
            content_type="image/jpeg",
        )
        descripcion = "Preparación de camas elevadas en el surco norte"

        respuesta = self._post_actividad(
            tipo=Actividad.Tipo.PREPARACION,
            fecha=self.fecha_base,
            evidencia=foto,
            descripcion=descripcion,
        )
        self.assertRedirects(respuesta, self.url_historial)

        actividad = Actividad.objects.get(huerto=self.huerto, tipo_id=Actividad.Tipo.PREPARACION)
        # Mismos puntos que V1 (10 puntos para preparación)
        self.assertEqual(actividad.puntos, 10)
        self.assertEqual(actividad.evidencia_descripcion, descripcion)
        self.assertRegex(actividad.evidencia.name, r"^actividades/\d{4}/\d{2}/[0-9a-f]{32}\.jpg$")
        self.assertNotIn("foto_original_privada", actividad.evidencia.name)

        with Image.open(actividad.evidencia.path) as guardada:
            self.assertEqual(guardada.size, (LADO_MAYOR_SALIDA, 800))
            self.assertEqual(len(guardada.getexif()), 0)

        # Visible en el historial de la comunidad con alt=descripción
        resp_hist = self.client.get(self.url_historial)
        self.assertEqual(resp_hist.status_code, 200)
        self.assertContains(resp_hist, actividad.evidencia.url)
        self.assertContains(resp_hist, f'alt="{descripcion}"')

        # Visible también en la ficha de solo lectura del MSP
        self.client.force_login(self.msp)
        resp_msp = self.client.get(self.url_ficha_msp)
        self.assertEqual(resp_msp.status_code, 200)
        self.assertContains(resp_msp, actividad.evidencia.url)
        self.assertContains(resp_msp, f'alt="{descripcion}"')

    def test_acepta_png_y_limites_de_descripcion_5_y_150_y_sin_foto_funciona_igual_que_v1(self):
        self.client.force_login(self.responsable)
        # Sin foto: funciona igual que en V1
        resp_sin = self._post_actividad(
            tipo=Actividad.Tipo.PREPARACION,
            fecha=self.fecha_base,
        )
        self.assertRedirects(resp_sin, self.url_historial)
        prep = Actividad.objects.get(huerto=self.huerto, tipo_id=Actividad.Tipo.PREPARACION)
        self.assertEqual(prep.evidencia.name, "")
        self.assertEqual(prep.puntos, 10)

        # Con PNG y descripción de exactamente 5 caracteres
        foto_5 = SimpleUploadedFile("cinco.png", _png_bytes(), content_type="image/png")
        resp_5 = self._post_actividad(
            tipo=Actividad.Tipo.DISENO,
            fecha=self.fecha_base + timedelta(days=1),
            evidencia=foto_5,
            descripcion="Surco",
        )
        self.assertRedirects(resp_5, self.url_historial)

        # Con PNG y descripción de exactamente 150 caracteres
        foto_150 = SimpleUploadedFile("ciento50.png", _png_bytes(), content_type="image/png")
        desc_150 = "a" * 150
        resp_150 = self._post_actividad(
            tipo=Actividad.Tipo.RITUAL,
            fecha=self.fecha_base + timedelta(days=2),
            evidencia=foto_150,
            descripcion=desc_150,
        )
        self.assertRedirects(resp_150, self.url_historial)
        ritual = Actividad.objects.get(huerto=self.huerto, tipo_id=Actividad.Tipo.RITUAL)
        self.assertEqual(ritual.evidencia_descripcion, desc_150)

    def test_rechaza_fotos_invalidas_y_descripciones_invalidas_sin_crear_actividad(self):
        self.client.force_login(self.responsable)
        gif_buf = BytesIO()
        Image.new("RGB", (60, 60), color=(255, 0, 0)).save(gif_buf, format="GIF")
        enorme_buf = BytesIO()
        Image.new("RGB", (4001, 10), color=(10, 20, 30)).save(enorme_buf, format="PNG")

        casos_invalidos = [
            (SimpleUploadedFile("falsa.jpg", b"texto plano", content_type="image/jpeg"), "Foto falsa"),
            (SimpleUploadedFile("anim.gif", gif_buf.getvalue(), content_type="image/gif"), "Foto animada"),
            (
                SimpleUploadedFile("pesada.jpg", b"x" * (TAMANO_MAXIMO_BYTES + 1), content_type="image/jpeg"),
                "Foto pesada",
            ),
            (SimpleUploadedFile("enorme.png", enorme_buf.getvalue(), content_type="image/png"), "Foto enorme"),
            (SimpleUploadedFile("ok.png", _png_bytes(), content_type="image/png"), ""),
            (SimpleUploadedFile("ok.png", _png_bytes(), content_type="image/png"), "1234"),
            (SimpleUploadedFile("ok.png", _png_bytes(), content_type="image/png"), "a" * 151),
            (None, "Descripción sin archivo adjunto"),
        ]

        for archivo, descripcion in casos_invalidos:
            with self.subTest(archivo=getattr(archivo, "name", None), desc_len=len(descripcion)):
                resp = self._post_actividad(
                    tipo=Actividad.Tipo.PREPARACION,
                    fecha=self.fecha_base,
                    evidencia=archivo,
                    descripcion=descripcion,
                )
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(Actividad.objects.filter(huerto=self.huerto).count(), 0)

    def test_foto_no_altera_plazos_estados_ni_puntos_y_se_conserva_al_anular(self):
        self.client.force_login(self.responsable)
        registrar_actividad(
            huerto=self.huerto,
            usuario=self.responsable,
            tipo=Actividad.Tipo.PREPARACION,
            fecha=self.fecha_base,
        )

        # Siembra a 14 días con foto sigue siendo rechazada por el plazo de 15 días
        foto_14 = SimpleUploadedFile("siembra14.jpg", _jpeg_bytes(), content_type="image/jpeg")
        resp_14 = self._post_actividad(
            tipo=Actividad.Tipo.SIEMBRA,
            planta=self.seleccion.pk,
            fecha=self.fecha_base + timedelta(days=14),
            evidencia=foto_14,
            descripcion="Intento de siembra a catorce días",
        )
        self.assertEqual(resp_14.status_code, 200)
        self.assertFalse(Actividad.objects.filter(tipo_id=Actividad.Tipo.SIEMBRA).exists())

        # Siembra a 15 días con foto otorga los mismos 15 puntos que V1
        foto_15 = SimpleUploadedFile("siembra15.jpg", _jpeg_bytes(), content_type="image/jpeg")
        resp_15 = self._post_actividad(
            tipo=Actividad.Tipo.SIEMBRA,
            planta=self.seleccion.pk,
            fecha=self.fecha_base + timedelta(days=15),
            evidencia=foto_15,
            descripcion="Siembra en el surco norte",
        )
        self.assertRedirects(resp_15, self.url_historial)
        siembra = Actividad.objects.get(tipo_id=Actividad.Tipo.SIEMBRA)
        self.assertEqual(siembra.puntos, 15)

        # Primer riego (+5) y segundo riego con foto (0 puntos, repetible)
        registrar_actividad(
            huerto=self.huerto,
            usuario=self.responsable,
            tipo=Actividad.Tipo.RIEGO,
            planta=self.seleccion,
            fecha=self.fecha_base + timedelta(days=16),
        )
        foto_riego2 = SimpleUploadedFile("riego2.png", _png_bytes(), content_type="image/png")
        self._post_actividad(
            tipo=Actividad.Tipo.RIEGO,
            planta=self.seleccion.pk,
            fecha=self.fecha_base + timedelta(days=16, hours=2),
            evidencia=foto_riego2,
            descripcion="Segundo riego de la tarde",
        )
        riego2 = Actividad.objects.filter(tipo_id=Actividad.Tipo.RIEGO).order_by("id").last()
        self.assertEqual(riego2.puntos, 0)
        self.assertTrue(bool(riego2.evidencia))

        # Al anular la actividad, conserva su foto en el historial
        anular_actividad(riego2.pk, self.responsable, "Foto de prueba anulada")
        riego2.refresh_from_db()
        self.assertTrue(riego2.es_anulada)
        self.assertTrue(bool(riego2.evidencia))

        resp_hist = self.client.get(self.url_historial)
        self.assertContains(resp_hist, riego2.evidencia.url)
        self.assertContains(resp_hist, "Foto de prueba anulada")

    def test_no_se_puede_anadir_foto_despues_del_registro_reenviando_uuid(self):
        self.client.force_login(self.responsable)
        envio = uuid.uuid4()
        resp = self._post_actividad(
            tipo=Actividad.Tipo.PREPARACION,
            fecha=self.fecha_base,
            envio=envio,
        )
        self.assertRedirects(resp, self.url_historial)

        foto_tardia = SimpleUploadedFile("tardia.jpg", _jpeg_bytes(), content_type="image/jpeg")
        resp_tardia = self._post_actividad(
            tipo=Actividad.Tipo.PREPARACION,
            fecha=self.fecha_base,
            evidencia=foto_tardia,
            descripcion="Intento de añadir foto luego",
            envio=envio,
        )
        self.assertEqual(resp_tardia.status_code, 200)
        self.assertContains(resp_tardia, "Ese identificador ya se usó con otros datos.")
        prep = Actividad.objects.get(uuid=envio)
        self.assertEqual(prep.evidencia.name, "")

    def test_restriccion_bd_exige_foto_y_descripcion_juntas(self):
        actividad, _ = registrar_actividad(
            huerto=self.huerto,
            usuario=self.responsable,
            tipo=Actividad.Tipo.PREPARACION,
            fecha=self.fecha_base,
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Actividad.objects.filter(pk=actividad.pk).update(
                    evidencia="actividades/2026/12/falso.jpg",
                    evidencia_descripcion="",
                )
