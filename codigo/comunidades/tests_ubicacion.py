"""Pruebas unitarias para la validación de coordenadas y recursos de ubicación (F2)."""

from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from catalogo.models import OpcionHuerto
from comunidades.models import Comunidad, Huerto
from comunidades.provincias import Provincia
from comunidades.servicios import crear_comunidad
from comunidades.ubicacion import (
    LATITUD_MAXIMA,
    LATITUD_MINIMA,
    LONGITUD_MAXIMA,
    LONGITUD_MINIMA,
    validar_coordenadas,
)
from cuentas.pruebas import con_aceptaciones_vigentes

MENSAJE_PAREJA = 'Debes ingresar tanto la latitud como la longitud, o dejar ambas vacías.'
MENSAJE_RANGO_LATITUD = 'La latitud debe estar entre -5.1 y 1.7 (rango del Ecuador).'
MENSAJE_RANGO_LONGITUD = 'La longitud debe estar entre -92.1 y -75.1 (rango del Ecuador).'


class ValidarCoordenadasTests(SimpleTestCase):
    def test_ambas_vacias_devuelve_none_none(self):
        for lat, lon in ((None, None), ('', ''), ('   ', None), (None, '  ')):
            with self.subTest(lat=lat, lon=lon):
                self.assertEqual(validar_coordenadas(lat, lon), (None, None))

    def test_solo_una_coordenada_lanza_error(self):
        casos = [
            ('-0.180653', None),
            (None, '-78.467838'),
            (Decimal('-0.18'), ''),
            (' ', Decimal('-78.46')),
        ]
        for lat, lon in casos:
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValidationError):
                    validar_coordenadas(lat, lon)

    def test_acepta_coordenadas_validas_de_ecuador_continental_y_galapagos(self):
        # Quito, Guayaquil y Puerto Ayora (Galápagos)
        casos = [
            ('-0.180653', '-78.467838'),
            (Decimal('-2.170998'), Decimal('-79.922359')),
            ('-0.743333', '-90.313333'),
        ]
        for lat, lon in casos:
            with self.subTest(lat=lat, lon=lon):
                res_lat, res_lon = validar_coordenadas(lat, lon)
                self.assertEqual(res_lat, Decimal(str(lat)))
                self.assertEqual(res_lon, Decimal(str(lon)))

    def test_acepta_limites_exactos_del_rectangulo(self):
        self.assertEqual(
            validar_coordenadas(LATITUD_MINIMA, LONGITUD_MINIMA),
            (LATITUD_MINIMA, LONGITUD_MINIMA),
        )
        self.assertEqual(
            validar_coordenadas(LATITUD_MAXIMA, LONGITUD_MAXIMA),
            (LATITUD_MAXIMA, LONGITUD_MAXIMA),
        )

    def test_rechaza_coordenadas_fuera_del_rango_del_ecuador(self):
        casos_fuera = [
            ('-5.100001', '-78.5'),
            ('1.700001', '-78.5'),
            ('-0.2', '-92.100001'),
            ('-0.2', '-75.099999'),
            ('40.416775', '-3.703790'),
        ]
        for lat, lon in casos_fuera:
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValidationError):
                    validar_coordenadas(lat, lon)

    def test_acepta_hasta_seis_decimales_y_rechaza_siete(self):
        lat, lon = validar_coordenadas('-0.180653', '-78.467838')
        self.assertEqual((lat, lon), (Decimal('-0.180653'), Decimal('-78.467838')))

        # Ceros finales no significativos equivalen a <= 6 decimales
        validar_coordenadas('-0.1800000', '-78.4600000')

        with self.assertRaises(ValidationError):
            validar_coordenadas('-0.1806531', '-78.467838')

        with self.assertRaises(ValidationError):
            validar_coordenadas('-0.180653', '-78.4678389')

    def test_rechaza_valores_no_numericos_o_no_finitos(self):
        casos_invalidos = [
            ('norte', '-78.5'),
            ('-0.2', 'oeste'),
            (True, '-78.5'),
            (float('nan'), '-78.5'),
            ('-0.2', float('inf')),
            ('-0.2', float('-inf')),
        ]
        for lat, lon in casos_invalidos:
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValidationError):
                    validar_coordenadas(lat, lon)

    def test_cada_error_se_asigna_a_su_campo(self):
        casos = [
            ('-0.180653', '', {'longitud': [MENSAJE_PAREJA]}),
            ('', '-78.467838', {'latitud': [MENSAJE_PAREJA]}),
            ('-5.2', '-75.0', {'latitud': [MENSAJE_RANGO_LATITUD], 'longitud': [MENSAJE_RANGO_LONGITUD]}),
            ('abc', '-78.1234567', {
                'latitud': ['La latitud debe ser un número válido.'],
                'longitud': ['La longitud puede tener como máximo 6 decimales.'],
            }),
        ]
        for lat, lon, esperado in casos:
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValidationError) as contexto:
                    validar_coordenadas(lat, lon)
                self.assertEqual(contexto.exception.message_dict, esperado)


