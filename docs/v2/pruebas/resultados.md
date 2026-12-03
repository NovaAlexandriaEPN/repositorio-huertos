# Casos de prueba y resultados de la versión 2

## Línea base de V1

Medida sobre la etiqueta `v1.0` con coverage.py 7.18.0 y Ruff 0.17.6, según `codigo/pyproject.toml`. Se compara con V2 al final.

| Métrica | V1 (`v1.0`) | V2 |
|---|---|---|
| Pruebas automáticas | 188 de 188 correctas | pendiente |
| Cobertura total de líneas | 92.3 % (1562 sentencias, 121 sin cubrir) | pendiente |
| Hallazgos de Ruff | 182 | pendiente |

### Cobertura por módulo

| Módulo | V1 | V2 |
|---|---:|---|
| `actividades` | 85.5 % | pendiente |
| `catalogo` | 95.6 % | pendiente |
| `comunidades` | 94.3 % | pendiente |
| `cuentas` | 95.6 % | pendiente |
| `huertos` | 97.5 % | pendiente |

### Hallazgos de Ruff por módulo

| Módulo | V1 | V2 |
|---|---:|---|
| `actividades` | 110 | pendiente |
| `catalogo` | 51 | pendiente |
| `comunidades` | 19 | pendiente |
| `scripts` | 2 | pendiente |
| `cuentas` | 0 | pendiente |
| `huertos` | 0 | pendiente |

Medido con Python 3.13.18 en Linux. En `v1.0` el código está en la raíz, así que `pyproject.toml` se copió allí para medir; no se modificó nada de V1.

## Qué mide cada herramienta

### Cobertura (coverage.py)

Ejecuta las pruebas automáticas y registra qué líneas del código se ejecutaron. La cobertura de un módulo es el
porcentaje de sus sentencias que alguna prueba recorrió, por ejemplo 85.5 % en `actividades` significa que 65 de
sus 447 sentencias no las ejecuta ninguna prueba. No dice que las pruebas sean buenas, solo qué código nunca se
comprueba. La meta de RC-12 es al menos 80 % en las aplicaciones del dominio. Se miden las aplicaciones y `huertos/`,
y se omiten las migraciones, los `tests.py`, `manage.py`, `wsgi.py`, `asgi.py` y `scripts/`.

### Análisis estático (Ruff)

Lee el código sin ejecutarlo y señala errores probables, malas prácticas y problemas de estilo. Cada hallazgo lleva
el código de una regla. Cuenta un hallazgo por cada línea señalada, así que un archivo puede sumar muchos. La meta
de RC-11 es cero hallazgos. Las reglas activas están en `codigo/pyproject.toml`.

| Regla | Qué señala | Gravedad práctica |
|---|---|---|
| E501 | Línea de más de 120 caracteres | Estilo |
| E701, E702 | Varias sentencias en una sola línea (con `:` o con `;`) | Estilo |
| I001 | Imports sin ordenar | Estilo |
| W292 | Falta el salto de línea al final del archivo | Estilo |
| UP017 | Se usa `timezone.utc` en lugar de `datetime.UTC` | Sintaxis anticuada |
| F401 | Import que no se usa | Posible código muerto |
| N802, N806 | Nombre de función o variable que no está en minúsculas | Convención de nombres |
| D103 | Función pública de `servicios.py` sin docstring | Documentación (RC-11) |
| DJ001 | `null=True` en un campo de texto de un modelo | Diseño de modelos |
| DJ008 | Modelo sin método `__str__` | Diseño de modelos |
| DJ012 | Elementos del modelo en orden no recomendado | Diseño de modelos |

## Qué significan los hallazgos de cada módulo

| Módulo | Hallazgos | De qué están hechos |
|---|---:|---|
| `actividades` | 110 | 39 líneas largas (E501), 54 con varias sentencias (E701 28, E702 26), 11 funciones sin docstring (D103) y 6 menores. Casi todo es formato, y 80 de los 110 están en `tests.py`. |
| `catalogo` | 51 | 16 imports sin ordenar (I001), 11 campos de texto con `null=True` (DJ001), 6 imports sin uso (F401), 6 líneas largas (E501) y 12 menores. |
| `comunidades` | 19 | 7 funciones sin docstring (D103), 5 modelos con orden no recomendado (DJ012), 4 imports sin ordenar (I001) y 3 menores. |
| `scripts` | 2 | 1 import sin ordenar y 1 archivo sin salto de línea final. |
| `cuentas`, `huertos` | 0 | Sin hallazgos. |

Un hallazgo no es un defecto de la aplicación: ninguno de los 182 impidió que las 188 pruebas pasaran. Los de estilo
(E501, E701, E702, I001, W292, UP017) no cambian el comportamiento. Los de más valor para la calidad son D103
(documentación exigida por RC-11) y DJ001 (diseño de los modelos). Dos de los F401 son intencionales: `catalogo/datos/__init__.py`
reexporta los datos y `comunidades/apps.py` importa `checks` para registrar las comprobaciones.