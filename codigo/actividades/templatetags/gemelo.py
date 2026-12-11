"""Gemelo digital del huerto (HU-023).

Prepara lo que `_gemelo.html` necesita para dibujar el huerto en SVG, en
perspectiva isométrica (se ve en 3D, pero es un dibujo fijo generado en el
servidor, sin JavaScript ni animaciones). Usa la configuración del huerto y las
tarjetas que ya calcula `obtener_resumen_huerto`:
  - terreno con el color y la textura del suelo, y grosor de tierra;
  - cerca con altura según su tipo (arbustos, postes, botellas, malla o muro);
  - la fuente de agua al fondo del terreno;
  - una zona por diseño: cantero en tierra, estante vertical, pérgola colgante
    o piso con macetas;
  - un ícono por planta, con color, forma y texto según su estado.
No guarda datos ni decide reglas del dominio; solo traduce cada opción a un
estilo y calcula posiciones. Las plantas se reparten entre las zonas en orden
(la primera a la primera zona, la segunda a la segunda...), porque el modelo no
guarda en qué diseño está cada planta.

Cómo se proyecta: el terreno se mide en un plano (u hacia la derecha y adelante,
v hacia la izquierda y adelante, h hacia arriba) y cada punto pasa a la pantalla
con x = u - v, y = (u + v) / 2 - h. Las piezas se dibujan de atrás hacia adelante
para que las de adelante tapen a las de atrás.

Uso en una plantilla:
    {% load gemelo %}
    {% gemelo huerto tarjetas %}
"""
import math
from itertools import pairwise

from django import template

register = template.Library()

# Medidas en unidades del plano (una unidad es un píxel del viewBox).
MARGEN = 40            # de la cerca a las zonas
AGUA_FONDO = 60        # franja del fondo reservada a la fuente de agua
CELDA = 64             # espacio de cada planta dentro de una zona
ZONA_RELLENO = 16
ZONA_SEPARACION = 20
TERRENO_MINIMO = 320
ESPESOR = 16           # grosor de tierra visible bajo el terreno
PERGOLA = 64           # altura de la pérgola del diseño colgante
PANEL = 60             # altura del estante del diseño vertical
PANTALLA_X = 30        # aire a los lados del dibujo
PANTALLA_Y = 70        # aire arriba, para la etiqueta del agua y las estructuras
NOMBRE_MAXIMO = 11     # caracteres visibles del nombre bajo el ícono

# Terreno por tipo de suelo. «textura» elige el patrón que dibuja _gemelo.html;
# «lado» es el color del grosor de tierra.
SUELOS = {
    "suelo-arcilloso": {
        "color": "#b8693f", "trazo": "#8a4526", "lado": "#8f4c2a", "textura": "grietas",
        "aspecto": "tierra rojiza que se agrieta al secarse",
    },
    "suelo-limoso": {
        "color": "#a88d66", "trazo": "#80683f", "lado": "#7f6747", "textura": "lineas",
        "aspecto": "tierra fina y suave, en capas",
    },
    "suelo-arenoso": {
        "color": "#e2c88e", "trazo": "#b8975a", "lado": "#bfa268", "textura": "granos",
        "aspecto": "tierra clara con granos sueltos",
    },
    "suelo-margoso": {
        "color": "#6e4d31", "trazo": "#4a3220", "lado": "#4d3421", "textura": "grumos",
        "aspecto": "tierra oscura y fértil, en grumos",
    },
    "suelo-gredoso": {
        "color": "#cbc4b3", "trazo": "#9b937f", "lado": "#a29a86", "textura": "piedras",
        "aspecto": "tierra gris clara con piedras pequeñas",
    },
    "suelo-pantanoso": {
        "color": "#5f6d46", "trazo": "#3c4a2b", "lado": "#434e30", "textura": "ondas",
        "aspecto": "tierra húmeda con agua en la superficie",
    },
}
SUELO_NEUTRO = {
    "color": "#cfc6b4", "trazo": "#a39a86", "lado": "#a39a86", "textura": "",
    "aspecto": "tierra sin tipo reconocido",
}

