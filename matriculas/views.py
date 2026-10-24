from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import FormView, ListView

from . import services
from .forms import MatriculaForm, NotaForm
from .models import Matricula


class MatriculaListView(LoginRequiredMixin, ListView):
    model = Matricula
    paginate_by = 10

    def get_queryset(self):
        # select_related: 1 consulta con JOIN en lugar de 1 + N consultas (problema N+1)
        return super().get_queryset().select_related("estudiante", "curso")


class MatricularView(LoginRequiredMixin, FormView):
    template_name = "matriculas/matricula_form.html"
    form_class = MatriculaForm
    success_url = reverse_lazy("matriculas:lista")

    def form_valid(self, form):
        try:
            services.matricular(form.cleaned_data["estudiante"], form.cleaned_data["curso"])
        except services.ReglaDeNegocioError as error:
            form.add_error(None, str(error))
            return self.form_invalid(form)
        messages.success(self.request, "Matrícula registrada correctamente.")
        return super().form_valid(form)


class RetirarMatriculaView(LoginRequiredMixin, View):
    """Solo acepta POST: una acción que modifica datos nunca debe ser un GET."""

    def post(self, request, pk):
        matricula = get_object_or_404(Matricula, pk=pk)
        try:
            services.retirar(matricula)
            messages.success(request, "Matrícula retirada.")
        except services.ReglaDeNegocioError as error:
            messages.error(request, str(error))
        return redirect("matriculas:lista")


class RegistrarNotaView(LoginRequiredMixin, FormView):
    template_name = "matriculas/matricula_nota.html"
    form_class = NotaForm
    success_url = reverse_lazy("matriculas:lista")

    def get_matricula(self):
        return get_object_or_404(
            Matricula.objects.select_related("estudiante", "curso"), pk=self.kwargs["pk"]
        )

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["matricula"] = self.get_matricula()
        return contexto

    def form_valid(self, form):
        try:
            services.registrar_nota(self.get_matricula(), form.cleaned_data["nota"])
        except services.ReglaDeNegocioError as error:
            form.add_error(None, str(error))
            return self.form_invalid(form)
        messages.success(self.request, "Nota registrada correctamente.")
        return super().form_valid(form)
