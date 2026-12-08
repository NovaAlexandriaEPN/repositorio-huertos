"""Pruebas de la gestión del catálogo por el MSP (M3a): permisos, crear y editar fichas."""
from datetime import date
from io import StringIO
from unittest import mock

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from cuentas.models import Usuario
from cuentas.pruebas import con_aceptaciones_vigentes
from huertos.provincias import Provincia

from . import servicios
from .forms import CAMPOS_VERIFICABLES, PlantaForm
from .models import Planta


def _crear_usuario(username, *, es_msp=False):
    return con_aceptaciones_vigentes(Usuario.objects.create_user(
        username=username, nombre_completo=f"Nombre {username}", fecha_nacimiento=date(1990, 5, 4),
        genero=Usuario.Genero.NO_INDICA, es_msp=es_msp,
    ))


def _post_valido(**cambios):
    """Datos mínimos del formulario para una ficha nueva."""
    datos = {
        "nombre_comun": "Toronjil",
        "nombre_cientifico": "Melissa officinalis",
        "familia": "Lamiaceae",
        "altitud_msnm": "2500-3200 m",
        "otros_nombres": "Melisa\r\nToronjil de Castilla",
        "provincias_ecuador": [Provincia.PICHINCHA, Provincia.AZUAY],
        "ciclo": "corto",
        "cualidad_ancestral": "fria",
        "parte_utilizada": "hojas\ntallos",
        "usos_documentados": "Infusión tradicional.",
        "contraindicaciones": "",
        "observaciones": "",
        "fuentes": "Guía de prueba | https://ejemplo.org/guia\nLibro sin enlace",
        "campos_no_verificados": ["ciclo"],
    }
    datos.update(cambios)
    return datos


CREDITOS_MATICO = {
    "imagen_autor": "Autora", "imagen_fuente": "https://ejemplo.org/f", "imagen_licencia": "CC BY 4.0",
}


def _post_edicion(**cambios):
    """Como _post_valido, con los créditos de la foto inicial de la planta de prueba."""
    return _post_valido(**{**CREDITOS_MATICO, **cambios})


class GestionCatalogoBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.msp = _crear_usuario("msp_catalogo", es_msp=True)
        cls.participante = _crear_usuario("participante_catalogo")
        cls.planta = Planta.objects.create(
            codigo="matico", nombre_comun="Matico", nombre_cientifico="Aristeguietia glutinosa",
            otros_nombres=["Chilca"], provincias_ecuador=[Provincia.PICHINCHA],
            parte_utilizada=["hojas"], campos_no_verificados=["otros_nombres", "imagen_ruta"],
            imagen_ruta="img/plantas/matico.jpg", imagen_autor="Autora", imagen_fuente="https://ejemplo.org/f",
            imagen_licencia="CC BY 4.0",
            fuentes=[{
                "autor": "Royal Botanic Gardens, Kew", "titulo": "Plants of the World Online",
                "url": "https://powo.science.kew.org/", "referencia": "Nombre aceptado.", "campos": ["familia"],
            }, {
                "autor": "MSP", "titulo": "Lineamientos 2017", "url": None, "referencia": "p. 10", "campos": [],
            }],
        )
        cls.url_lista = reverse("catalogo:gestion_plantas")
        cls.url_crear = reverse("catalogo:crear_planta")
        cls.url_editar = reverse("catalogo:editar_planta", args=["matico"])


