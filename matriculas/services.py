"""Reglas de negocio de matrículas. Las vistas y la API solo delegan aquí."""
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Count, Q

from cursos.models import Curso
from estudiantes.models import Estudiante

from .models import Matricula

NOTA_MINIMA = Decimal("0.0")
NOTA_MAXIMA = Decimal("5.0")


class ReglaDeNegocioError(Exception):
    """Se lanza cuando una operación viola una regla de negocio."""


def cupos_ocupados(curso: Curso) -> int:
    return curso.matriculas.filter(estado=Matricula.Estado.ACTIVA).count()


def cupos_disponibles(curso: Curso) -> int:
    return curso.cupo_maximo - cupos_ocupados(curso)


@transaction.atomic
def matricular(estudiante: Estudiante, curso: Curso) -> Matricula:
    """Matricula a un estudiante en un curso aplicando las reglas de negocio."""
    if not estudiante.activo:
        raise ReglaDeNegocioError("El estudiante está inactivo.")
    if not curso.activo:
        raise ReglaDeNegocioError("El curso no está disponible para matrícula.")

    # Bloquea la fila del curso: evita que dos matrículas simultáneas superen el cupo
    curso = Curso.objects.select_for_update().get(pk=curso.pk)

    existente = Matricula.objects.filter(estudiante=estudiante, curso=curso).first()
    if existente and existente.esta_activa:
        raise ReglaDeNegocioError("El estudiante ya está matriculado en este curso.")
    if cupos_disponibles(curso) <= 0:
        raise ReglaDeNegocioError("El curso no tiene cupos disponibles.")

    if existente:  # estaba retirado: se reactiva en lugar de duplicar
        existente.estado = Matricula.Estado.ACTIVA
        existente.save(update_fields=["estado"])
        return existente
    return Matricula.objects.create(estudiante=estudiante, curso=curso)


def retirar(matricula: Matricula) -> Matricula:
    """Retira una matrícula activa; si ya estaba retirada, lanza error."""
    if not matricula.esta_activa:
        raise ReglaDeNegocioError("La matrícula ya está retirada.")
    matricula.estado = Matricula.Estado.RETIRADA
    matricula.save(update_fields=["estado"])
    return matricula


def registrar_nota(matricula: Matricula, nota) -> Matricula:
    """Califica una matrícula activa con una nota entre 0.0 y 5.0."""
    if not matricula.esta_activa:
        raise ReglaDeNegocioError("Solo se puede calificar una matrícula activa.")
    try:
        nota = Decimal(str(nota))
    except (InvalidOperation, ValueError):
        raise ReglaDeNegocioError("La nota no es un número válido.")
    if not (NOTA_MINIMA <= nota <= NOTA_MAXIMA):
        raise ReglaDeNegocioError("La nota debe estar entre 0.0 y 5.0.")
    matricula.nota = nota
    matricula.save(update_fields=["nota"])
    return matricula


def resumen_general() -> dict:
    """Totales que se muestran en el panel de inicio."""
    return {
        "estudiantes": Estudiante.objects.filter(activo=True).count(),
        "cursos": Curso.objects.filter(activo=True).count(),
        "matriculas": Matricula.objects.filter(estado=Matricula.Estado.ACTIVA).count(),
    }


def cursos_mas_demandados(limite: int = 5):
    """Cursos activos con más matrículas activas, en una sola consulta."""
    return (
        Curso.objects.filter(activo=True)
        .annotate(
            total_matriculados=Count(
                "matriculas", filter=Q(matriculas__estado=Matricula.Estado.ACTIVA)
            )
        )
        .order_by("-total_matriculados", "codigo")[:limite]
    )