# Cerca por tipo. «tipo» elige cómo se arma en _piezas_cerca.
CERCAS = {
    "cerca-viva": {"tipo": "arbustos", "color": "#5c9a42", "oscuro": "#3f6f2f",
                   "aspecto": "arbustos y plantas que crecen alrededor"},
    "cerca-natural": {"tipo": "postes", "color": "#9b7448", "oscuro": "#5e4126",
                      "aspecto": "postes y ramas de madera"},
    "cerca-reciclada": {"tipo": "botellas", "color": "#2f7fa8", "oscuro": "#1f5a78",
                        "aspecto": "botellas y materiales reutilizados de colores"},
    "cerca-metalica": {"tipo": "malla", "color": "#9aa3a8", "oscuro": "#3f474b",
                       "aspecto": "malla de metal con postes"},
    "cerca-convencional": {"tipo": "muro", "color": "#a29e96", "oscuro": "#77736c",
                           "aspecto": "muro de bloques"},
}
CERCA_NEUTRA = {"tipo": "postes", "color": "#8d918e", "oscuro": "#5d615e",
                "aspecto": "cerca sin tipo reconocido"}
COLORES_BOTELLAS = ("#2f7fa8", "#d0822c", "#4f9a55")

# Fuente de agua. «forma» elige el ícono de la etiqueta y la pieza del fondo.
AGUAS = {
    "agua-rio": {"forma": "rio", "aspecto": "una corriente de agua al fondo del terreno"},
    "agua-canal": {"forma": "canal", "aspecto": "un canal con borde de piedra al fondo del terreno"},
    "agua-goteo": {"forma": "goteo", "aspecto": "un tanque con una manguera de goteo al fondo del terreno"},
    "agua-otro": {"forma": "gota", "aspecto": "un barril con agua al fondo del terreno"},
}
AGUA_NEUTRA = {"forma": "gota", "aspecto": "un barril con agua al fondo del terreno"}

# Zona por diseño, en el orden en que se ubican. «forma» elige la estructura.
# «aspecto» es lo que la descripción y la leyenda dicen de la estructura dibujada.
DISENOS = {
    "diseno-tierra": {"orden": 1, "forma": "tierra", "fondo": "#5a3d26", "detalle": "#8a5a34",
                      "aspecto": "un cantero de madera con surcos"},
    "diseno-vertical": {"orden": 2, "forma": "vertical", "fondo": "#e9dcc0", "detalle": "#a8814f",
                        "aspecto": "una plataforma con un estante de repisas"},
    "diseno-colgante": {"orden": 3, "forma": "colgante", "fondo": "#eef1ea", "detalle": "#6b5a45",
                        "aspecto": "una pérgola de la que cuelgan las plantas"},
    "diseno-piso": {"orden": 4, "forma": "piso", "fondo": "#dcd6c8", "detalle": "#b3ab98",
                    "aspecto": "un piso de baldosas con las plantas en macetas"},
}
DISENO_NEUTRO = {"orden": 99, "forma": "", "fondo": "#eceae3", "detalle": "#b3ab98",
                 "aspecto": "un espacio de cultivo sin estructura"}

# Colores por estado de la planta: los mismos de --estado-<clave> y
# --estado-<clave>-fondo en static/css/estilos.css (una prueba los compara).
# «forma» elige el dibujo del ícono, para que el estado no dependa solo del color.
ESTADOS = {
    "planeada": {"color": "#56605c", "fondo": "#ecebe4", "forma": "hoyo"},
    "sembrada": {"color": "#6e4b22", "fondo": "#efe3cf", "forma": "semilla"},
    "creciendo": {"color": "#2e6130", "fondo": "#e2eed6", "forma": "brote"},
    "cosechada": {"color": "#795006", "fondo": "#f7e6b8", "forma": "manojo"},
    "secando": {"color": "#8c3a19", "fondo": "#fbe6d6", "forma": "colgado"},
    "empacada": {"color": "#4b4a7a", "fondo": "#e7e5f2", "forma": "caja"},
}
ESTADO_NEUTRO = {"color": "#4a4f4d", "fondo": "#e2e2dc", "forma": "hoyo"}


# ---------------------------------------------------------------- estilos