class PermisosGestionTests(GestionCatalogoBase):
    def test_anonimo_va_al_inicio_de_sesion(self):
        for url in (self.url_lista, self.url_crear, self.url_editar):
            with self.subTest(url=url):
                respuesta = self.client.get(url)
                self.assertEqual(respuesta.status_code, 302)
                self.assertIn(reverse("cuentas:login"), respuesta["Location"])

    def test_otros_perfiles_reciben_403_y_no_cambian_nada(self):
        self.client.force_login(self.participante)
        for url in (self.url_lista, self.url_crear, self.url_editar):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)
                self.assertEqual(self.client.post(url, _post_valido(nombre_comun="Intrusa")).status_code, 403)
        self.assertFalse(Planta.objects.filter(nombre_comun="Intrusa").exists())
        self.planta.refresh_from_db()
        self.assertEqual(self.planta.nombre_comun, "Matico")

    def test_servicios_rechazan_cuentas_que_no_son_msp(self):
        inactiva = _crear_usuario("msp_inactiva", es_msp=True)
        inactiva.is_active = False
        inactiva.save(update_fields=["is_active"])
        for usuario in (None, self.participante, inactiva):
            with self.subTest(usuario=usuario):
                with self.assertRaises(PermissionDenied):
                    servicios.listar_plantas_gestion(usuario)
                with self.assertRaises(PermissionDenied):
                    servicios.crear_planta(usuario, {"nombre_comun": "Otra", "fuentes": [("Fuente", "")]})
                with self.assertRaises(PermissionDenied):
                    servicios.editar_planta(usuario, "matico", {"nombre_comun": "Otra"})

    def test_menu_del_msp_lleva_a_la_gestion_y_el_de_otros_no(self):
        self.client.force_login(self.msp)
        self.assertContains(self.client.get(reverse("catalogo:lista_plantas")), f'href="{self.url_lista}"')
        self.client.force_login(self.participante)
        self.assertNotContains(self.client.get(reverse("catalogo:lista_plantas")), f'href="{self.url_lista}"')


class ListaGestionTests(GestionCatalogoBase):
    def test_lista_muestra_activas_y_retiradas_con_su_ultima_edicion(self):
        Planta.objects.create(codigo="ruda", nombre_comun="Ruda", activa=False, fuentes=[{"titulo": "F"}])
        servicios.editar_planta(self.msp, "matico", {"familia": "Asteraceae"})
        self.client.force_login(self.msp)
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Matico")
        self.assertContains(respuesta, "Ruda")
        self.assertContains(respuesta, "Retirada")
        self.assertContains(respuesta, "Carga inicial")
        self.assertContains(respuesta, "Nombre msp_catalogo")
        self.assertContains(respuesta, self.url_editar)
        self.assertContains(respuesta, self.url_crear)


