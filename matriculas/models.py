from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Matricula(models.Model):
    class Estado(models.TextChoices):
        ACTIVA = "ACT", "Activa"
        RETIRADA = "RET", "Retirada"

    estudiante = models.ForeignKey(
        "estudiantes.Estudiante", on_delete=models.PROTECT, related_name="matriculas"
    )
    curso = models.ForeignKey(
        "cursos.Curso", on_delete=models.PROTECT, related_name="matriculas"
    )
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=3, choices=Estado.choices, default=Estado.ACTIVA)
    nota = models.DecimalField(
        max_digits=2, decimal_places=1, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0.0")), MaxValueValidator(Decimal("5.0"))],
    )

    class Meta:
        ordering = ["-fecha"]
        constraints = [
            models.UniqueConstraint(
                fields=["estudiante", "curso"], name="matricula_unica_por_curso"
            ),
            models.CheckConstraint(
                condition=models.Q(nota__isnull=True) | models.Q(nota__gte=0, nota__lte=5),
                name="nota_entre_0_y_5",
            ),
        ]

    def __str__(self):
        return f"{self.estudiante} en {self.curso}"

    @property
    def esta_activa(self):
        return self.estado == self.Estado.ACTIVA
