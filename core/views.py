from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import redirect
from django.views import View
from django.views.generic import TemplateView

from matriculas import services


class InicioView(LoginRequiredMixin, TemplateView):
    template_name = "core/inicio.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["resumen"] = services.resumen_general()
        contexto["cursos_top"] = services.cursos_mas_demandados()
        return contexto


class EntrarDemoView(View):
    """Inicia sesión con el usuario de demostración, solo si MODO_DEMO está activo."""

    def post(self, request):
        if not settings.MODO_DEMO:
            raise Http404
        usuario = get_user_model().objects.get(username="demo")
        login(request, usuario, backend="django.contrib.auth.backends.ModelBackend")
        return redirect("core:inicio")
