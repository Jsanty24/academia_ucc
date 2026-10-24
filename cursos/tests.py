from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Curso


class CursoVistasTests(TestCase):
    def test_lista_requiere_sesion(self):
        respuesta = self.client.get(reverse("cursos:lista"))
        self.assertRedirects(respuesta, "/login/?next=/cursos/")

    def test_crear_curso(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.client.force_login(usuario)
        datos = {"codigo": "bd101", "nombre": "Bases de Datos", "creditos": 3,
                 "cupo_maximo": 25, "activo": "on"}
        self.client.post(reverse("cursos:crear"), datos)
        self.assertEqual(Curso.objects.get().codigo, "BD101")

    def test_creditos_minimo_uno(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.client.force_login(usuario)
        datos = {"codigo": "X1", "nombre": "X", "creditos": 0, "cupo_maximo": 10}
        self.client.post(reverse("cursos:crear"), datos)
        self.assertEqual(Curso.objects.count(), 0)