def estilo_suelo(opcion):
    """Terreno para una opción de suelo; un estilo neutro si no se reconoce."""
    return {**SUELOS.get(getattr(opcion, "codigo", ""), SUELO_NEUTRO), "nombre": _nombre(opcion)}


def estilo_cerca(opcion):
    """Cerca para una opción; un estilo neutro si no se reconoce."""
    return {**CERCAS.get(getattr(opcion, "codigo", ""), CERCA_NEUTRA), "nombre": _nombre(opcion)}


def estilo_agua(opcion):
    """Fuente de agua; un barril sencillo si no se reconoce."""
    return {**AGUAS.get(getattr(opcion, "codigo", ""), AGUA_NEUTRA), "nombre": _nombre(opcion)}


def estilo_planta(tarjeta):
    """Color, forma y textos del ícono de una planta según su estado."""
    estado = tarjeta.get("estado", "")
    nombre = tarjeta.get("nombre", "")
    etapa = tarjeta.get("etapa") or estado.capitalize() or "Sin estado"
    corto = nombre if len(nombre) <= NOMBRE_MAXIMO else nombre[:NOMBRE_MAXIMO - 1].rstrip() + "..."
    return {
        **ESTADOS.get(estado, ESTADO_NEUTRO),
        "estado": estado,
        "etapa": etapa,
        "nombre": nombre,
        "nombre_corto": corto,
    }


def ordenar_disenos(disenos):
    """Diseños en orden fijo (tierra, vertical, colgante, piso); los desconocidos al final."""
    return sorted(disenos, key=lambda d: (DISENOS.get(d.codigo, DISENO_NEUTRO)["orden"], d.nombre))


def repartir(elementos, cantidad):
    """Reparte los elementos en `cantidad` grupos, uno a cada grupo por turno."""
    grupos = [[] for _ in range(cantidad)]
    for indice, elemento in enumerate(elementos):
        grupos[indice % cantidad].append(elemento)
    return grupos


def _nombre(opcion, por_defecto="sin dato"):
    return opcion.nombre.lower() if opcion is not None else por_defecto


# ---------------------------------------------------------------- proyección y piezas

