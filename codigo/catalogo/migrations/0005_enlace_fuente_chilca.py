"""D-05: el enlace de una fuente de la ficha de Chilca dejó de responder (404).

El repositorio del ISTMAS sirve el mismo archivo desde su API. Esta migración cambia el
enlace en las bases que ya tienen la ficha cargada, porque `cargar_catalogo` conserva los
registros existentes y no lo actualizaría. Solo toca esa fuente; el resto de la ficha queda igual.
"""

from django.db import migrations

ENLACE_ROTO = "https://dspace.istmas.edu.ec/bitstreams/b13678cc-aaa6-40dc-94f2-568ed6d9edb7/download"
ENLACE_NUEVO = "https://dspace-api.istmas.edu.ec/server/api/core/bitstreams/b13678cc-aaa6-40dc-94f2-568ed6d9edb7/content"


def cambiar_enlace(apps, schema_editor, origen=ENLACE_ROTO, destino=ENLACE_NUEVO):
    Planta = apps.get_model("catalogo", "Planta")
    for planta in Planta.objects.filter(codigo="chilca"):
        fuentes = planta.fuentes if isinstance(planta.fuentes, list) else []
        cambiadas = [{**f, "url": destino} if isinstance(f, dict) and f.get("url") == origen else f for f in fuentes]
        if cambiadas != fuentes:
            planta.fuentes = cambiadas
            planta.save(update_fields=["fuentes"])


def restaurar_enlace(apps, schema_editor):
    cambiar_enlace(apps, schema_editor, origen=ENLACE_NUEVO, destino=ENLACE_ROTO)


class Migration(migrations.Migration):

    dependencies = [
        ("catalogo", "0004_gestion_msp"),
    ]

    operations = [
        migrations.RunPython(cambiar_enlace, restaurar_enlace),
    ]
