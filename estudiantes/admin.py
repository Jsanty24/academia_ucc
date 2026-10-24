from django.contrib import admin

from .models import Estudiante


@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ("codigo", "apellidos", "nombres", "correo", "activo")
    list_filter = ("activo",)
    search_fields = ("codigo", "nombres", "apellidos", "correo")
