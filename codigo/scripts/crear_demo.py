"""
Crea un escenario ficticio para demostrar el sistema de huertos medicinales.

Antes de ejecutarlo hay que definir la contraseña de todas las cuentas de la
demostración en la variable de entorno DEMO_PASSWORD (no se guarda en el repo).

Ejecución desde la raíz del proyecto:
    .venv/bin/python manage.py shell -c "import runpy; runpy.run_path('scripts/crear_demo.py', run_name='__main__')"

Muestra cada función de V2 con datos ficticios: cuenta MSP, cinco huertos en
cuatro provincias con los tres estados de validación, actividades con foto,
insignias, temas con respuesta automática, un reporte pendiente y una planta
retirada. Las fotos se guardan en media/ (que no se sube a Git).

El script no elimina ni modifica datos preexistentes. Si detecta alguna cuenta
o comunidad del escenario, se detiene antes de comenzar.

La creación de los datos se realiza dentro de una transacción. La copia de
seguridad se genera después de confirmar la transacción.
"""

import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connections, transaction
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone
from PIL import Image, ImageDraw

from actividades.insignias import insignias_de
from actividades.models import Actividad
from actividades.servicios import (
    anular_actividad,
    nombrar_maestro,
    puntos_de_usuario,
    registrar_actividad,
)
from catalogo.models import Material, OpcionHuerto, Planta
from catalogo.servicios import retirar_planta
from comunidades.models import Comunidad, Huerto, Miembro
from comunidades.servicios import (
    configurar_huerto,
    crear_comunidad,
    elegir_planta,
    marcar_material,
    unirse_comunidad,
)
from cuentas.aviso import AVISO_DATOS_VERSION, REGLAS_FORO_VERSION, TERMINOS_VERSION
from cuentas.servicios import registrar_usuario
from foro.models import Reporte, Respuesta
from foro.moderacion import reportar
from foro.servicios import crear_tema, responder
from supervision.servicios import marca_configuracion, revisar_huerto

# ============================================================
# 1. CONFIGURACIÓN DEL ESCENARIO
# ============================================================

# La contraseña de todas las cuentas no se guarda en el repositorio: se toma de
# la variable de entorno DEMO_PASSWORD (la elige quien prepara la demostración).
CONTRASENA_DEMO = os.environ.get("DEMO_PASSWORD", "")

CUENTAS = {
    "responsable_a": {
        "username": "demo_responsable_a",
        "nombre": "Ana Responsable Los Aromos",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1988, 4, 12),
    },
    "participante_a": {
        "username": "demo_participante_a",
        "nombre": "Mateo Participante Los Aromos",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1995, 8, 21),
    },
    "responsable_b": {
        "username": "demo_responsable_b",
        "nombre": "Lucia Responsable La Esperanza",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1990, 2, 17),
    },
    "participante_b": {
        "username": "demo_participante_b",
        "nombre": "Diego Participante La Esperanza",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1997, 11, 5),
    },
    "msp": {
        "username": "demo_msp",
        "nombre": "Carolina Supervisora MSP",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1985, 6, 30),
    },
    "responsable_c": {
        "username": "demo_responsable_c",
        "nombre": "Jorge Responsable Los Cedros",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1986, 9, 3),
    },
    "responsable_d": {
        "username": "demo_responsable_d",
        "nombre": "Paula Responsable El Manantial",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1992, 1, 24),
    },
    "responsable_e": {
        "username": "demo_responsable_e",
        "nombre": "Andres Responsable Tierra Viva",
        "password": CONTRASENA_DEMO,
        "nacimiento": date(1989, 12, 9),
    },
}

NOMBRE_COMUNIDAD_A = "Huerto Medicinal Los Aromos"
NOMBRE_COMUNIDAD_B = "Huerto Medicinal La Esperanza"
NOMBRE_COMUNIDAD_C = "Huerto Medicinal Los Cedros"
NOMBRE_COMUNIDAD_D = "Huerto Medicinal El Manantial"
NOMBRE_COMUNIDAD_E = "Huerto Medicinal Tierra Viva"

NOMBRES_COMUNIDADES = (
    NOMBRE_COMUNIDAD_A,
    NOMBRE_COMUNIDAD_B,
    NOMBRE_COMUNIDAD_C,
    NOMBRE_COMUNIDAD_D,
    NOMBRE_COMUNIDAD_E,
)