class Lienzo:
    """Pasa puntos del plano (u, v, h) a la pantalla y arma las piezas del dibujo."""

    def __init__(self, origen_x, origen_y):
        self.origen_x = origen_x
        self.origen_y = origen_y

    def punto(self, u, v, h=0):
        return round(self.origen_x + u - v, 1), round(self.origen_y + (u + v) / 2 - h, 1)

    def puntos(self, *esquinas):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in (self.punto(*e) for e in esquinas))

    def poligono(self, esquinas, relleno, trazo="none", ancho=1, opacidad=1, clase=""):
        return {"tipo": "poligono", "puntos": self.puntos(*esquinas), "relleno": relleno,
                "trazo": trazo, "ancho": ancho, "opacidad": opacidad, "clase": clase}

    def linea(self, desde, hasta, color, ancho=2, clase=""):
        (x1, y1), (x2, y2) = self.punto(*desde), self.punto(*hasta)
        return {"tipo": "linea", "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                "color": color, "ancho": ancho, "clase": clase}

    def circulo(self, centro, radio, relleno, trazo="none", clase=""):
        x, y = self.punto(*centro)
        return {"tipo": "circulo", "x": x, "y": y, "radio": radio,
                "relleno": relleno, "trazo": trazo, "clase": clase}

    def caja(self, u0, v0, u1, v1, h0, h1, arriba, frente, costado, trazo="none", clase=""):
        """Las tres caras visibles de una caja: frente (v = v1), costado (u = u1) y arriba."""
        return [
            self.poligono([(u0, v1, h0), (u1, v1, h0), (u1, v1, h1), (u0, v1, h1)], frente, trazo, clase=clase),
            self.poligono([(u1, v0, h0), (u1, v1, h0), (u1, v1, h1), (u1, v0, h1)], costado, trazo, clase=clase),
            self.poligono([(u0, v0, h1), (u1, v0, h1), (u1, v1, h1), (u0, v1, h1)], arriba, trazo, clase=clase),
        ]


def oscurecer(color, factor=0.8):
    """Un color hexadecimal más oscuro, para las caras laterales."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{int(c * factor):02x}" for c in (r, g, b))


def _a_lo_largo(desde, hasta, paso):
    """Puntos (u, v) repartidos cada `paso` unidades sobre un borde recto."""
    (u0, v0), (u1, v1) = desde, hasta
    largo = math.hypot(u1 - u0, v1 - v0)
    cantidad = max(1, int(largo // paso))
    return [(u0 + (u1 - u0) * (i + 0.5) / cantidad, v0 + (v1 - v0) * (i + 0.5) / cantidad)
            for i in range(cantidad)]


def _piezas_cerca(lienzo, cerca, bordes):
    """Piezas de la cerca sobre los bordes dados, de atrás hacia adelante."""
    piezas = []
    tipo, color, oscuro = cerca["tipo"], cerca["color"], cerca["oscuro"]
    for desde, hasta in bordes:
        (ua, va), (ub, vb) = desde, hasta
        if tipo == "arbustos":
            for u, v in _a_lo_largo(desde, hasta, 18):
                piezas.append(lienzo.circulo((u, v, 9), 11, color, oscuro, "cerca-pieza"))
                piezas.append(lienzo.circulo((u - 2, v - 2, 13), 4, "#7fb85f", clase="cerca-pieza"))
        elif tipo == "postes":
            for altura in (10, 22):
                piezas.append(lienzo.linea((ua, va, altura), (ub, vb, altura), color, 3, "cerca-pieza"))
            for u, v in _a_lo_largo(desde, hasta, 40):
                piezas.append(lienzo.linea((u, v, 0), (u, v, 28), oscuro, 5, "cerca-pieza"))
        elif tipo == "botellas":
            for i, (u, v) in enumerate(_a_lo_largo(desde, hasta, 12)):
                tono = COLORES_BOTELLAS[i % len(COLORES_BOTELLAS)]
                piezas.append(lienzo.linea((u, v, 0), (u, v, 16), tono, 7, "cerca-pieza"))
                piezas.append(lienzo.linea((u, v, 16), (u, v, 21), tono, 3, "cerca-pieza"))
        elif tipo == "malla":
            piezas.append(lienzo.poligono([(ua, va, 0), (ub, vb, 0), (ub, vb, 28), (ua, va, 28)],
                                          color, oscuro, 1, 0.35, "cerca-pieza"))
            for u, v in _a_lo_largo(desde, hasta, 10):
                piezas.append(lienzo.linea((u, v, 0), (u, v, 28), color, 1, "cerca-pieza"))
            piezas.append(lienzo.linea((ua, va, 28), (ub, vb, 28), oscuro, 2, "cerca-pieza"))
            for u, v in _a_lo_largo(desde, hasta, 50):
                piezas.append(lienzo.linea((u, v, 0), (u, v, 32), oscuro, 4, "cerca-pieza"))
        else:  # muro
            piezas.append(lienzo.poligono([(ua, va, 0), (ub, vb, 0), (ub, vb, 18), (ua, va, 18)],
                                          color, oscuro, 1, 1, "cerca-pieza"))
            piezas.append(lienzo.linea((ua, va, 9), (ub, vb, 9), oscuro, 1, "cerca-pieza"))
            piezas.append(lienzo.linea((ua, va, 18), (ub, vb, 18), "#c9c5bd", 3, "cerca-pieza"))
    return piezas


def _piezas_agua(lienzo, agua, ancho, prefijo):
    """La fuente de agua en la franja del fondo del terreno."""
    u0, v0 = MARGEN, MARGEN
    u1, v1 = ancho - MARGEN, MARGEN + AGUA_FONDO - 22
    forma = agua["forma"]
    clase = f"agua-{forma}"
    if forma == "rio":
        corriente = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        return [lienzo.poligono(corriente, f"url(#{prefijo}-agua)", "#2f7fa8", 1.5, 1, clase)]
    if forma == "canal":
        return [
            lienzo.poligono([(u0 - 5, v0 - 5), (u1 + 5, v0 - 5), (u1 + 5, v1 + 5), (u0 - 5, v1 + 5)],
                            "#a7a49b", "#7d7a72", 1, 1, clase),
            lienzo.poligono([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], "#5d9fc4", "#2f7fa8", 1, 1, clase),
        ]
    if forma == "goteo":
        tanque = lienzo.caja(u0, v0, u0 + 30, v0 + 30, 0, 44, "#a9c6d6", "#7d9fb3", "#5f8297", "#3f6478", clase)
        tubo = lienzo.linea((u0 + 30, v0 + 15, 4), (u1, v0 + 15, 4), "#2f5f7a", 3, clase)
        gotas = [lienzo.circulo((u, v0 + 15, 0), 2.5, "#5d9fc4", clase=clase)
                 for u, _ in _a_lo_largo((u0 + 40, 0), (u1, 0), 40)]
        return tanque + [tubo] + gotas
    return lienzo.caja(u0, v0, u0 + 28, v0 + 28, 0, 30, "#7fb5d1", "#8a6a45", "#6b5034", "#4f3a24", clase)


def _piezas_zona(lienzo, zona, prefijo):
    """Estructura de una zona: lo que va detrás de sus plantas y lo que va delante."""
    u0, v0, u1, v1 = zona["u0"], zona["v0"], zona["u1"], zona["v1"]
    forma, fondo, detalle = zona["forma"], zona["fondo"], zona["detalle"]
    clase = f"gemelo-zona zona-{forma or 'neutra'}"
    detras, delante = [], []
    if forma == "tierra":
        detras += lienzo.caja(u0, v0, u1, v1, 0, 12, f"url(#{prefijo}-surcos)",
                              detalle, oscurecer(detalle), "#4a3220", clase)
    elif forma == "vertical":
        detras += lienzo.caja(u0, v0, u1, v1, 0, 4, fondo, oscurecer(fondo), oscurecer(fondo, 0.7), "#a8814f", clase)
        estante = [(u0, v0, 4), (u1, v0, 4), (u1, v0, PANEL), (u0, v0, PANEL)]
        detras.append(lienzo.poligono(estante, "#c9a66b", "#8a6a3e", 1.5, 1, clase))
        for altura in (22, 40, PANEL - 2):
            detras.append(lienzo.linea((u0, v0, altura), (u1, v0, altura), "#8a6a3e", 3, clase))
    elif forma == "colgante":
        detras += lienzo.caja(u0, v0, u1, v1, 0, 3, fondo, oscurecer(fondo), oscurecer(fondo, 0.7), "#b3ab98", clase)
        for u, v in ((u0, v0), (u1, v0), (u0, v1)):
            detras.append(lienzo.linea((u, v, 3), (u, v, PERGOLA), detalle, 4, clase))
        esquinas = [(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)]
        for (ua, va), (ub, vb) in pairwise(esquinas):
            detras.append(lienzo.linea((ua, va, PERGOLA), (ub, vb, PERGOLA), detalle, 4, clase))
        delante.append(lienzo.linea((u1, v1, 3), (u1, v1, PERGOLA), detalle, 4, clase))
    elif forma == "piso":
        detras += lienzo.caja(u0, v0, u1, v1, 0, 3, f"url(#{prefijo}-baldosas)",
                              oscurecer(fondo), oscurecer(fondo, 0.7), "#b3ab98", clase)
    else:
        detras += lienzo.caja(u0, v0, u1, v1, 0, 3, fondo, oscurecer(fondo), oscurecer(fondo, 0.7), "#b3ab98", clase)
    return detras, delante


def _rotulo(lienzo, u, v, h, texto, clase="gemelo-rotulo", bajar=0):
    x, y = lienzo.punto(u, v, h)
    y = round(y + bajar, 1)
    ancho = round(len(texto) * 7.2 + 18, 1)
    return {"tipo": "rotulo", "x": x, "y": y, "texto": texto, "ancho": ancho,
            "mitad": round(ancho / 2, 1), "clase": clase}


# ---------------------------------------------------------------- armado

def _distribucion(disenos, plantas):
    """Ubica las zonas en el plano (una o dos columnas) y cada planta en su zona."""
    if not disenos:
        # Sin diseño elegido, una sola zona neutra recibe todas las plantas.
        disenos = [None]
    cantidad = len(disenos)
    grupos = repartir(plantas, cantidad)
    mayor = max(len(g) for g in grupos)
    columnas = 1 if mayor <= 1 else 2 if mayor <= 4 else 3
    filas = max(1, math.ceil(mayor / columnas))
    zona_ancho = columnas * CELDA + 2 * ZONA_RELLENO
    zona_fondo = filas * CELDA + 2 * ZONA_RELLENO
    zonas_columnas = 1 if cantidad == 1 else 2
    zonas_filas = math.ceil(cantidad / zonas_columnas)
    usado = zonas_columnas * zona_ancho + (zonas_columnas - 1) * ZONA_SEPARACION
    ancho = max(TERRENO_MINIMO, usado + 2 * MARGEN)
    fondo = MARGEN + AGUA_FONDO + zonas_filas * zona_fondo + (zonas_filas - 1) * ZONA_SEPARACION + MARGEN
    inicio_u = (ancho - usado) / 2
    zonas = []
    for indice, (diseno, grupo) in enumerate(zip(disenos, grupos, strict=True)):
        u0 = inicio_u + (indice % zonas_columnas) * (zona_ancho + ZONA_SEPARACION)
        v0 = MARGEN + AGUA_FONDO + (indice // zonas_columnas) * (zona_fondo + ZONA_SEPARACION)
        estilo = DISENOS.get(getattr(diseno, "codigo", ""), DISENO_NEUTRO)
        zonas.append({
            **estilo,
            "nombre": diseno.nombre if diseno is not None else "Sin diseño elegido",
            "u0": u0, "v0": v0, "u1": u0 + zona_ancho, "v1": v0 + zona_fondo,
            "plantas": [
                {**planta,
                 "u": u0 + ZONA_RELLENO + (n % columnas) * CELDA + CELDA / 2,
                 "v": v0 + ZONA_RELLENO + (n // columnas) * CELDA + CELDA / 2}
                for n, planta in enumerate(grupo)
            ],
        })
    return zonas, ancho, fondo


# Altura de la superficie de cada zona, donde se apoyan las plantas.
SUPERFICIE = {"tierra": 12, "vertical": 4, "colgante": 3, "piso": 3}


def _piezas_planta(lienzo, zona, planta):
    superficie = SUPERFICIE.get(zona["forma"], 3)
    x, y = lienzo.punto(planta["u"], planta["v"], superficie)
    colgada = zona["forma"] == "colgante"
    pieza = {
        **planta, "tipo": "planta", "x": x, "y": y,
        "alzado": -30 if colgada else (-28 if zona["forma"] == "piso" else -22),
        "maceta": zona["forma"] == "piso",
        "hilo": -(PERGOLA - superficie) if colgada else None,
    }
    return pieza


def enumerar(elementos):
    """«a», «a y b», «a, b y c»."""
    elementos = list(elementos)
    if len(elementos) <= 1:
        return "".join(elementos)
    return f"{', '.join(elementos[:-1])} y {elementos[-1]}"


def _descripcion(suelo, cerca, agua, zonas, plantas):
    """Dice con palabras lo mismo que muestra el dibujo, en el mismo orden: terreno,
    cerca, agua y cada zona con sus plantas y su estado."""
    partes = [
        "Vista en perspectiva del huerto.",
        f"Suelo {suelo['nombre']}: {suelo['aspecto']}.",
        f"Cerca {cerca['nombre']}: {cerca['aspecto']}.",
        f"Fuente de agua {agua['nombre']}: {agua['aspecto']}.",
    ]
    if plantas:
        total = f"{len(plantas)} planta{'s' if len(plantas) != 1 else ''}"
    else:
        total = "todavía sin plantas elegidas"
    zonas_texto = "Una zona" if len(zonas) == 1 else f"{len(zonas)} zonas"
    partes.append(f"{zonas_texto} de diseño, {total}.")
    for zona in zonas:
        contenido = enumerar(f"{p['nombre']} ({p['etapa'].lower()})" for p in zona["plantas"]) or "sin plantas"
        partes.append(f"Zona {zona['nombre'].lower()}, {zona['aspecto']}: {contenido}.")
    return " ".join(partes)


def _leyenda(suelo, cerca, agua, zonas):
    """Lo que explica la leyenda en HTML: los seis estados y la configuración dibujada."""
    return {
        "estados": [{"estado": clave, "etapa": clave.capitalize(), **estilo} for clave, estilo in ESTADOS.items()],
        "configuracion": [
            ("Suelo", suelo["nombre"], suelo["aspecto"]),
            ("Cerca", cerca["nombre"], cerca["aspecto"]),
            ("Fuente de agua", agua["nombre"], agua["aspecto"]),
        ] + [("Zona", z["nombre"].lower(), z["aspecto"]) for z in zonas],
    }


@register.inclusion_tag("actividades/_gemelo.html")
def gemelo(huerto, tarjetas=None):
    """Dibuja el gemelo digital del huerto, en perspectiva, con su configuración y sus plantas.

    `tarjetas` son las de obtener_resumen_huerto o resumen_para_supervision. Para no
    hacer consultas, la vista debe traer el huerto con select_related de cerca, suelo
    y fuente_agua, y prefetch_related de disenos.
    """
    prefijo = f"gemelo-{huerto.pk or 'nuevo'}"
    suelo = estilo_suelo(huerto.suelo)
    cerca = estilo_cerca(huerto.cerca)
    agua = estilo_agua(huerto.fuente_agua)
    plantas = [estilo_planta(t) for t in (tarjetas or [])]
    zonas, ancho, fondo = _distribucion(ordenar_disenos(huerto.disenos.all()), plantas)

    lienzo = Lienzo(PANTALLA_X + fondo, PANTALLA_Y)
    piezas = lienzo.caja(0, 0, ancho, fondo, -ESPESOR, 0, f"url(#{prefijo}-suelo)",
                         suelo["lado"], oscurecer(suelo["lado"], 0.82), clase="gemelo-suelo")
    piezas += _piezas_cerca(lienzo, cerca, [((0, 0), (0, fondo)), ((0, 0), (ancho, 0))])
    piezas += _piezas_agua(lienzo, agua, ancho, prefijo)
    for zona in zonas:
        detras, delante = _piezas_zona(lienzo, zona, prefijo)
        piezas += detras
        for planta in sorted(zona["plantas"], key=lambda p: (p["u"] + p["v"], p["u"])):
            piezas.append(_piezas_planta(lienzo, zona, planta))
        piezas += delante
    piezas += _piezas_cerca(lienzo, cerca, [((0, fondo), (ancho, fondo)), ((ancho, 0), (ancho, fondo))])
    # Los rótulos van encima de todo. El de cada zona, en su esquina de atrás (la
    # punta de arriba del rombo), que siempre queda libre y lejos de sus plantas.
    for zona in zonas:
        piezas.append(_rotulo(lienzo, zona["u0"], zona["v0"], SUPERFICIE.get(zona["forma"], 3),
                              zona["nombre"], bajar=-4))
    if not plantas:
        primera = zonas[0]
        piezas.append(_rotulo(lienzo, (primera["u0"] + primera["u1"]) / 2, (primera["v0"] + primera["v1"]) / 2,
                              SUPERFICIE.get(primera["forma"], 3), "Sin plantas elegidas", "gemelo-aviso"))

    return {
        "prefijo": prefijo,
        "ancho": round(ancho + fondo + 2 * PANTALLA_X),
        "alto": round(PANTALLA_Y + (ancho + fondo) / 2 + ESPESOR + 34),
        "origen_x": lienzo.origen_x,
        "origen_y": lienzo.origen_y,
        "suelo": suelo,
        "cerca": cerca,
        "agua": agua,
        "terreno_ancho": ancho,
        "terreno_fondo": fondo,
        "zonas": zonas,
        "piezas": piezas,
        "sin_plantas": not plantas,
        "titulo": f"Gemelo digital del huerto de {huerto.comunidad.nombre}",
        "descripcion": _descripcion(suelo, cerca, agua, zonas, plantas),
        "leyenda": _leyenda(suelo, cerca, agua, zonas),
    }
