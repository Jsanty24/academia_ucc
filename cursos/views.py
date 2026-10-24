from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from core.mixins import BorradoProtegidoMixin

from .forms import CursoForm
from .models import Curso


class CursoListView(LoginRequiredMixin, ListView):
    model = Curso
    paginate_by = 10

    def get_queryset(self):
        consulta = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            consulta = consulta.filter(Q(codigo__icontains=q) | Q(nombre__icontains=q))
        return consulta

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["q"] = self.request.GET.get("q", "").strip()
        return contexto


class CursoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Curso
    form_class = CursoForm
    success_url = reverse_lazy("cursos:lista")
    success_message = "Curso creado correctamente."


class CursoUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Curso
    form_class = CursoForm
    success_url = reverse_lazy("cursos:lista")
    success_message = "Curso actualizado correctamente."


class CursoDeleteView(LoginRequiredMixin, BorradoProtegidoMixin, DeleteView):
    model = Curso
    success_url = reverse_lazy("cursos:lista")
    mensaje_exito = "Curso eliminado."
    mensaje_protegido = "No se puede eliminar: el curso tiene matrículas."
