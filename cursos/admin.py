from django.contrib import admin

from .models import Curso


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "creditos", "cupo_maximo", "activo")
    list_filter = ("activo",)
    search_fields = ("codigo", "nombre")
