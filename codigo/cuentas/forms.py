from django import forms
from django.contrib.auth.password_validation import password_validators_help_text_html

from .aviso import AVISO_DATOS_VERSION, REGLAS_FORO_VERSION, TERMINOS_VERSION, TEXTOS_LEGALES
from .models import Usuario

# Campo oculto de versión, versión vigente y texto que cambió, para cada aceptación.
VERSIONES_VIGENTES = (
    ("terminos_version", TERMINOS_VERSION, "Los términos y condiciones cambiaron."),
    ("aviso_version", AVISO_DATOS_VERSION, "El aviso de datos cambió."),
    ("reglas_foro_version", REGLAS_FORO_VERSION, "Las reglas del foro cambiaron."),
)


class RegistroForm(forms.ModelForm):
    """Datos del perfil y confirmaciones necesarias para solicitar una cuenta."""

    password1 = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text=password_validators_help_text_html(),
    )
    password2 = forms.CharField(
        label="Repite la contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    acepta_terminos = forms.BooleanField(
        label="He leído y acepto los términos y condiciones de uso.",
        error_messages={
            "required": "Para crear tu cuenta debes aceptar los términos y condiciones.",
        },
    )
    acepta_aviso = forms.BooleanField(
        label="He leído el aviso y acepto el uso de mis datos para este proyecto.",
        error_messages={
            "required": "Para crear tu cuenta debes aceptar el aviso de datos.",
        },
    )
    acepta_reglas_foro = forms.BooleanField(
        label="He leído y acepto las reglas de participación en el foro.",
        error_messages={
            "required": "Para crear tu cuenta debes aceptar las reglas del foro.",
        },
    )
    terminos_version = forms.CharField(widget=forms.HiddenInput)
    aviso_version = forms.CharField(widget=forms.HiddenInput)
    reglas_foro_version = forms.CharField(widget=forms.HiddenInput)

    class Meta:
        model = Usuario
        fields = (
            "username",
            "nombre_completo",
            "fecha_nacimiento",
            "genero",
            "talentos_ancestrales",
        )
        labels = {"username": "Usuario"}
        help_texts = {
            "username": "Hasta 150 caracteres. Letras, números y @ . + - _.",
            "talentos_ancestrales": "Opcional. Puedes describir los conocimientos que deseas compartir.",
        }
        widgets = {
            "username": forms.TextInput(
                attrs={"autocomplete": "username", "autocapitalize": "none", "spellcheck": "false"}
            ),
            "nombre_completo": forms.TextInput(attrs={"autocomplete": "name"}),
            "fecha_nacimiento": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date", "autocomplete": "bday"}
            ),
            "talentos_ancestrales": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo, version, _ in VERSIONES_VIGENTES:
            self.fields[campo].initial = version

    def clean(self):
        datos = super().clean()
        password1 = datos.get("password1")
        password2 = datos.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Las contraseñas no coinciden.")

        # Un formulario abierto antes de un cambio de texto no acepta la versión nueva sin leerla.
        for campo, version, cambio in VERSIONES_VIGENTES:
            if datos.get(campo) not in (None, version):
                self.add_error(
                    None,
                    f"{cambio} Vuelve a cargar la página, revisa el texto y acepta la versión actual.",
                )

        return datos


class InicioSesionForm(forms.Form):
    """Credenciales de acceso; Django comprueba la contraseña en la vista."""

    username = forms.CharField(
        label="Usuario",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "username",
                "autocapitalize": "none",
                "spellcheck": "false",
            }
        ),
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    def clean_username(self):
        # Usa la misma normalización de caracteres que el modelo al registrarse.
        return Usuario.normalize_username(self.cleaned_data["username"])


class PerfilForm(forms.ModelForm):
    """Solo admite los datos personales que el titular puede editar."""

    class Meta:
        model = Usuario
        fields = (
            "nombre_completo",
            "fecha_nacimiento",
            "genero",
            "talentos_ancestrales",
        )
        help_texts = {
            "talentos_ancestrales": "Opcional. Puedes describir los conocimientos que deseas compartir.",
        }
        widgets = {
            "nombre_completo": forms.TextInput(attrs={"autocomplete": "name"}),
            "fecha_nacimiento": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date", "autocomplete": "bday"}
            ),
            "talentos_ancestrales": forms.Textarea(attrs={"rows": 3}),
        }


class AceptacionForm(forms.Form):
    """Casillas para aceptar solo los textos legales que la cuenta tiene pendientes."""

    def __init__(self, *args, pendientes, **kwargs):
        super().__init__(*args, **kwargs)
        self.pendientes = list(pendientes)
        for clave in self.pendientes:
            texto = TEXTOS_LEGALES[clave]
            self.fields[f"acepta_{clave}"] = forms.BooleanField(
                label=f"He leído y acepto: {texto['titulo']} (versión {texto['version']}).",
                error_messages={"required": f"Para continuar debes aceptar: {texto['titulo'].lower()}."},
            )
            self.fields[f"version_{clave}"] = forms.CharField(
                widget=forms.HiddenInput, initial=texto["version"]
            )

    def aceptadas(self) -> dict[str, str]:
        """Versión que la persona vio de cada texto pendiente marcado."""
        return {
            clave: self.cleaned_data[f"version_{clave}"]
            for clave in self.pendientes
            if self.cleaned_data.get(f"acepta_{clave}")
        }
