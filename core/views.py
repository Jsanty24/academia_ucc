from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from matriculas import services


class InicioView(LoginRequiredMixin, TemplateView):
    template_name = "core/inicio.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["resumen"] = services.resumen_general()
        contexto["cursos_top"] = services.cursos_mas_demandados()
        return contexto
