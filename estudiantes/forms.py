from django import forms

from core.forms import BootstrapFormMixin

from .models import Estudiante


class EstudianteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Estudiante
        fields = ["codigo", "nombres", "apellidos", "correo", "fecha_ingreso", "activo"]
        widgets = {
            "fecha_ingreso": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def clean_codigo(self):
        """Normaliza el código: sin espacios y en mayúsculas."""
        return self.cleaned_data["codigo"].strip().upper()
