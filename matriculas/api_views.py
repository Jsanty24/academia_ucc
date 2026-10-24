from rest_framework import mixins, viewsets

from cursos.models import Curso

from .models import Matricula
from .serializers import CursoSerializer, MatriculaSerializer


class CursoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Curso.objects.filter(activo=True)
    serializer_class = CursoSerializer


class MatriculaViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Matricula.objects.select_related("estudiante", "curso")
    serializer_class = MatriculaSerializer
