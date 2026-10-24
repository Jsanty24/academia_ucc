from django import forms

from core.forms import BootstrapFormMixin

from .models import Curso


class CursoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Curso
        fields = ["codigo", "nombre", "creditos", "cupo_maximo", "activo"]

    def clean_codigo(self):
        """Normaliza el código: sin espacios y en mayúsculas."""
        return self.cleaned_data["codigo"].strip().upper()
