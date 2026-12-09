"""Las 24 provincias del Ecuador. La lista vive en huertos/provincias.py, que es compartida.

Este módulo se conserva para que los imports existentes (comunidades.models,
supervision y las migraciones) sigan funcionando sin cambios.
"""

from huertos.provincias import PROVINCIAS, Provincia

__all__ = ["PROVINCIAS", "Provincia"]
