from django.contrib import admin

from .models import Matricula


@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ("estudiante", "curso", "estado", "nota", "fecha")
    list_filter = ("estado", "curso")
    list_select_related = ("estudiante", "curso")
    readonly_fields = ("fecha",)
