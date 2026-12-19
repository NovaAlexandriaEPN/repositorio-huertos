# Diseño de la interfaz V2

Autora: Doménica Astudillo (diseñadora). Actualizado el 19 de diciembre de 2026.

Página breve de la identidad, los componentes y la accesibilidad de la versión 2. Lo que no cambió desde V1 (cómo se arma una pantalla, menú, recorrido, guía de estilo y fotos del catálogo) sigue en [docs/v1/diseno/](../../v1/diseno/README.md).

## 1. Identidad

**Estilo:** botánico y sereno, igual que en V1. Fondo marfil, verde bosque como color principal, salvia para destacar y terracota como acento pequeño (raya bajo los títulos, avisos y botones de acción delicada). Títulos con serifa (Playfair Display o Georgia) y texto sin serifa (DM Sans, Segoe UI o la fuente del sistema). No se descargan fuentes ni recursos de internet: la aplicación funciona sin conexión, salvo los mosaicos del mapa.

**Marca** (`static/img/marca/`):

| Archivo | Uso |
|---|---|
| `logotipo.svg` | Hoja y nombre, para documentos, el README y el informe |
| `isotipo.svg` | Solo la hoja |
| `favicon.svg` | Icono de la pestaña del navegador |

En la aplicación el nombre «Huertos» se escribe como texto HTML junto al símbolo `#i-hoja`, para que se lea y se amplíe como texto.

**Colores.** Todos viven en el bloque `:root` de `static/css/estilos.css`. Los de V1 están en la [guía de estilo](../../v1/diseno/guia_estilo.md). V2 agrega un color de texto y uno de fondo por estado, con un contraste de al menos 5,4:1 entre ambos. Los usan las etiquetas de estado, el gemelo y los marcadores del mapa:

| Grupo | Estados |
|---|---|
| Huerto (validación del MSP) | pendiente `#8a4b0f`, validado `#1f5a37`, rechazado `#9e2f1d` |
| Planta (en orden de avance) | planeada `#56605c`, sembrada `#6e4b22`, creciendo `#2e6130`, cosechada `#795006`, secando `#8c3a19`, empacada `#4b4a7a` |
| Moderación y neutros | oculto, descartado y anulada `#4a4f4d` |

**Iconos.** Iconos de línea propios en SVG, en `templates/componentes/iconos.html`: `hoja`, `inicio`, `brote`, `libro`, `calendario`, `comunidad`, `historial`, `persona`, `salir`, `flecha`, `gota`, `check`, `conversacion`, `cita`, `mapa` y `trofeo`. Se usan con `<svg class="icono" aria-hidden="true"><use href="#i-NOMBRE"/></svg>`, siempre junto a un texto.

## 2. Componentes

Los de V1 (mensajes, errores, menú, aviso de datos, dato de ficha, opciones del huerto y resumen de selección) se conservan. V2 agrega estos, todos en `templates/componentes/` salvo el gemelo:

| Componente | Qué hace | Dónde se usa |
|---|---|---|
| `confirmacion.html` | Resumen de lo que se va a hacer, avisos de lo que pasará y un botón con el verbo de la acción («Confirmar anulación») | Anular, retirar, validar, rechazar, ocultar, restaurar y reactivar |
| `etiqueta_estado.html` | Etiqueta con un punto de color y siempre con su texto | Panel del MSP, Mi huerto, mapa, foro, historial |
| `paginacion.html` | Anterior, página actual y siguiente, conservando los filtros | Panel del MSP y foro (20 por página) |
| `imagen.html` | Foto con texto alternativo obligatorio (5 a 150 caracteres) y crédito opcional | Foro, evidencias de actividades, catálogo |
| `error_campo.html` | Error junto a su campo, además del resumen «Revisa estos datos» | Todos los formularios |
| `texto_legal.html` | Términos, aviso de datos o reglas del foro, completos y plegables | Registro, perfil y aceptación de condiciones |
| `actividades/_gemelo.html` | Gemelo digital: dibujo isométrico del huerto con suelo, cerca, agua, zonas y cada planta con su estado. Sin JavaScript ni animaciones | Mi huerto y ficha del huerto del MSP |
| `403.html`, `404.html`, `500.html` | Páginas de error con la marca y un enlace para volver | Toda la aplicación |