class CrearPlantaTests(GestionCatalogoBase):
    def test_crea_la_ficha_con_codigo_generado_y_valores_normalizados(self):
        self.client.force_login(self.msp)
        respuesta = self.client.post(self.url_crear, _post_valido())
        planta = Planta.objects.get(codigo="toronjil")
        self.assertRedirects(
            respuesta, reverse("catalogo:detalle_planta", args=["toronjil"]), fetch_redirect_response=False
        )
        self.assertEqual(planta.otros_nombres, ["Melisa", "Toronjil de Castilla"])
        self.assertEqual(planta.parte_utilizada, ["hojas", "tallos"])
        # Orden oficial de las 24 provincias, no el orden de envío.
        self.assertEqual(planta.provincias_ecuador, [Provincia.AZUAY, Provincia.PICHINCHA])
        self.assertIsNone(planta.contraindicaciones)
        self.assertEqual(planta.observaciones, "")
        self.assertEqual(planta.fuentes, [
            {"autor": "", "titulo": "Guía de prueba", "url": "https://ejemplo.org/guia",
             "referencia": "", "campos": []},
            {"autor": "", "titulo": "Libro sin enlace", "url": None, "referencia": "", "campos": []},
        ])
        self.assertEqual(planta.campos_no_verificados, ["ciclo"])
        self.assertTrue(planta.activa)
        self.assertEqual(planta.actualizada_por, self.msp)
        self.assertIsNotNone(planta.actualizada_fecha)
        ficha = self.client.get(respuesta["Location"])
        self.assertContains(ficha, "Se creó la ficha de Toronjil.")
        self.assertContains(ficha, "Actualizada por el MSP el")
        self.assertNotContains(ficha, "Nombre msp_catalogo")

    def test_codigo_sin_tildes_ni_espacios_y_campos_vacios_quedan_pendientes(self):
        self.client.force_login(self.msp)
        self.client.post(self.url_crear, {
            "nombre_comun": "  Hierba   Luisa Ñuka ", "fuentes": "Solo título", "provincias_ecuador": [],
        })
        planta = Planta.objects.get(codigo="hierba-luisa-nuka")
        self.assertEqual(planta.nombre_comun, "Hierba Luisa Ñuka")
        for campo in ("nombre_cientifico", "familia", "altitud_msnm", "ciclo", "cualidad_ancestral",
                      "usos_documentados", "contraindicaciones"):
            self.assertIsNone(getattr(planta, campo), campo)
        self.assertEqual(planta.otros_nombres, [])

    def test_nombre_repetido_sin_distinguir_mayusculas_o_equivalente_se_rechaza(self):
        self.client.force_login(self.msp)
        for nombre, mensaje in (("MATICO", servicios.NOMBRE_REPETIDO), ("Mático", servicios.NOMBRE_REPETIDO),
                                ("matico!", servicios.NOMBRE_REPETIDO)):
            with self.subTest(nombre=nombre):
                respuesta = self.client.post(self.url_crear, _post_valido(nombre_comun=nombre))
                self.assertEqual(respuesta.status_code, 400)
                self.assertContains(respuesta, mensaje, status_code=400)
        self.assertEqual(Planta.objects.count(), 1)

    def test_validaciones_del_formulario(self):
        self.client.force_login(self.msp)
        casos = {
            "nombre vacío": ({"nombre_comun": ""}, "Este campo es obligatorio."),
            "nombre sin letras": ({"nombre_comun": "¡¡!!"}, "al menos una letra o un número"),
            "sin fuentes": ({"fuentes": "  \n "}, "Agrega al menos una fuente."),
            "fuente sin título": ({"fuentes": " | https://ejemplo.org"}, "no tiene título"),
            "enlace inválido": ({"fuentes": "Guía | javascript:alert(1)"}, "no es válido"),
            "provincia ajena": ({"provincias_ecuador": ["Narnia"]}, "Escoja una opción válida"),
            "ciclo ajeno": ({"ciclo": "eterno"}, "Escoja una opción válida"),
            "campo no verificable": ({"campos_no_verificados": ["codigo"]}, "Escoja una opción válida"),
            "línea larga": ({"otros_nombres": "x" * 121}, "hasta 120 caracteres"),
            "muchas líneas": ({"parte_utilizada": "\n".join(f"parte {i}" for i in range(31))}, "máximo 30"),
        }
        for caso, (cambios, mensaje) in casos.items():
            with self.subTest(caso=caso):
                respuesta = self.client.post(self.url_crear, _post_valido(**cambios))
                self.assertEqual(respuesta.status_code, 400)
                self.assertContains(respuesta, mensaje, status_code=400)
        self.assertEqual(Planta.objects.count(), 1)

    def test_get_muestra_el_formulario_vacio(self):
        self.client.force_login(self.msp)
        respuesta = self.client.get(self.url_crear)
        self.assertContains(respuesta, "Nueva planta")
        self.assertContains(respuesta, "Santo Domingo de los Tsáchilas")
        self.assertContains(respuesta, 'type="file"')
        self.assertContains(respuesta, 'enctype="multipart/form-data"')
        self.assertNotContains(respuesta, "quitar_foto")