# Cinco huertos en cuatro provincias (Pichincha tiene dos). Las coordenadas
# están dentro del rango del Ecuador y las direcciones son ficticias.
UBICACIONES = {
    "a": {
        "provincia": "Pichincha",
        "parroquia": "Quito",
        "direccion": "Dirección ficticia de demostración, Los Aromos",
        "area_m2": "24.00",
        "latitud": "-0.180700",
        "longitud": "-78.467800",
    },
    "b": {
        "provincia": "Pichincha",
        "parroquia": "Quito",
        "direccion": "Dirección ficticia de demostración, La Esperanza",
        "area_m2": "24.00",
        "latitud": "-0.229500",
        "longitud": "-78.524900",
    },
    "c": {
        "provincia": "Imbabura",
        "parroquia": "San Francisco",
        "direccion": "Dirección ficticia de demostración, Los Cedros",
        "area_m2": "30.00",
        "latitud": "0.351700",
        "longitud": "-78.122300",
    },
    "d": {
        "provincia": "Azuay",
        "parroquia": "El Batán",
        "direccion": "Dirección ficticia de demostración, El Manantial",
        "area_m2": "18.50",
        "latitud": "-2.900100",
        "longitud": "-79.005900",
    },
    "e": {
        "provincia": "Manabí",
        "parroquia": "Picoazá",
        "direccion": "Dirección ficticia de demostración, Tierra Viva",
        "area_m2": "40.00",
        "latitud": "-1.056200",
        "longitud": "-80.454500",
    },
}

# Actividades del Romero que llevan foto de evidencia: tipo -> (descripción, color).
FOTOS_ROMERO = {
    "siembra": ("Semillas de romero recién sembradas en el bancal.", (96, 140, 78)),
    "cuidados": ("Primer cuidado: se retiran las hierbas alrededor.", (74, 120, 92)),
    "cosecha": ("Ramas de romero cosechadas por la mañana.", (58, 110, 70)),
    "empaquetado": ("Bolsas de romero secado, etiquetadas con la fecha.", (120, 98, 70)),
}

# Ciclo de Diego en La Esperanza: da la insignia «Cuidador constante» (1 cuidado
# y 4 riegos) y deja el resto pendientes.
DIAS_CICLO_DIEGO = {
    "preparacion": 40,
    "siembra": 24,
    "cuidados": 23,
}
DIAS_RIEGOS_DIEGO = (22, 21, 20, 19)
FOTOS_DIEGO = {
    "siembra": ("Plántulas de lavanda recién colocadas en la tierra.", (112, 104, 150)),
    "cuidados": ("Lavanda con sus primeros brotes nuevos.", (96, 118, 130)),
}

INSIGNIAS_MATEO = {
    "primera_siembra",
    "guardian_del_saber",
    "primera_cosecha",
    "empaque_listo",
    "manos_versatiles",
}

MOTIVO_RECHAZO = (
    "Las coordenadas no coinciden con la dirección indicada. Corrige la "
    "ubicación en el mapa y vuelve a enviar el huerto para su revisión."
)

TELEFONO_FICTICIO = "0991234567"
METODO_SIEMBRA = "semillas"

CODIGOS_PLANTAS = (
    "romero",
    "menta",
    "lavanda",
)

CODIGOS_OPCIONES = (
    "diseno-tierra",
    "cerca-viva",
    "suelo-limoso",
    "agua-otro",
    "abono-compost",
)

CODIGOS_MATERIALES = (
    "pala",
)


# ============================================================
# 2. COMPROBACIONES PREVIAS
# ============================================================

def comprobar_sqlite():
    """Verifica que la base de datos predeterminada sea SQLite."""

    if connections["default"].vendor != "sqlite":
        raise RuntimeError(
            "Este script requiere que la base de datos predeterminada "
            "utilice SQLite."
        )

    nombre_bd = settings.DATABASES["default"]["NAME"]

    if str(nombre_bd) == ":memory:":
        raise RuntimeError(
            "No se puede generar una copia persistente desde una base "
            "SQLite en memoria."
        )


def comprobar_migraciones():
    """Comprueba que no existan migraciones pendientes."""

    executor = MigrationExecutor(connections["default"])

    pendientes = executor.migration_plan(
        executor.loader.graph.leaf_nodes()
    )

    if pendientes:
        nombres = [
            f"{migracion.app_label}.{migracion.name}"
            for migracion, _ in pendientes
        ]

        raise RuntimeError(
            "Hay migraciones pendientes. Ejecuta primero:\n"
            "  python manage.py migrate\n"
            "Migraciones pendientes: "
            + ", ".join(nombres)
        )


def comprobar_catalogo():
    """Comprueba que existan los elementos necesarios del catálogo."""

    faltantes = []

    for codigo in CODIGOS_PLANTAS:
        if not Planta.objects.filter(codigo=codigo).exists():
            faltantes.append(f"planta: {codigo}")

    for codigo in CODIGOS_OPCIONES:
        if not OpcionHuerto.objects.filter(codigo=codigo).exists():
            faltantes.append(f"opción: {codigo}")

    for codigo in CODIGOS_MATERIALES:
        if not Material.objects.filter(codigo=codigo).exists():
            faltantes.append(f"material: {codigo}")

    if faltantes:
        raise RuntimeError(
            "Faltan elementos del catálogo: "
            + ", ".join(faltantes)
            + ". Ejecuta primero:\n"
            "  python manage.py cargar_catalogo"
        )


