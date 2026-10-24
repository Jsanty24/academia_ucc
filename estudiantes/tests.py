from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Estudiante


class AccesoTests(TestCase):
    def test_lista_requiere_sesion(self):
        respuesta = self.client.get(reverse("estudiantes:lista"))
        self.assertRedirects(respuesta, "/login/?next=/estudiantes/")

    def test_usuario_autenticado_ve_la_lista(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.client.force_login(usuario)
        respuesta = self.client.get(reverse("estudiantes:lista"))
        self.assertEqual(respuesta.status_code, 200)


class EstudianteVistasTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.client.force_login(usuario)

    def test_crear_estudiante_guarda_codigo_en_mayusculas(self):
        datos = {
            "codigo": " e100 ",
            "nombres": "Luis",
            "apellidos": "Gómez",
            "correo": "luis@ucc.edu.co",
            "fecha_ingreso": "2026-01-20",
            "activo": "on",
        }
        respuesta = self.client.post(reverse("estudiantes:crear"), datos)
        self.assertRedirects(respuesta, reverse("estudiantes:lista"))
        estudiante = Estudiante.objects.get(correo="luis@ucc.edu.co")
        self.assertEqual(estudiante.codigo, "E100")
        self.assertEqual(estudiante.fecha_ingreso, date(2026, 1, 20))

    def test_codigo_duplicado_muestra_error_en_formulario(self):
        Estudiante.objects.create(
            codigo="E100", nombres="A", apellidos="B",
            correo="a@ucc.edu.co", fecha_ingreso=date(2026, 1, 20),
        )
        datos = {
            "codigo": "e100", "nombres": "C", "apellidos": "D",
            "correo": "c@ucc.edu.co", "fecha_ingreso": "2026-01-20",
        }
        respuesta = self.client.post(reverse("estudiantes:crear"), datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Estudiante.objects.count(), 1)