class EditarPlantaTests(GestionCatalogoBase):
    def test_formulario_trae_la_ficha_actual(self):
        self.client.force_login(self.msp)
        respuesta = self.client.get(self.url_editar)
        self.assertContains(respuesta, 'value="Matico"')
        self.assertContains(respuesta, "Plants of the World Online | https://powo.science.kew.org/")
        self.assertContains(respuesta, "Lineamientos 2017</textarea>")
        self.assertContains(respuesta, "<code class=\"text-body\">matico</code>", html=False)

    def test_edicion_guarda_autor_y_conserva_codigo_fuentes_y_marcas_ocultas(self):
        self.client.force_login(self.msp)
        datos = _post_edicion(
            nombre_comun="Matico andino",
            fuentes="Plants of the World Online | https://powo.science.kew.org/\nFuente nueva | https://ejemplo.org/n",
            campos_no_verificados=["familia", "imagen_ruta"],
        )
        respuesta = self.client.post(self.url_editar, datos)
        self.assertRedirects(respuesta, reverse("catalogo:detalle_planta", args=["matico"]))
        self.planta.refresh_from_db()
        self.assertEqual(self.planta.codigo, "matico")
        self.assertEqual(self.planta.nombre_comun, "Matico andino")
        self.assertEqual(self.planta.fuentes[0]["autor"], "Royal Botanic Gardens, Kew")
        self.assertEqual(self.planta.fuentes[0]["referencia"], "Nombre aceptado.")
        self.assertEqual(self.planta.fuentes[1]["titulo"], "Fuente nueva")
        self.assertEqual(len(self.planta.fuentes), 2)
        # Las marcas que ya tenía la ficha conservan su orden; las nuevas van al final.
        self.assertEqual(self.planta.campos_no_verificados, ["imagen_ruta", "familia"])
        self.assertEqual(self.planta.imagen_ruta, "img/plantas/matico.jpg")
        self.assertEqual(self.planta.actualizada_por, self.msp)

    def test_editar_con_su_propio_nombre_en_otra_capitalizacion_se_permite(self):
        self.client.force_login(self.msp)
        respuesta = self.client.post(self.url_editar, _post_edicion(nombre_comun="MATICO"))
        self.assertEqual(respuesta.status_code, 302)

    def test_no_puede_tomar_el_nombre_de_otra_planta(self):
        Planta.objects.create(codigo="ruda", nombre_comun="Ruda", fuentes=[{"titulo": "F"}])
        self.client.force_login(self.msp)
        respuesta = self.client.post(self.url_editar, _post_edicion(nombre_comun="ruda"))
        self.assertContains(respuesta, servicios.NOMBRE_REPETIDO, status_code=400)
        self.planta.refresh_from_db()
        self.assertEqual(self.planta.nombre_comun, "Matico")
        self.assertIsNone(self.planta.actualizada_fecha)

    def test_codigo_enviado_en_el_formulario_se_ignora(self):
        self.client.force_login(self.msp)
        self.client.post(self.url_editar, _post_edicion(codigo="otro-codigo"))
        self.assertTrue(Planta.objects.filter(codigo="matico").exists())
        self.assertFalse(Planta.objects.filter(codigo="otro-codigo").exists())

    def test_planta_inexistente_da_404(self):
        self.client.force_login(self.msp)
        self.assertEqual(self.client.get(reverse("catalogo:editar_planta", args=["no-existe"])).status_code, 404)

    def test_detalle_muestra_editar_solo_al_msp(self):
        detalle = reverse("catalogo:detalle_planta", args=["matico"])
        self.client.force_login(self.msp)
        self.assertContains(self.client.get(detalle), self.url_editar)
        self.client.force_login(self.participante)
        self.assertNotContains(self.client.get(detalle), self.url_editar)