def comprobar_contrasena_demo():
    """Comprueba que exista DEMO_PASSWORD, la contraseña de todas las cuentas."""

    if not CONTRASENA_DEMO:
        raise RuntimeError(
            "Falta la variable de entorno DEMO_PASSWORD, que se usa como "
            "contraseña de las cuentas de la demostración. Defínela "
            "antes de ejecutar el script, por ejemplo:\n"
            "  export DEMO_PASSWORD='<la contraseña que elijas>'"
        )


def comprobar_escenario_no_existe():
    """
    Evita duplicar las cuentas o comunidades de la demostración.

    No elimina ni modifica registros existentes.
    """

    usernames = [
        datos["username"]
        for datos in CUENTAS.values()
    ]

    existentes = list(
        get_user_model().objects.filter(
            username__in=usernames
        ).values_list("username", flat=True)
    )

    nombres = list(NOMBRES_COMUNIDADES)

    comunidades_existentes = list(
        Comunidad.objects.filter(
            nombre__in=nombres
        ).values_list("nombre", flat=True)
    )

    if existentes or comunidades_existentes:
        detalles = []

        if existentes:
            detalles.append(
                "Cuentas existentes: " + ", ".join(existentes)
            )

        if comunidades_existentes:
            detalles.append(
                "Comunidades existentes: "
                + ", ".join(comunidades_existentes)
            )

        raise RuntimeError(
            "El escenario parece haberse creado anteriormente. "
            "No se modificó ningún registro.\n"
            + "\n".join(detalles)
            + "\nUtiliza una base de datos de demostración limpia "
            "o revisa los registros existentes antes de continuar."
        )


# ============================================================
# 3. FUNCIONES AUXILIARES
# ============================================================

def obtener_opcion(codigo):
    return OpcionHuerto.objects.get(codigo=codigo)


def crear_cuenta(datos):
    """Crea una cuenta utilizando el servicio de registro del proyecto."""

    return registrar_usuario(
        username=datos["username"],
        password=datos["password"],
        nombre_completo=datos["nombre"],
        fecha_nacimiento=datos["nacimiento"],
        acepta_terminos=True,
        terminos_version=TERMINOS_VERSION,
        acepta_aviso=True,
        aviso_version=AVISO_DATOS_VERSION,
        acepta_reglas_foro=True,
        reglas_foro_version=REGLAS_FORO_VERSION,
    )


def crear_cuenta_msp(datos):
    """
    Crea una cuenta de supervisión del MSP.

    El comando crear_cuenta_msp pide la contraseña por teclado, así que aquí
    se usa el servicio de registro (con las tres aceptaciones) y se marca la
    cuenta como supervisora.
    """

    usuario = crear_cuenta(datos)
    usuario.es_msp = True
    usuario.save(update_fields=["es_msp"])

    return usuario


def configurar_huerto_demo(actor, ubicacion):
    """Configura un huerto con opciones existentes del catálogo y su ubicación."""

    return configurar_huerto(
        actor=actor,
        provincia=ubicacion["provincia"],
        parroquia=ubicacion["parroquia"],
        direccion=ubicacion["direccion"],
        area_m2=ubicacion["area_m2"],
        latitud=ubicacion["latitud"],
        longitud=ubicacion["longitud"],
        disenos=[
            obtener_opcion("diseno-tierra"),
        ],
        cerca=obtener_opcion("cerca-viva"),
        suelo=obtener_opcion("suelo-limoso"),
        fuente_agua=obtener_opcion("agua-otro"),
        abonos=[
            obtener_opcion("abono-compost"),
        ],
    )


