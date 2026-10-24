from django.core.validators import MinValueValidator
from django.db import models


class Curso(models.Model):
    codigo = models.CharField("código", max_length=10, unique=True)
    nombre = models.CharField(max_length=120)
    creditos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    cupo_maximo = models.PositiveSmallIntegerField(
        "cupo máximo", default=30, validators=[MinValueValidator(1)]
    )
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["codigo"]
        verbose_name = "curso"
        verbose_name_plural = "cursos"

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