class ServiciosYModeloTests(GestionCatalogoBase):
    def test_servicio_rechaza_campos_que_no_edita(self):
        with self.assertRaises(ValueError):
            servicios.editar_planta(self.msp, "matico", {"codigo": "otro"})
        with self.assertRaises(ValueError):
            servicios.editar_planta(self.msp, "matico", {"actualizada_por": self.participante})

    def test_servicio_rechaza_nombres_repetidos_aunque_no_pase_por_el_formulario(self):
        Planta.objects.create(codigo="ruda", nombre_comun="Ruda", fuentes=[{"titulo": "F"}])
        for accion in (
            lambda: servicios.crear_planta(self.msp, {"nombre_comun": "RUDA", "fuentes": [("F", "")]}),
            lambda: servicios.editar_planta(self.msp, "matico", {"nombre_comun": "ruda"}),
        ):
            with self.assertRaises(ValidationError) as error:
                accion()
            self.assertIn("nombre_comun", error.exception.message_dict)

    def test_nombre_repetido_con_tilde_en_otra_capitalizacion(self):
        Planta.objects.create(codigo="llanten", nombre_comun="Llantén", fuentes=[{"titulo": "F"}])
        self.assertTrue(servicios.nombre_repetido("LLANTÉN"))
        self.assertFalse(servicios.nombre_repetido("Llantén", Planta.objects.get(codigo="llanten").pk))
        with self.assertRaises(ValidationError):
            servicios.editar_planta(self.msp, "matico", {"nombre_comun": "LLANTÉN"})
        self.client.force_login(self.msp)
        respuesta = self.client.post(self.url_editar, _post_edicion(nombre_comun="LLANTÉN"))
        self.assertContains(respuesta, servicios.NOMBRE_REPETIDO, status_code=400)

    def test_editar_sin_cambios_deja_igual_cada_ficha_cargada(self):
        call_command("cargar_catalogo", stdout=StringIO())
        excluidos = {"actualizada_por", "actualizada_fecha"}
        campos = [f.name for f in Planta._meta.fields if f.name not in excluidos]
        for planta in Planta.objects.all():
            with self.subTest(codigo=planta.codigo):
                antes = {campo: getattr(planta, campo) for campo in campos}
                vacio = PlantaForm(planta=planta)
                datos = {nombre: vacio[nombre].value() or "" for nombre in vacio.fields}
                # Como el navegador: solo envía las casillas que el formulario muestra.
                visibles = dict(CAMPOS_VERIFICABLES)
                datos["campos_no_verificados"] = [c for c in datos["campos_no_verificados"] if c in visibles]
                form = PlantaForm(datos, planta=planta)
                self.assertTrue(form.is_valid(), form.errors)
                servicios.editar_planta(self.msp, planta.codigo, form.datos_ficha())
                planta.refresh_from_db()
                self.assertEqual({campo: getattr(planta, campo) for campo in campos}, antes)

    def test_provincias_nuevas_se_agregan_al_final_sin_reordenar_las_existentes(self):
        Planta.objects.filter(pk=self.planta.pk).update(provincias_ecuador=[Provincia.PICHINCHA, Provincia.AZUAY])
        self.planta.refresh_from_db()
        form = PlantaForm(_post_edicion(
            nombre_comun="Matico", provincias_ecuador=[Provincia.LOJA, Provincia.AZUAY, Provincia.PICHINCHA]
        ), planta=self.planta)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(
            form.cleaned_data["provincias_ecuador"], [Provincia.PICHINCHA, Provincia.AZUAY, Provincia.LOJA]
        )

    def test_editar_rechaza_un_nombre_que_solo_cambia_en_tildes(self):
        Planta.objects.create(codigo="ruda", nombre_comun="Ruda", fuentes=[{"titulo": "F"}])
        with self.assertRaises(ValidationError) as error:
            servicios.editar_planta(self.msp, "matico", {"nombre_comun": "Rúda"})
        self.assertEqual(error.exception.message_dict["nombre_comun"], [servicios.NOMBRE_REPETIDO])
        self.assertEqual(servicios.clave_nombre("  RÚDA "), servicios.clave_nombre("ruda"))

    def test_crear_con_codigo_ocupado_por_una_planta_renombrada_muestra_el_error(self):
        # «ruda» se renombró después de crearse: el nombre «Ruda» queda libre, pero su código no.
        Planta.objects.create(codigo="ruda", nombre_comun="Ruda de Castilla", fuentes=[{"titulo": "F"}])
        self.client.force_login(self.msp)
        respuesta = self.client.post(self.url_crear, _post_valido(nombre_comun="Ruda"))
        self.assertContains(respuesta, "Ya existe una planta con el código «ruda»", status_code=400)
        self.assertEqual(Planta.objects.filter(nombre_comun="Ruda").count(), 0)

    def test_guardado_simultaneo_rechazado_por_la_base_se_muestra_en_el_nombre(self):
        with mock.patch.object(Planta, "save", side_effect=IntegrityError("UNIQUE constraint failed")):
            with self.assertRaises(ValidationError) as error:
                servicios.crear_planta(self.msp, {"nombre_comun": "Cedrón", "fuentes": [("F", "")]})
        self.assertEqual(error.exception.message_dict["nombre_comun"], [servicios.NOMBRE_REPETIDO])
        self.assertFalse(Planta.objects.filter(codigo="cedron").exists())

    def test_no_guarda_si_otra_cuenta_edito_la_ficha_mientras_tanto(self):
        otro_msp = _crear_usuario("msp_dos", es_msp=True)
        self.client.force_login(self.msp)
        formulario = self.client.get(self.url_editar)
        version = formulario.context["version"]
        self.assertEqual(version, "")
        # Otra cuenta MSP guarda antes.
        servicios.editar_planta(otro_msp, "matico", {"familia": "Asteraceae"})
        respuesta = self.client.post(self.url_editar, _post_edicion(nombre_comun="Matico", version=version))
        self.assertContains(respuesta, "Esta ficha se guardó de nuevo mientras la editabas", status_code=400)
        # El formulario conserva la versión antigua: hay que volver a abrir la ficha.
        self.assertContains(respuesta, f'name="version" value="{version}"', status_code=400)
        self.planta.refresh_from_db()
        self.assertEqual(self.planta.familia, "Asteraceae")
        self.assertEqual(self.planta.actualizada_por, otro_msp)
        # Con la versión actual sí guarda.
        nueva = self.client.get(self.url_editar).context["version"]
        self.assertNotEqual(nueva, "")
        respuesta = self.client.post(self.url_editar, _post_edicion(nombre_comun="Matico", version=nueva))
        self.assertEqual(respuesta.status_code, 302)

    def test_doble_envio_del_mismo_formulario_no_da_un_falso_conflicto(self):
        self.client.force_login(self.msp)
        version = self.client.get(self.url_editar).context["version"]
        datos = _post_edicion(nombre_comun="Matico", version=version)
        self.assertEqual(self.client.post(self.url_editar, datos).status_code, 302)
        fecha = Planta.objects.get(codigo="matico").actualizada_fecha
        segundo = self.client.post(self.url_editar, datos)
        self.assertEqual(segundo.status_code, 302)
        self.assertEqual(Planta.objects.get(codigo="matico").actualizada_fecha, fecha)

    def test_mismo_autor_con_datos_distintos_y_version_vieja_si_avisa(self):
        # Por ejemplo, la misma cuenta con la ficha abierta en dos pestañas.
        self.client.force_login(self.msp)
        version = self.client.get(self.url_editar).context["version"]
        self.client.post(self.url_editar, _post_edicion(nombre_comun="Matico", version=version))
        otra_pestana = _post_edicion(nombre_comun="Matico", familia="Otra", version=version)
        respuesta = self.client.post(self.url_editar, otra_pestana)
        self.assertContains(respuesta, "Esta ficha se guardó de nuevo mientras la editabas", status_code=400)
        self.assertEqual(Planta.objects.get(codigo="matico").familia, "Lamiaceae")

    def test_la_enie_cuenta_como_n_igual_que_en_el_codigo(self):
        self.assertEqual(servicios.clave_nombre("Peña"), servicios.clave_nombre("Pena"))
        self.assertIn("la ñ por n", servicios.NOMBRE_REPETIDO)

    def test_servicio_exige_una_fuente(self):
        with self.assertRaises(ValidationError) as error:
            servicios.editar_planta(self.msp, "matico", {"fuentes": []})
        self.assertIn("fuentes", error.exception.message_dict)

    def test_combinar_fuentes_conserva_las_existentes(self):
        anteriores = [{"autor": "A", "titulo": "T", "url": None, "referencia": "R", "campos": ["x"]}]
        self.assertEqual(servicios.combinar_fuentes(anteriores, [("T", "")]), anteriores)
        self.assertEqual(servicios.combinar_fuentes(anteriores, [("T", "https://e.org")])[0]["autor"], "")

    def test_base_de_datos_impide_nombres_repetidos_y_ediciones_incompletas(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Planta.objects.create(codigo="matico-2", nombre_comun="MATICO")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Planta.objects.filter(pk=self.planta.pk).update(actualizada_por=self.msp)

    def test_foto_subida_exige_creditos_y_descripcion(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Planta.objects.filter(pk=self.planta.pk).update(imagen_archivo="catalogo/2026/12/a.jpg")
        Planta.objects.filter(pk=self.planta.pk).update(
            imagen_archivo="catalogo/2026/12/a.jpg", imagen_descripcion="Hojas de matico"
        )

    def test_formulario_conserva_lo_escrito_si_hay_errores(self):
        form = PlantaForm(_post_valido(fuentes="", otros_nombres="Uno\nDos"))
        self.assertFalse(form.is_valid())
        self.assertIn("Uno\nDos", str(form["otros_nombres"]))

    def test_cargar_catalogo_no_sobrescribe_ediciones_del_msp(self):
        call_command("cargar_catalogo", stdout=StringIO())
        servicios.editar_planta(self.msp, "matico", {"familia": "Familia editada por el MSP"})
        salida = StringIO()
        call_command("cargar_catalogo", verbosity=2, stdout=salida)
        self.planta.refresh_from_db()
        self.assertEqual(self.planta.familia, "Familia editada por el MSP")
        self.assertIn("con contenido distinto: matico", salida.getvalue())