def crear_foto_demo(nombre, color):
    """Genera una imagen PNG ficticia para una actividad con foto."""

    imagen = Image.new("RGB", (640, 480), color)
    dibujo = ImageDraw.Draw(imagen)
    dibujo.ellipse((200, 120, 440, 360), fill=(236, 240, 226))
    dibujo.ellipse((250, 170, 390, 310), fill=(color[0] // 2, color[1] // 2, color[2] // 2))
    dibujo.text((20, 20), "Foto ficticia de demostracion", fill=(255, 255, 255))

    contenido = BytesIO()
    imagen.save(contenido, format="PNG")

    return SimpleUploadedFile(
        f"{nombre}.png",
        contenido.getvalue(),
        content_type="image/png",
    )


def registrar(huerto, actor, tipo, fecha, planta=None, detalles="", foto=None):
    """
    Registra una actividad y comprueba que sea una creación nueva.

    foto es una tupla (descripción, color) o None. Con foto, la actividad
    guarda una imagen ficticia y su descripción.
    """

    descripcion_foto = ""
    archivo_foto = None

    if foto is not None:
        descripcion_foto, color = foto
        archivo_foto = crear_foto_demo(tipo, color)

    actividad, creada = registrar_actividad(
        huerto=huerto,
        usuario=actor,
        tipo=tipo,
        fecha=fecha,
        planta=planta,
        detalles=detalles,
        evidencia=archivo_foto,
        evidencia_descripcion=descripcion_foto,
    )

    if not creada:
        raise RuntimeError(
            f"La actividad '{tipo}' no se creó como un registro nuevo."
        )

    print(
        f"  Actividad registrada: {tipo} | "
        f"{timezone.localtime(fecha)}"
        + (" | con foto" if foto is not None else "")
    )

    return actividad


# ============================================================
# 4. COPIA DE SEGURIDAD SQLITE
# ============================================================

def crear_copia_sqlite():
    """
    Crea una copia consistente de SQLite.

    Utiliza la función backup de SQLite para incluir los datos confirmados
    aunque la base utilice el mecanismo WAL.
    """

    ruta_bd = Path(
        settings.DATABASES["default"]["NAME"]
    ).resolve()

    if not ruta_bd.exists():
        raise RuntimeError(
            f"No se encontró la base de datos: {ruta_bd}"
        )

    carpeta = Path(settings.BASE_DIR) / "copias"
    carpeta.mkdir(parents=True, exist_ok=True)

    destino = carpeta / "demo_huertos.sqlite3"

    # Se cierra la conexión de Django antes de realizar la copia.
    connections["default"].close()

    descriptor, nombre_temporal = tempfile.mkstemp(
        prefix="demo_huertos_",
        suffix=".sqlite3",
        dir=carpeta,
    )

    os.close(descriptor)

    temporal = Path(nombre_temporal)

    try:
        with closing(sqlite3.connect(str(ruta_bd))) as origen:
            with closing(sqlite3.connect(str(temporal))) as copia:
                origen.backup(copia)

        # Verificar la integridad de la copia.
        with closing(sqlite3.connect(str(temporal))) as copia:
            resultado = copia.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

        if resultado != "ok":
            raise RuntimeError(
                "La comprobación de integridad falló: "
                + resultado
            )

        # Reemplazar la copia anterior únicamente después de verificarla.
        os.replace(temporal, destino)

        return destino

    finally:
        if temporal.exists():
            temporal.unlink()


# ============================================================
# 5. CREACIÓN DEL ESCENARIO
# ============================================================

print("\n=== PREPARANDO DEMOSTRACIÓN ===")

comprobar_sqlite()
comprobar_migraciones()
comprobar_catalogo()
comprobar_contrasena_demo()
comprobar_escenario_no_existe()

print("Base de datos SQLite verificada.")
print("Migraciones aplicadas.")
print("Catálogo verificado.")
print("Contraseña de demostración (DEMO_PASSWORD) definida.")
print("No existen cuentas ni comunidades de esta demostración.")


try:

    with transaction.atomic():

        # ----------------------------------------------------
        # 5.1. CUENTAS
        # ----------------------------------------------------

        print("\n=== 1. CREANDO CUENTAS ===")

        responsable_a = crear_cuenta(
            CUENTAS["responsable_a"]
        )

        participante_a = crear_cuenta(
            CUENTAS["participante_a"]
        )

        responsable_b = crear_cuenta(
            CUENTAS["responsable_b"]
        )

        participante_b = crear_cuenta(
            CUENTAS["participante_b"]
        )

        msp = crear_cuenta_msp(
            CUENTAS["msp"]
        )

        responsable_c = crear_cuenta(
            CUENTAS["responsable_c"]
        )

        responsable_d = crear_cuenta(
            CUENTAS["responsable_d"]
        )

        responsable_e = crear_cuenta(
            CUENTAS["responsable_e"]
        )

        print("Creadas las cuatro cuentas de las comunidades A y B.")
        print("Creada la cuenta del MSP y los responsables de C, D y E.")

        # ----------------------------------------------------
        # 5.2. COMUNIDADES
        # ----------------------------------------------------

        print("\n=== 2. CREANDO COMUNIDADES ===")

        comunidad_a = crear_comunidad(
            actor=responsable_a,
            nombre=NOMBRE_COMUNIDAD_A,
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre=responsable_a.nombre_completo,
            contacto_telefono=TELEFONO_FICTICIO,
            contacto_correo="aromos@example.test",
        )

        comunidad_b = crear_comunidad(
            actor=responsable_b,
            nombre=NOMBRE_COMUNIDAD_B,
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre=responsable_b.nombre_completo,
            contacto_telefono=TELEFONO_FICTICIO,
            contacto_correo="esperanza@example.test",
        )

        unirse_comunidad(
            actor=participante_a,
            codigo_invitacion=comunidad_a.codigo_invitacion,
        )

        unirse_comunidad(
            actor=participante_b,
            codigo_invitacion=comunidad_b.codigo_invitacion,
        )

        comunidad_c = crear_comunidad(
            actor=responsable_c,
            nombre=NOMBRE_COMUNIDAD_C,
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre=responsable_c.nombre_completo,
            contacto_telefono=TELEFONO_FICTICIO,
            contacto_correo="cedros@example.test",
        )

        comunidad_d = crear_comunidad(
            actor=responsable_d,
            nombre=NOMBRE_COMUNIDAD_D,
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre=responsable_d.nombre_completo,
            contacto_telefono=TELEFONO_FICTICIO,
            contacto_correo="manantial@example.test",
        )

        comunidad_e = crear_comunidad(
            actor=responsable_e,
            nombre=NOMBRE_COMUNIDAD_E,
            tipo=Comunidad.Tipo.BARRIO,
            contacto_nombre=responsable_e.nombre_completo,
            contacto_telefono=TELEFONO_FICTICIO,
            contacto_correo="tierraviva@example.test",
        )

        print("Creadas las cinco comunidades y los participantes de A y B.")

        # ----------------------------------------------------
        # 5.3. HUERTOS
        # ----------------------------------------------------

        print("\n=== 3. CONFIGURANDO HUERTOS ===")

        huerto_a = configurar_huerto_demo(
            responsable_a,
            UBICACIONES["a"],
        )

        huerto_b = configurar_huerto_demo(
            responsable_b,
            UBICACIONES["b"],
        )

        huerto_c = configurar_huerto_demo(
            responsable_c,
            UBICACIONES["c"],
        )

        huerto_d = configurar_huerto_demo(
            responsable_d,
            UBICACIONES["d"],
        )

        huerto_e = configurar_huerto_demo(
            responsable_e,
            UBICACIONES["e"],
        )

        print("Los cinco huertos están configurados, con coordenadas.")

        # ----------------------------------------------------
        # 5.4. PLANTAS
        # ----------------------------------------------------

        print("\n=== 4. SELECCIONANDO PLANTAS ===")

        romero = elegir_planta(
            actor=responsable_a,
            planta=Planta.objects.get(codigo="romero"),
            metodo_siembra=METODO_SIEMBRA,
        )

        menta = elegir_planta(
            actor=responsable_a,
            planta=Planta.objects.get(codigo="menta"),
            metodo_siembra=METODO_SIEMBRA,
        )

        lavanda = elegir_planta(
            actor=responsable_b,
            planta=Planta.objects.get(codigo="lavanda"),
            metodo_siembra=METODO_SIEMBRA,
        )

        print("Romero y Menta seleccionados en Los Aromos.")
        print("Lavanda seleccionada en La Esperanza.")

        # ----------------------------------------------------
        # 5.5. MATERIALES
        # ----------------------------------------------------

        print("\n=== 5. REGISTRANDO MATERIALES ===")

        pala = Material.objects.get(codigo="pala")

        marcar_material(
            actor=participante_a,
            material_id=pala.pk,
            disponible=True,
        )

        marcar_material(
            actor=participante_b,
            material_id=pala.pk,
            disponible=True,
        )

        print("La pala está marcada como disponible en ambos huertos.")

        # ----------------------------------------------------
        # 5.6. HISTORIAL DEL ROMERO
        # ----------------------------------------------------

        print("\n=== 6. REGISTRANDO HISTORIAL DEL ROMERO ===")

        ahora = timezone.now()

        fechas = {
            "preparacion": ahora - timedelta(days=180),
            "diseno": ahora - timedelta(days=179),
            "ritual": ahora - timedelta(days=178),
            "siembra": ahora - timedelta(days=165),
            "senaletica": ahora - timedelta(days=164),
            "cuidados": ahora - timedelta(days=160),
            "bano": ahora - timedelta(days=155),
            "gratitud": ahora - timedelta(days=150),
            "cosecha": ahora - timedelta(days=90),
            "limpieza": ahora - timedelta(days=89),
            "secado": ahora - timedelta(days=88),
            "empaquetado": ahora - timedelta(days=78),
        }

        registrar(
            huerto_a,
            participante_a,
            "preparacion",
            fechas["preparacion"],
            detalles="Preparación inicial de la tierra del huerto.",
        )

        registrar(
            huerto_a,
            participante_a,
            "diseno",
            fechas["diseno"],
            detalles="Distribución de los espacios de cultivo.",
        )

        registrar(
            huerto_a,
            participante_a,
            "ritual",
            fechas["ritual"],
            detalles="Ritual comunitario previo a la siembra.",
        )

        secuencia_romero = (
            ("siembra", "Siembra de Romero."),
            ("senaletica", "Identificación de la planta."),
            ("cuidados", "Primer registro de cuidados."),
            ("bano", "Baño de la planta."),
            ("gratitud", "Ritual de gratitud."),
            ("cosecha", "Cosecha del Romero."),
            ("limpieza", "Limpieza posterior a la cosecha."),
            ("secado", "Inicio del secado."),
            ("empaquetado", "Empaquetado y etiquetado."),
        )

        for tipo, detalle in secuencia_romero:
            registrar(
                huerto_a,
                participante_a,
                tipo,
                fechas[tipo],
                planta=romero,
                detalles=detalle,
                foto=FOTOS_ROMERO.get(tipo),
            )

        puntos_iniciales = puntos_de_usuario(
            participante_a,
            huerto_a,
        )

        if puntos_iniciales != 120:
            raise RuntimeError(
                "Se esperaban 120 puntos antes del nombramiento, "
                f"pero se obtuvieron {puntos_iniciales}."
            )

        print(
            "Puntos del participante antes del nombramiento:",
            puntos_iniciales,
        )

        # ----------------------------------------------------
        # 5.7. NOMBRAMIENTO DEL MAESTRO
        # ----------------------------------------------------

        print("\n=== 7. NOMBRANDO AL MAESTRO ===")

        miembro_a = Miembro.objects.get(
            usuario=participante_a
        )

        nombrar_maestro(
            huerto=huerto_a,
            usuario_autor=responsable_a,
            candidato=miembro_a,
            motivo=(
                "Ha completado el ciclo de cultivo del Romero y demuestra "
                "experiencia en preparación, siembra, cuidados, cosecha y "
                "procesamiento de plantas medicinales."
            ),
            maestro_esperado_id=None,
        )

        print("Mateo ha sido nombrado Maestro de Los Aromos.")

        # ----------------------------------------------------
        # 5.8. VALIDACIÓN DE LOS 15 DÍAS
        # ----------------------------------------------------

        print("\n=== 8. PROBANDO LA REGLA DE LOS 15 DÍAS ===")

        fecha_rechazada = (
            fechas["preparacion"] + timedelta(days=14)
        )

        try:
            registrar_actividad(
                huerto=huerto_a,
                usuario=participante_a,
                tipo="siembra",
                fecha=fecha_rechazada,
                planta=menta,
                detalles="Prueba de siembra antes del plazo mínimo.",
            )

        except ValidationError as error:

            mensaje = " ".join(error.messages)

            if "15 días" not in mensaje:
                raise

            print(
                "Validación correcta: se rechazó la siembra a los 14 días."
            )
            print("Mensaje:", mensaje)

        else:
            raise RuntimeError(
                "La aplicación aceptó una siembra antes de los 15 días."
            )

        # ----------------------------------------------------
        # 5.9. SIEMBRA Y ANULACIÓN DE MENTA
        # ----------------------------------------------------

        print(
            "\n=== 9. REGISTRANDO Y ANULANDO LA SIEMBRA DE MENTA ==="
        )

        actividad_menta, creada = registrar_actividad(
            huerto=huerto_a,
            usuario=participante_a,
            tipo="siembra",
            fecha=timezone.now(),
            planta=menta,
            detalles=(
                "Siembra válida de prueba para demostrar la anulación."
            ),
        )

        if not creada:
            raise RuntimeError(
                "No se creó una nueva actividad de Menta."
            )

        puntos_tras_siembra = puntos_de_usuario(
            participante_a,
            huerto_a,
        )

        if puntos_tras_siembra != 135:
            raise RuntimeError(
                "Se esperaban 135 puntos después de la siembra, "
                f"pero se obtuvieron {puntos_tras_siembra}."
            )

        print(
            "Puntos después de la siembra:",
            puntos_tras_siembra,
        )

        actividad_anulada, maestro_retirado = anular_actividad(
            actividad_id=actividad_menta.pk,
            usuario_autor=responsable_a,
            motivo=(
                "Anulación de la actividad de prueba para demostrar "
                "la reversión del estado y de los puntos."
            ),
        )

        if maestro_retirado:
            raise RuntimeError(
                "El sistema retiró al Maestro cuando debía conservarlo."
            )

        puntos_finales = puntos_de_usuario(
            participante_a,
            huerto_a,
        )

        if puntos_finales != 120:
            raise RuntimeError(
                "Se esperaban 120 puntos después de la anulación, "
                f"pero se obtuvieron {puntos_finales}."
            )

        if actividad_anulada.estado != Actividad.Estado.ANULADA:
            raise RuntimeError(
                "La actividad de Menta no quedó anulada."
            )

        print("Actividad de Menta anulada correctamente.")
        print("Puntos después de la anulación:", puntos_finales)
        print("Mateo conserva su nombramiento como Maestro.")

        # ----------------------------------------------------
        # 5.10. CICLO DE DIEGO EN LA ESPERANZA
        # ----------------------------------------------------

        print("\n=== 10. REGISTRANDO EL CICLO DE DIEGO ===")

        registrar(
            huerto_b,
            participante_b,
            "preparacion",
            ahora - timedelta(days=DIAS_CICLO_DIEGO["preparacion"]),
            detalles="Preparación de la tierra para la lavanda.",
        )

        registrar(
            huerto_b,
            participante_b,
            "siembra",
            ahora - timedelta(days=DIAS_CICLO_DIEGO["siembra"]),
            planta=lavanda,
            detalles="Siembra de Lavanda.",
            foto=FOTOS_DIEGO["siembra"],
        )

        registrar(
            huerto_b,
            participante_b,
            "cuidados",
            ahora - timedelta(days=DIAS_CICLO_DIEGO["cuidados"]),
            planta=lavanda,
            detalles="Primer registro de cuidados.",
            foto=FOTOS_DIEGO["cuidados"],
        )

        for dias in DIAS_RIEGOS_DIEGO:
            registrar(
                huerto_b,
                participante_b,
                "riego",
                ahora - timedelta(days=dias),
                planta=lavanda,
                detalles="Riego de la lavanda.",
            )

        print("Diego completó cinco cuidados y riegos de la Lavanda.")

        # ----------------------------------------------------
        # 5.11. FORO: TEMAS CON RESPUESTA AUTOMÁTICA Y UN REPORTE
        # ----------------------------------------------------

        print("\n=== 11. PUBLICANDO TEMAS EN EL FORO ===")

        tema_romero = crear_tema(
            participante_a,
            "¿Cómo seco el romero sin perder el aroma?",
            "Cosechamos varias ramas y queremos secarlas sin que pierdan "
            "el olor. ¿Qué método les ha funcionado en su huerto?",
            planta=Planta.objects.get(codigo="romero"),
        )

        tema_lavanda = crear_tema(
            participante_b,
            "Mi lavanda ya tiene brotes nuevos",
            "Después de cinco registros de cuidados y riegos aparecieron "
            "los primeros brotes. ¿Cada cuánto conviene regarla ahora?",
            planta=Planta.objects.get(codigo="lavanda"),
        )

        tema_menta = crear_tema(
            responsable_a,
            "Menta en maceta o directamente en la tierra",
            "Queremos volver a sembrar menta en Los Aromos. ¿Funciona mejor "
            "en maceta o en el bancal?",
            planta=Planta.objects.get(codigo="menta"),
        )

        tema_semillas = crear_tema(
            responsable_c,
            "Intercambio de semillas entre comunidades",
            "Los Cedros propone un intercambio de semillas entre las "
            "comunidades de la red. ¿Quién se anima?",
        )

        responder(
            responsable_a,
            tema_romero.pk,
            "Nosotros lo secamos a la sombra, en manojos colgados y en un "
            "lugar ventilado.",
        )

        responder(
            participante_a,
            tema_lavanda.pk,
            "Cuando aparecen los brotes conviene regar solo cuando la tierra "
            "esté seca al tacto.",
        )

        respuesta_publicitaria = responder(
            responsable_e,
            tema_semillas.pk,
            "Compra tus plantas medicinales al mejor precio en mi tienda en "
            "línea. Escríbeme y te hago descuento.",
        )

        reportar(
            responsable_c,
            "respuesta",
            respuesta_publicitaria.pk,
            Reporte.Motivo.SPAM,
            "Es publicidad y no tiene relación con el intercambio de semillas.",
        )

        print("Cuatro temas publicados; tres llevan respuesta automática.")
        print("Una respuesta publicitaria quedó reportada, pendiente de moderación.")

        # ----------------------------------------------------
        # 5.12. PLANTA RETIRADA DEL CATÁLOGO
        # ----------------------------------------------------

        print("\n=== 12. RETIRANDO UNA PLANTA DEL CATÁLOGO ===")

        # La Lavanda ya está elegida en La Esperanza y en un tema del foro:
        # el retiro no las borra, solo las marca como retiradas.
        retirar_planta(msp, "lavanda")

        print("Lavanda retirada del catálogo por el MSP.")

        # ----------------------------------------------------
        # 5.13. REVISIÓN DEL MSP
        # ----------------------------------------------------

        print("\n=== 13. REVISANDO LOS HUERTOS COMO MSP ===")

        # Quedan dos validados (A y C), uno rechazado con motivo (D) y dos
        # pendientes (B y E), para mostrar los tres estados en el panel.
        revisiones = (
            (huerto_a, Huerto.EstadoValidacion.VALIDADO, ""),
            (huerto_c, Huerto.EstadoValidacion.VALIDADO, ""),
            (huerto_d, Huerto.EstadoValidacion.RECHAZADO, MOTIVO_RECHAZO),
        )

        for huerto, decision, motivo in revisiones:
            huerto.refresh_from_db()

            revision = revisar_huerto(
                msp,
                huerto.pk,
                decision,
                motivo=motivo,
                configuracion_vista=marca_configuracion(huerto),
            )

            print(
                f"  {huerto.comunidad.nombre} ({huerto.provincia}): "
                f"{revision.get_estado_resultante_display()}"
            )

        print("Los huertos B y E quedan pendientes de revisión.")

        # ----------------------------------------------------
        # 5.14. VALIDACIÓN FINAL
        # ----------------------------------------------------

        print("\n=== 14. VERIFICANDO RESULTADOS ===")

        huerto_a.refresh_from_db()
        huerto_b.refresh_from_db()

        if huerto_a.maestro_id != miembro_a.pk:
            raise RuntimeError(
                "No se conservó el nombramiento del Maestro."
            )

        activas = Actividad.objects.filter(
            huerto=huerto_a,
            estado=Actividad.Estado.ACTIVA,
        ).count()

        anuladas = Actividad.objects.filter(
            huerto=huerto_a,
            estado=Actividad.Estado.ANULADA,
        ).count()

        if activas != 12 or anuladas != 1:
            raise RuntimeError(
                "Conteo inesperado de actividades: "
                f"{activas} activas y {anuladas} anuladas."
            )

        if Huerto.objects.filter(
            comunidad=comunidad_a
        ).count() != 1:
            raise RuntimeError(
                "La Comunidad A no tiene exactamente un huerto."
            )

        if Huerto.objects.filter(
            comunidad=comunidad_b
        ).count() != 1:
            raise RuntimeError(
                "La Comunidad B no tiene exactamente un huerto."
            )

        huertos = Huerto.objects.all()

        if huertos.count() != 5:
            raise RuntimeError(
                f"Se esperaban 5 huertos y hay {huertos.count()}."
            )

        provincias = set(huertos.values_list("provincia", flat=True))

        if len(provincias) != 4:
            raise RuntimeError(
                "Se esperaban huertos en 4 provincias y hay "
                f"{len(provincias)}: {sorted(provincias)}."
            )

        if huertos.filter(latitud__isnull=True).exists() or huertos.filter(
            longitud__isnull=True
        ).exists():
            raise RuntimeError("Algún huerto quedó sin coordenadas.")

        estados = {
            estado: huertos.filter(validacion_estado=estado).count()
            for estado in Huerto.EstadoValidacion.values
        }

        if estados != {"pendiente": 2, "validado": 2, "rechazado": 1}:
            raise RuntimeError(
                f"Estados de validación inesperados: {estados}."
            )

        if not get_user_model().objects.get(username="demo_msp").es_msp:
            raise RuntimeError("La cuenta demo_msp no es de supervisión.")

        con_foto = Actividad.objects.exclude(evidencia="").count()

        if con_foto != 6:
            raise RuntimeError(
                f"Se esperaban 6 actividades con foto y hay {con_foto}."
            )

        automaticas = Respuesta.objects.filter(automatica=True).count()

        if automaticas != 3:
            raise RuntimeError(
                f"Se esperaban 3 respuestas automáticas y hay {automaticas}."
            )

        pendientes = Reporte.objects.filter(
            estado=Reporte.Estado.PENDIENTE
        ).count()

        if pendientes != 1:
            raise RuntimeError(
                f"Se esperaba 1 reporte pendiente y hay {pendientes}."
            )

        retiradas = list(
            Planta.objects.filter(activa=False).values_list(
                "codigo", flat=True
            )
        )

        if retiradas != ["lavanda"]:
            raise RuntimeError(
                f"Se esperaba solo la lavanda retirada y hay {retiradas}."
            )

        obtenidas_mateo = {
            insignia["codigo"]
            for insignia in insignias_de(participante_a)
            if insignia["obtenida"]
        }

        if obtenidas_mateo != INSIGNIAS_MATEO:
            raise RuntimeError(
                f"Insignias de Mateo inesperadas: {sorted(obtenidas_mateo)}."
            )

        obtenidas_diego = {
            insignia["codigo"]
            for insignia in insignias_de(participante_b)
            if insignia["obtenida"]
        }

        if obtenidas_diego != {"primera_siembra", "cuidador_constante"}:
            raise RuntimeError(
                f"Insignias de Diego inesperadas: {sorted(obtenidas_diego)}."
            )

        print("Comunidad A:", comunidad_a.nombre)
        print("Huerto A ID:", huerto_a.pk)
        print(
            "Maestro:",
            huerto_a.maestro.usuario.nombre_completo,
        )
        print("Puntos del participante:", puntos_finales)
        print("Actividades activas:", activas)
        print("Actividades anuladas:", anuladas)

        print("\nComunidad B:", comunidad_b.nombre)
        print("Huerto B ID:", huerto_b.pk)

        print("\nActividades con foto:", con_foto)
        print("Respuestas automáticas:", automaticas)
        print("Reportes pendientes:", pendientes)
        print("Plantas retiradas:", ", ".join(retiradas))
        print("Insignias de Mateo:", ", ".join(sorted(obtenidas_mateo)))
        print("Insignias de Diego:", ", ".join(sorted(obtenidas_diego)))

        print("\nHuertos por provincia y estado:")

        for huerto in huertos.select_related("comunidad").order_by("pk"):
            print(
                f"  {huerto.comunidad.nombre} | {huerto.provincia} | "
                f"{huerto.latitud}, {huerto.longitud} | "
                f"{huerto.get_validacion_estado_display()}"
            )

        print("\n=== RESUMEN DE CUENTAS ===")

        for rol, datos in CUENTAS.items():
            print(f"{rol}: {datos['username']}")

    # La transacción se confirma al salir del bloque.

except Exception:
    print(
        "\nERROR: la creación no se completó. "
        "La transacción fue revertida. Revisa el error anterior."
    )
    raise


# ============================================================
# 6. GENERAR COPIA DE SEGURIDAD
# ============================================================

print("\n=== CREANDO COPIA DE LA BASE DE DATOS ===")

try:
    copia = crear_copia_sqlite()

except Exception as error:
    print(
        "\nATENCIÓN: los datos de demostración sí se crearon y "
        "confirmaron, pero no se pudo generar la copia de seguridad."
    )
    print("Error de respaldo:", error)
    raise

print("Copia de demostración:", copia)
print("Integridad SQLite: ok")

print("\n=== DEMOSTRACIÓN PREPARADA CORRECTAMENTE ===")
