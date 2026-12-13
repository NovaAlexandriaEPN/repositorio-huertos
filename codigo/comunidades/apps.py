from django.apps import AppConfig


class ComunidadesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'comunidades'

    def ready(self):
            from . import checks  # noqa: F401  (se importa para registrar las comprobaciones)
