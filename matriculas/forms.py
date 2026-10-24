from django import forms

from core.forms import BootstrapFormMixin
from cursos.models import Curso
from estudiantes.models import Estudiante


class MatriculaForm(BootstrapFormMixin, forms.Form):
    estudiante = forms.ModelChoiceField(queryset=Estudiante.objects.filter(activo=True))
    curso = forms.ModelChoiceField(queryset=Curso.objects.filter(activo=True))


class NotaForm(BootstrapFormMixin, forms.Form):
    nota = forms.DecimalField(min_value=0, max_value=5, decimal_places=1, max_digits=2)
