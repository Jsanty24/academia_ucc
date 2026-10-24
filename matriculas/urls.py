from django.urls import path

from . import views

app_name = "matriculas"

urlpatterns = [
    path("", views.MatriculaListView.as_view(), name="lista"),
    path("nueva/", views.MatricularView.as_view(), name="nueva"),
    path("<int:pk>/retirar/", views.RetirarMatriculaView.as_view(), name="retirar"),
    path("<int:pk>/nota/", views.RegistrarNotaView.as_view(), name="nota"),
]
