from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("estudiantes/", include("estudiantes.urls")),
    path("cursos/", include("cursos.urls")),
    path("matriculas/", include("matriculas.urls")),
    path("api/", include("matriculas.api_urls")),
    path("", include("core.urls")),
]
