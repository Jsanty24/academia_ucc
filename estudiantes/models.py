from django.db import models


class Estudiante(models.Model):
    codigo = models.CharField("código", max_length=15, unique=True)
    nombres = models.CharField(max_length=80)
    apellidos = models.CharField(max_length=80)
    correo = models.EmailField(unique=True)
    fecha_ingreso = models.DateField("fecha de ingreso")
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["apellidos", "nombres"]
        verbose_name = "estudiante"
        verbose_name_plural = "estudiantes"

    def __str__(self):
        return f"{self.apellidos} {self.nombres} ({self.codigo})"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"
