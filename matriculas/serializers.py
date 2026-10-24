from rest_framework import serializers

from cursos.models import Curso

from . import services
from .models import Matricula


class CursoSerializer(serializers.ModelSerializer):
    cupos_disponibles = serializers.SerializerMethodField()

    class Meta:
        model = Curso
        fields = ["id", "codigo", "nombre", "creditos", "cupo_maximo", "cupos_disponibles"]

    def get_cupos_disponibles(self, curso):
        return services.cupos_disponibles(curso)


class MatriculaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Matricula
        fields = ["id", "estudiante", "curso", "fecha", "estado", "nota"]
        read_only_fields = ["id", "fecha", "estado", "nota"]
        validators = []  # las reglas (duplicados, cupo) las aplica el servicio

    def create(self, validated_data):
        try:
            return services.matricular(validated_data["estudiante"], validated_data["curso"])
        except services.ReglaDeNegocioError as error:
            raise serializers.ValidationError(str(error))
