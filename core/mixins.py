from django.contrib import messages
from django.db.models import ProtectedError
from django.http import HttpResponseRedirect


class BorradoProtegidoMixin:
    """Evita el error 500 al borrar un registro referenciado por otro (PROTECT)."""

    mensaje_exito = "Registro eliminado."
    mensaje_protegido = "No se puede eliminar: tiene registros asociados."

    def form_valid(self, form):
        try:
            respuesta = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, self.mensaje_protegido)
            return HttpResponseRedirect(self.get_success_url())
        messages.success(self.request, self.mensaje_exito)
        return respuesta
