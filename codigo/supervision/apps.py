"""Configuración de la aplicación de supervisión MSP."""

from django.apps import AppConfig


class SupervisionConfig(AppConfig):
    """Registra la aplicación de supervisión del MSP."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "supervision"
    verbose_name = "Supervisión MSP"