class RecursosUbicacionTests(SimpleTestCase):
    def test_leaflet_local_y_script_ubicacion_existen(self):
        estaticos = settings.BASE_DIR / 'static'
        for ruta_relativa in (
            'vendor/leaflet/leaflet.css',
            'vendor/leaflet/leaflet.js',
            'vendor/leaflet/images/marker-icon.png',
            'vendor/leaflet/images/marker-icon-2x.png',
            'vendor/leaflet/images/marker-shadow.png',
            'js/ubicacion.js',
        ):
            with self.subTest(ruta=ruta_relativa):
                self.assertTrue((estaticos / ruta_relativa).is_file())


class ConfigurarUbicacionHuertoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        usuario_cls = get_user_model()
        cls.responsable = usuario_cls.objects.create_user(
            username='resp_ubicacion',
            password='ClaveSegura2026!',
            nombre_completo='Responsable Ubicación',
            fecha_nacimiento=date(1995, 5, 10),
        )
        cls.msp = usuario_cls.objects.create_user(
            username='msp_ubicacion',
            password='ClaveSegura2026!',
            nombre_completo='Supervisor MSP',
            fecha_nacimiento=date(1990, 3, 15),
            es_msp=True,
        )
        con_aceptaciones_vigentes(cls.responsable)
        con_aceptaciones_vigentes(cls.msp)
        cls.comunidad = crear_comunidad(
            actor=cls.responsable,
            nombre='Comunidad Andina',
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre='Responsable Ubicación',
            contacto_telefono='0991234567',
            contacto_correo='andina@example.com',
        )
        cls.diseno = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.DISENO,
            codigo='camas-ubic',
            nombre='Camas elevadas',
        )
        cls.cerca = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.CERCA,
            codigo='madera-ubic',
            nombre='Madera',
        )
        cls.suelo = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.SUELO,
            codigo='franco-ubic',
            nombre='Franco',
        )
        cls.agua = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.AGUA,
            codigo='lluvia-ubic',
            nombre='Agua lluvia',
        )
        cls.abono = OpcionHuerto.objects.create(
            categoria=OpcionHuerto.Categoria.ABONO,
            codigo='compost-ubic',
            nombre='Compost',
        )
        cls.url = reverse('comunidades:configurar_huerto')

    def _datos_base(self, **extra):
        datos = {
            'provincia': Provincia.PICHINCHA,
            'parroquia': 'Iñaquito',
            'direccion': 'Av. Amazonas y Naciones Unidas',
            'latitud': '',
            'longitud': '',
            'area_m2': '25.50',
            'disenos': [self.diseno.pk],
            'cerca': self.cerca.pk,
            'suelo': self.suelo.pk,
            'fuente_agua': self.agua.pk,
            'abonos': [self.abono.pk],
        }
        datos.update(extra)
        return datos

    def test_get_muestra_campos_numericos_y_controles_de_mapa(self):
        self.client.force_login(self.responsable)
        respuesta = self.client.get(self.url)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'name="latitud"')
        self.assertContains(respuesta, 'name="longitud"')
        self.assertContains(respuesta, 'id="mapa-ubicacion"')
        self.assertContains(respuesta, 'id="btn-usar-ubicacion"')
        self.assertContains(respuesta, 'vendor/leaflet/leaflet.js')
        self.assertContains(respuesta, 'js/ubicacion.js')

    def test_post_sin_js_guarda_coordenadas_validas_y_permite_quitarlas(self):
        self.client.force_login(self.responsable)

        respuesta = self.client.post(
            self.url,
            self._datos_base(latitud='-0.180653', longitud='-78.467838'),
        )
        self.assertRedirects(respuesta, reverse('comunidades:mi_huerto'))

        huerto = Huerto.objects.get(comunidad=self.comunidad)
        self.assertEqual(huerto.latitud, Decimal('-0.180653'))
        self.assertEqual(huerto.longitud, Decimal('-78.467838'))

        # Quitar ubicación dejando ambos campos vacíos
        respuesta_vacia = self.client.post(self.url, self._datos_base())
        self.assertRedirects(respuesta_vacia, reverse('comunidades:mi_huerto'))
        huerto.refresh_from_db()
        self.assertIsNone(huerto.latitud)
        self.assertIsNone(huerto.longitud)

    def test_post_rechaza_solo_una_coordenada_o_fuera_del_ecuador(self):
        self.client.force_login(self.responsable)

        for extra in (
            {'latitud': '-0.180653', 'longitud': ''},
            {'latitud': '', 'longitud': '-78.467838'},
            {'latitud': '10.000000', 'longitud': '-78.467838'},
            {'latitud': '-0.180653', 'longitud': '-70.000000'},
        ):
            with self.subTest(extra=extra):
                respuesta = self.client.post(self.url, self._datos_base(**extra))
                self.assertEqual(respuesta.status_code, 200)
                self.assertFalse(Huerto.objects.filter(comunidad=self.comunidad).exists())

    def test_cada_error_de_ubicacion_sale_una_sola_vez_y_en_su_campo(self):
        """D-06: sin mensajes repetidos, sin dos redacciones y sin los textos de Django."""
        self.client.force_login(self.responsable)
        casos = [
            ('-5.2', '-78.4', {'latitud': MENSAJE_RANGO_LATITUD}),
            ('1.8', '-78.4', {'latitud': MENSAJE_RANGO_LATITUD}),
            ('-0.18', '-75.0', {'longitud': MENSAJE_RANGO_LONGITUD}),
            ('-5.2', '-75.0', {'latitud': MENSAJE_RANGO_LATITUD, 'longitud': MENSAJE_RANGO_LONGITUD}),
            ('-0.180653', '', {'longitud': MENSAJE_PAREJA}),
            ('', '-78.467838', {'latitud': MENSAJE_PAREJA}),
            ('abc', '-78.4', {'latitud': 'La latitud debe ser un número válido.'}),
            ('-0.18', 'abc', {'longitud': 'La longitud debe ser un número válido.'}),
            ('-0.1234567', '-78.4', {'latitud': 'La latitud puede tener como máximo 6 decimales.'}),
            ('-0.18', '-78.12345678', {'longitud': 'La longitud puede tener como máximo 6 decimales.'}),
            ('12345', '-78.4', {'latitud': MENSAJE_RANGO_LATITUD}),
        ]

        def comprobar():
            for latitud, longitud, esperado in casos:
                with self.subTest(latitud=latitud, longitud=longitud):
                    respuesta = self.client.post(
                        self.url, self._datos_base(latitud=latitud, longitud=longitud)
                    )
                    self.assertEqual(
                        respuesta.context['form'].errors,
                        {campo: [mensaje] for campo, mensaje in esperado.items()},
                    )
                    for mensaje in esperado.values():
                        self.assertContains(respuesta, mensaje)
                    for valor in filter(None, (latitud, longitud)):
                        self.assertContains(respuesta, f'value="{valor}"')

        comprobar()
        self.assertFalse(Huerto.objects.filter(comunidad=self.comunidad).exists())

        # Con un huerto ya ubicado los mensajes son los mismos y la ubicación no cambia.
        self.client.post(self.url, self._datos_base(latitud='-0.180653', longitud='-78.467838'))
        comprobar()
        huerto = Huerto.objects.get(comunidad=self.comunidad)
        self.assertEqual(huerto.latitud, Decimal('-0.180653'))
        self.assertEqual(huerto.longitud, Decimal('-78.467838'))

    def test_los_ceros_finales_no_cuentan_como_decimales(self):
        self.client.force_login(self.responsable)
        respuesta = self.client.post(
            self.url, self._datos_base(latitud='-0.1800000', longitud='-78.4600000')
        )
        self.assertRedirects(respuesta, reverse('comunidades:mi_huerto'))
        huerto = Huerto.objects.get(comunidad=self.comunidad)
        self.assertEqual((huerto.latitud, huerto.longitud), (Decimal('-0.18'), Decimal('-78.46')))

    def test_el_modelo_usa_los_mismos_mensajes(self):
        huerto = Huerto(latitud=Decimal('-5.2'), longitud=Decimal('-78.4'))
        with self.assertRaises(ValidationError) as contexto:
            huerto.clean()
        self.assertEqual(contexto.exception.message_dict, {'latitud': [MENSAJE_RANGO_LATITUD]})

    def test_msp_recibe_403_al_intentar_configurar_ubicacion(self):
        self.client.force_login(self.msp)
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 403)
