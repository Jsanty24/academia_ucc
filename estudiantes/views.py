from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from core.mixins import BorradoProtegidoMixin

from .forms import EstudianteForm
from .models import Estudiante


class EstudianteListView(LoginRequiredMixin, ListView):
    model = Estudiante
    paginate_by = 10

    def get_queryset(self):
        consulta = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            consulta = consulta.filter(
                Q(codigo__icontains=q) | Q(nombres__icontains=q) | Q(apellidos__icontains=q)
            )
        return consulta

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["q"] = self.request.GET.get("q", "").strip()
        return contexto


class EstudianteCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Estudiante
    form_class = EstudianteForm
    success_url = reverse_lazy("estudiantes:lista")
    success_message = "Estudiante creado correctamente."


class EstudianteUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Estudiante
    form_class = EstudianteForm
    success_url = reverse_lazy("estudiantes:lista")
    success_message = "Estudiante actualizado correctamente."


class EstudianteDeleteView(LoginRequiredMixin, BorradoProtegidoMixin, DeleteView):
    model = Estudiante
    success_url = reverse_lazy("estudiantes:lista")
    mensaje_exito = "Estudiante eliminado."
    mensaje_protegido = "No se puede eliminar: el estudiante tiene matrículas."
