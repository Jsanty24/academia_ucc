from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api_views import CursoViewSet, MatriculaViewSet

router = DefaultRouter()
router.register("cursos", CursoViewSet, basename="api-curso")
router.register("matriculas", MatriculaViewSet, basename="api-matricula")

urlpatterns = [path("", include(router.urls))]
