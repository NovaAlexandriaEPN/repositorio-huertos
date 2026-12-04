"""Comando de administración para crear una cuenta de supervisión MSP."""
import datetime
import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from cuentas.aviso import AVISO_DATOS_VERSION


class Command(BaseCommand):
    help = "Crea una cuenta de supervisión del MSP pidiendo la contraseña sin mostrarla."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            required=True,
            help="Nombre de usuario único para la cuenta MSP.",
        )
        parser.add_argument(
            "--nombre",
            required=True,
            help="Nombre completo del supervisor del MSP.",
        )
        parser.add_argument(
            "--fecha-nacimiento",
            default="1990-01-01",
            help="Fecha de nacimiento en formato AAAA-MM-DD (por defecto 1990-01-01).",
        )

    def handle(self, *args, **options):
        usuario_modelo = get_user_model()
        username = options["username"].strip()
        nombre_completo = options["nombre"].strip()

        if not username:
            raise CommandError("El nombre de usuario no puede estar vacío.")
        if not nombre_completo:
            raise CommandError("El nombre completo no puede estar vacío.")

        try:
            fecha_nacimiento = datetime.date.fromisoformat(options["fecha_nacimiento"])
        except ValueError as error:
            raise CommandError(
                "La fecha de nacimiento debe tener el formato AAAA-MM-DD."
            ) from error

        if usuario_modelo.objects.filter(username__iexact=username).exists():
            raise CommandError(f"Ya existe una cuenta con el usuario '{username}'.")

        clave_1 = getpass.getpass("Contraseña para la cuenta MSP: ")
        clave_2 = getpass.getpass("Confirmar contraseña: ")
        if clave_1 != clave_2:
            raise CommandError("Las contraseñas no coinciden.")
        if not clave_1:
            raise CommandError("La contraseña no puede estar vacía.")

        usuario = usuario_modelo(
            username=username,
            nombre_completo=nombre_completo,
            fecha_nacimiento=fecha_nacimiento,
            es_msp=True,
            is_active=True,
            consentimiento_fecha=timezone.now(),
            consentimiento_version=AVISO_DATOS_VERSION,
        )
        try:
            validate_password(clave_1, user=usuario)
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error

        usuario.set_password(clave_1)
        try:
            with transaction.atomic():
                usuario.full_clean()
                usuario.save()
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error

        self.stdout.write(
            self.style.SUCCESS(f"Cuenta MSP '{usuario.username}' creada correctamente.")
        )
