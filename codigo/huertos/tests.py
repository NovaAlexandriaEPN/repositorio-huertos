"""Pruebas automáticas para el procesamiento compartido de imágenes y media."""

import re
from io import BytesIO

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import ExifTags, Image, PngImagePlugin

from huertos.imagenes import (
    LADO_MAYOR_SALIDA,
    TAMANO_MAXIMO_BYTES,
    procesar_imagen,
)


def _crear_jpeg(ancho=400, alto=300, color=(40, 120, 60), exif=None):
    imagen = Image.new('RGB', (ancho, alto), color=color)
    salida = BytesIO()
    argumentos = {'format': 'JPEG'}
    if exif is not None:
        argumentos['exif'] = exif
    imagen.save(salida, **argumentos)
    return salida.getvalue()


def _crear_png(ancho=400, alto=300, modo='RGBA', color=(40, 120, 60, 200), pnginfo=None):
    imagen = Image.new(modo, (ancho, alto), color=color)
    salida = BytesIO()
    argumentos = {'format': 'PNG'}
    if pnginfo is not None:
        argumentos['pnginfo'] = pnginfo
    imagen.save(salida, **argumentos)
    return salida.getvalue()


class ProcesarImagenTests(SimpleTestCase):
    def test_jpeg_valido_genera_contentfile_con_ruta_y_uuid4(self):
        archivo = SimpleUploadedFile('mi_foto_secreta.jpg', _crear_jpeg(), content_type='image/jpeg')

        resultado = procesar_imagen(archivo, 'foro/')

        self.assertIsInstance(resultado, ContentFile)
        self.assertRegex(resultado.name, r'^foro/\d{4}/\d{2}/[0-9a-f]{32}\.jpg$')
        self.assertNotIn('mi_foto_secreta', resultado.name)
        with Image.open(BytesIO(resultado.read())) as salida:
            self.assertEqual(salida.format, 'JPEG')
            self.assertEqual(salida.size, (400, 300))

    def test_png_valido_conserva_formato_y_transparencia(self):
        archivo = SimpleUploadedFile('planta.png', _crear_png(), content_type='image/png')

        resultado = procesar_imagen(archivo, 'catalogo')

        self.assertRegex(resultado.name, r'^catalogo/\d{4}/\d{2}/[0-9a-f]{32}\.png$')
        with Image.open(BytesIO(resultado.read())) as salida:
            self.assertEqual(salida.format, 'PNG')
            self.assertEqual(salida.mode, 'RGBA')
            self.assertEqual(salida.size, (400, 300))

    def test_reduce_imagen_grande_a_1600_px_en_lado_mayor(self):
        archivo_horizontal = SimpleUploadedFile(
            'grande.jpg', _crear_jpeg(ancho=2400, alto=1200), content_type='image/jpeg'
        )
        res_h = procesar_imagen(archivo_horizontal, 'actividades')
        with Image.open(BytesIO(res_h.read())) as salida_h:
            self.assertEqual(salida_h.size, (LADO_MAYOR_SALIDA, 800))

        archivo_vertical = SimpleUploadedFile(
            'vertical.png', _crear_png(ancho=1000, alto=2000), content_type='image/png'
        )
        res_v = procesar_imagen(archivo_vertical, 'actividades')
        with Image.open(BytesIO(res_v.read())) as salida_v:
            self.assertEqual(salida_v.size, (800, LADO_MAYOR_SALIDA))

    def test_corrige_orientacion_exif_y_elimina_metadatos_y_gps(self):
        exif = Image.Exif()
        exif[ExifTags.Base.Orientation] = 6  # Rotación 90 grados en sentido horario
        exif[ExifTags.Base.Make] = 'CamaraPrueba'
        exif[ExifTags.IFD.GPSInfo] = {
            1: 'S',
            2: (0.0, 13.0, 0.0),
            3: 'W',
            4: (78.0, 30.0, 0.0),
        }
        archivo = SimpleUploadedFile(
            'camara.jpg',
            _crear_jpeg(ancho=400, alto=200, exif=exif.tobytes()),
            content_type='image/jpeg',
        )

        resultado = procesar_imagen(archivo, 'actividades')

        with Image.open(BytesIO(resultado.read())) as salida:
            # Al corregir Orientation=6, 400x200 pasa a 200x400.
            self.assertEqual(salida.size, (200, 400))
            self.assertEqual(len(salida.getexif()), 0)
            self.assertNotIn('exif', salida.info)

    def test_elimina_metadatos_textuales_en_png(self):
        pnginfo = PngImagePlugin.PngInfo()
        pnginfo.add_text('Author', 'Persona Privada')
        pnginfo.add_text('Comment', 'Ubicacion secreta')
        archivo = SimpleUploadedFile(
            'con_meta.png',
            _crear_png(pnginfo=pnginfo),
            content_type='image/png',
        )

        resultado = procesar_imagen(archivo, 'foro')

        with Image.open(BytesIO(resultado.read())) as salida:
            self.assertNotIn('Author', salida.info)
            self.assertNotIn('Comment', salida.info)

    def test_rechaza_archivo_mayor_a_2_mb(self):
        contenido = b'a' * (TAMANO_MAXIMO_BYTES + 1)
        archivo = SimpleUploadedFile('pesado.jpg', contenido, content_type='image/jpeg')

        with self.assertRaises(ValidationError) as ctx:
            procesar_imagen(archivo, 'foro')

        self.assertIn('2 MB', str(ctx.exception))

    def test_rechaza_archivo_vacio(self):
        archivo = SimpleUploadedFile('vacio.jpg', b'', content_type='image/jpeg')

        with self.assertRaises(ValidationError):
            procesar_imagen(archivo, 'foro')

    def test_rechaza_texto_renombrado_como_jpg(self):
        archivo = SimpleUploadedFile(
            'falso.jpg',
            b'Esto no es una imagen sino texto plano.',
            content_type='image/jpeg',
        )

        with self.assertRaises(ValidationError):
            procesar_imagen(archivo, 'foro')

    def test_rechaza_formato_no_permitido_como_gif(self):
        salida = BytesIO()
        Image.new('RGB', (100, 100), color=(0, 0, 255)).save(salida, format='GIF')
        archivo = SimpleUploadedFile('animado.jpg', salida.getvalue(), content_type='image/jpeg')

        with self.assertRaises(ValidationError) as ctx:
            procesar_imagen(archivo, 'foro')

        self.assertIn('JPG o PNG', str(ctx.exception))

    def test_rechaza_imagen_corrupta(self):
        datos_validos = _crear_jpeg()
        truncado = datos_validos[: len(datos_validos) // 3]
        archivo = SimpleUploadedFile('roto.jpg', truncado, content_type='image/jpeg')

        with self.assertRaises(ValidationError):
            procesar_imagen(archivo, 'foro')

    def test_rechaza_dimensiones_mayores_a_4000_px(self):
        # PNG de color uniforme 4001x10 pesa pocos KB pero supera el límite de 4000 px.
        archivo = SimpleUploadedFile(
            'muy_ancha.png',
            _crear_png(ancho=4001, alto=10, modo='RGB', color=(10, 20, 30)),
            content_type='image/png',
        )

        with self.assertRaises(ValidationError) as ctx:
            procesar_imagen(archivo, 'catalogo')

        self.assertIn('4000', str(ctx.exception))

    def test_rechaza_carpeta_invalida(self):
        archivo = SimpleUploadedFile('foto.jpg', _crear_jpeg(), content_type='image/jpeg')

        for carpeta_invalida in ('', '../escapar', 'foro/sub'):
            with self.subTest(carpeta=carpeta_invalida):
                with self.assertRaises(ValueError):
                    procesar_imagen(archivo, carpeta_invalida)


class ConfiguracionMediaTests(SimpleTestCase):
    def test_media_root_y_media_url_configurados(self):
        self.assertEqual(settings.MEDIA_URL, '/media/')
        self.assertEqual(settings.MEDIA_ROOT, settings.BASE_DIR / 'media')

    def test_ruta_media_registrada_en_urls_cuando_debug_esta_activo(self):
        from huertos import urls as huertos_urls

        patrones = [str(patron.pattern) for patron in huertos_urls.urlpatterns]
        if settings.DEBUG:
            self.assertTrue(
                any(re.search(r'media/', patron) for patron in patrones),
                f'No se encontró la ruta de media en {patrones}',
            )
