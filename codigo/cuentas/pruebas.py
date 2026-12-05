"""Ayudas para las pruebas automáticas de cualquier aplicación (J4).

Desde J4, una cuenta con sesión que no aceptó las versiones vigentes de los textos
legales va a la pantalla de aceptación. Las pruebas que crean cuentas con
create_user y prueban otra función marcan esas aceptaciones con esta ayuda.
Solo se usa en pruebas: en el producto, cada aceptación la da la persona.
"""
from django.utils import timezone

from .aviso import TEXTOS_LEGALES
from .servicios import CAMPOS_ACEPTACION


def con_aceptaciones_vigentes(usuario):
    """Guarda en una cuenta de prueba las versiones vigentes de los tres textos y la devuelve."""
    ahora = timezone.now()
    campos = []
    for clave, (campo_version, campo_fecha) in CAMPOS_ACEPTACION.items():
        setattr(usuario, campo_version, TEXTOS_LEGALES[clave]["version"])
        setattr(usuario, campo_fecha, ahora)
        campos += [campo_version, campo_fecha]
    usuario.save(update_fields=campos)
    return usuario