**Tablas que pasan a bloques.** Cuando una tabla ya no cabe, cada fila pasa a ser un bloque y cada dato lleva su nombre encima. Así ninguna columna queda cortada ni hace falta deslizar de lado. Para usarlo, la caja lleva `marco-tabla`, la tabla `tabla-bloques` y cada `<td>` un `data-titulo`. Depende del ancho de la caja (`@container`), no del de la pantalla, así que también funciona con la barra lateral o con zoom. Se usa en el historial, la ficha del huerto, la gestión del catálogo y la lista del mapa. El panel del MSP hace lo mismo con `tabla-panel` (D-04).

## 3. Accesibilidad

- **Texto antes que color.** Estados, niveles, insignias y avisos siempre tienen texto; el color solo acompaña.
- **Contraste.** El texto y las etiquetas cumplen al menos 4,5:1 sobre los fondos claros. El anillo de foco (`--foco`, `#9a3f1e`) también.
- **Teclado.** «Saltar al contenido» es el primer elemento. Todo se recorre con Tab en el orden visual, con un foco visible de 3 px. El menú de la cuenta se abre con `<details>` y el gemelo recibe el foco para desplazarlo en celular.
- **Lectores de pantalla.** Cada imagen tiene texto alternativo. El gemelo tiene `<title>` y `<desc>`, y cada planta su propio `<title>`. Los iconos decorativos llevan `aria-hidden`. Los nombres de las fases en el calendario compacto quedan ocultos a la vista pero se leen.
- **Lighthouse (CP-17, 15 de diciembre).** Accesibilidad en escritorio: acceso 100, registro 100, Mi huerto 96, configurador 97, mapa 96, foro 95, tema 96 y panel MSP 96. En celular, 100 en todas salvo el configurador, con 97. El contraste que descontaba puntos (títulos del menú y botones de ubicación) se corrigió después en D-07.
- **Anchos y zoom.** RC-13 pide que no haya desplazamiento lateral a 360, 768 y 1366 px. En D6 se revisaron 95 vistas de pantalla (de responsable, participante, MSP y un usuario sin comunidad, además de las pantallas sin sesión y de formularios con errores) a 11 anchos entre 320 y 1920 px. Eso equivale a hacer zoom del 50 % al 400 % en una pantalla de 1280 px. Ninguna se desborda, recorta texto, parte una palabra a la mitad ni tapa un control.

## 4. Capturas finales

Tomadas el 19 de diciembre de 2026 con la base de demostración (`scripts/crear_demo.py`), a 1280 px de ancho; las de celular a 375 px.

| Archivo | Pantalla |
|---|---|
| [01_iniciar_sesion.jpg](01_iniciar_sesion.jpg) | Iniciar sesión |
| [02_mi_huerto.jpg](02_mi_huerto.jpg) | Mi huerto: validación del MSP, bloque destacado y resumen |
| [03_gemelo.jpg](03_gemelo.jpg) | Gemelo digital con su leyenda |
| [04_historial.jpg](04_historial.jpg) | Historial de actividades con una anulada y evidencias |
| [05_catalogo.jpg](05_catalogo.jpg) | Catálogo de plantas |
| [06_ficha_planta.jpg](06_ficha_planta.jpg) | Ficha de la menta |
| [07_calendario.jpg](07_calendario.jpg) | Calendario lunar por mes |
| [08_foro_respuesta_automatica.jpg](08_foro_respuesta_automatica.jpg) | Respuesta automática del foro con contraindicaciones y fuentes |
| [09_mapa.jpg](09_mapa.jpg) | Mapa de huertos y su listado accesible |
| [10_panel_msp.jpg](10_panel_msp.jpg) | Panel del MSP |
| [11_ficha_huerto_msp.jpg](11_ficha_huerto_msp.jpg) | Ficha del huerto para el MSP |
| [12_confirmacion.jpg](12_confirmacion.jpg) | Confirmación de una anulación |
| [13_celular.jpg](13_celular.jpg) | Celular: Mi huerto, historial en bloques y panel del MSP en bloques |

![Mi huerto](02_mi_huerto.jpg)

![Celular: Mi huerto, historial y panel del MSP](13_celular.jpg)
