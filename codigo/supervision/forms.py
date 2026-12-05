"""Formularios de revisión (validar o rechazar) del módulo de supervisión MSP."""

from django import forms

from comunidades.models import Huerto

DECISIONES_MSP = (
    (Huerto.EstadoValidacion.VALIDADO, "Validar"),
    (Huerto.EstadoValidacion.RECHAZADO, "Rechazar"),
)


class RevisionHuertoForm(forms.Form):
    """Confirma la decisión del MSP con motivo opcional al validar y obligatorio al rechazar."""

    decision = forms.ChoiceField(choices=DECISIONES_MSP, widget=forms.HiddenInput)
    configuracion_vista = forms.CharField(widget=forms.HiddenInput)
    motivo = forms.CharField(
        label="Motivo u observación",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        decision = (
            self.data.get("decision")
            if self.is_bound
            else self.initial.get("decision")
        )
        if decision == Huerto.EstadoValidacion.RECHAZADO:
            self.fields["motivo"].required = True
            self.fields["motivo"].label = "Motivo del rechazo"
            self.fields["motivo"].help_text = (
                "Explica qué debe corregir el responsable para volver a solicitar validación."
            )
        else:
            self.fields["motivo"].label = "Observación"
            self.fields["motivo"].help_text = (
                "Opcional: puedes dejar una breve observación para la comunidad."
            )

    def clean_motivo(self):
        return (self.cleaned_data.get("motivo") or "").strip()

    def clean(self):
        datos = super().clean()
        decision = datos.get("decision")
        motivo = (datos.get("motivo") or "").strip()
        if decision == Huerto.EstadoValidacion.RECHAZADO and not motivo:
            self.add_error("motivo", "Explica el motivo del rechazo.")
        return datos
