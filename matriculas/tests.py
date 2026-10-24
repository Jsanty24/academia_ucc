from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from cursos.models import Curso
from estudiantes.models import Estudiante

from . import services
from .models import Matricula


def crear_estudiante(codigo="E001"):
    return Estudiante.objects.create(
        codigo=codigo, nombres="Ana", apellidos="Pérez",
        correo=f"{codigo.lower()}@ucc.edu.co", fecha_ingreso=date(2026, 1, 20),
    )


class MatricularTests(TestCase):
    def setUp(self):
        self.estudiante = crear_estudiante()
        self.curso = Curso.objects.create(
            codigo="BD101", nombre="Bases de Datos", creditos=3, cupo_maximo=1
        )

    def test_matricula_exitosa(self):
        matricula = services.matricular(self.estudiante, self.curso)
        self.assertEqual(matricula.estado, Matricula.Estado.ACTIVA)

    def test_no_permite_matricula_duplicada(self):
        services.matricular(self.estudiante, self.curso)
        with self.assertRaises(services.ReglaDeNegocioError):
            services.matricular(self.estudiante, self.curso)

    def test_no_permite_superar_el_cupo(self):
        services.matricular(self.estudiante, self.curso)
        otro = crear_estudiante("E002")
        with self.assertRaises(services.ReglaDeNegocioError):
            services.matricular(otro, self.curso)

    def test_retirar_libera_el_cupo(self):
        matricula = services.matricular(self.estudiante, self.curso)
        services.retirar(matricula)
        otro = crear_estudiante("E002")
        nueva = services.matricular(otro, self.curso)
        self.assertEqual(nueva.estado, Matricula.Estado.ACTIVA)

    def test_retirar_dos_veces_falla(self):
        matricula = services.matricular(self.estudiante, self.curso)
        services.retirar(matricula)
        with self.assertRaises(services.ReglaDeNegocioError):
            services.retirar(matricula)

    def test_no_matricula_estudiante_inactivo(self):
        self.estudiante.activo = False
        self.estudiante.save()
        with self.assertRaises(services.ReglaDeNegocioError):
            services.matricular(self.estudiante, self.curso)

    def test_no_matricula_en_curso_inactivo(self):
        self.curso.activo = False
        self.curso.save()
        with self.assertRaises(services.ReglaDeNegocioError):
            services.matricular(self.estudiante, self.curso)

    def test_no_acepta_nota_fuera_de_rango(self):
        matricula = services.matricular(self.estudiante, self.curso)
        with self.assertRaises(services.ReglaDeNegocioError):
            services.registrar_nota(matricula, Decimal("5.5"))

    def test_acepta_nota_valida(self):
        matricula = services.matricular(self.estudiante, self.curso)
        services.registrar_nota(matricula, Decimal("4.5"))
        matricula.refresh_from_db()
        self.assertEqual(matricula.nota, Decimal("4.5"))

    def test_no_califica_matricula_retirada(self):
        matricula = services.matricular(self.estudiante, self.curso)
        services.retirar(matricula)
        with self.assertRaises(services.ReglaDeNegocioError):
            services.registrar_nota(matricula, Decimal("3.0"))

    def test_rematricula_reactiva_la_existente(self):
        matricula = services.matricular(self.estudiante, self.curso)
        services.retirar(matricula)
        reactivada = services.matricular(self.estudiante, self.curso)
        self.assertEqual(reactivada.pk, matricula.pk)
        self.assertEqual(Matricula.objects.count(), 1)
        self.assertTrue(reactivada.esta_activa)


class DashboardServiciosTests(TestCase):
    def test_cursos_mas_demandados_ordena_de_mayor_a_menor(self):
        c1 = Curso.objects.create(codigo="A1", nombre="Uno", creditos=2, cupo_maximo=5)
        c2 = Curso.objects.create(codigo="B1", nombre="Dos", creditos=2, cupo_maximo=5)
        services.matricular(crear_estudiante("E001"), c2)
        services.matricular(crear_estudiante("E002"), c2)
        services.matricular(crear_estudiante("E003"), c1)
        with self.assertNumQueries(1):
            top = list(services.cursos_mas_demandados())
        self.assertEqual([c.codigo for c in top], ["B1", "A1"])
        self.assertEqual(top[0].total_matriculados, 2)

    def test_resumen_general(self):
        curso = Curso.objects.create(codigo="A1", nombre="Uno", creditos=2)
        services.matricular(crear_estudiante(), curso)
        self.assertEqual(
            services.resumen_general(), {"estudiantes": 1, "cursos": 1, "matriculas": 1}
        )


class MatriculaVistasTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.client.force_login(usuario)
        self.estudiante = crear_estudiante()
        self.curso = Curso.objects.create(codigo="BD101", nombre="BD", creditos=3, cupo_maximo=1)

    def test_matricular_desde_la_vista(self):
        respuesta = self.client.post(
            reverse("matriculas:nueva"),
            {"estudiante": self.estudiante.pk, "curso": self.curso.pk},
        )
        self.assertRedirects(respuesta, reverse("matriculas:lista"))
        self.assertEqual(Matricula.objects.count(), 1)

    def test_matricula_duplicada_muestra_error_de_negocio(self):
        services.matricular(self.estudiante, self.curso)
        respuesta = self.client.post(
            reverse("matriculas:nueva"),
            {"estudiante": self.estudiante.pk, "curso": self.curso.pk},
        )
        self.assertContains(respuesta, "ya está matriculado")

    def test_retirar_solo_acepta_post(self):
        matricula = services.matricular(self.estudiante, self.curso)
        self.assertEqual(
            self.client.get(reverse("matriculas:retirar", args=[matricula.pk])).status_code, 405
        )
        self.client.post(reverse("matriculas:retirar", args=[matricula.pk]))
        matricula.refresh_from_db()
        self.assertFalse(matricula.esta_activa)

    def test_calificar_y_rechazar_nota_invalida(self):
        matricula = services.matricular(self.estudiante, self.curso)
        url = reverse("matriculas:nota", args=[matricula.pk])
        self.client.post(url, {"nota": "5.5"})
        matricula.refresh_from_db()
        self.assertIsNone(matricula.nota)
        self.client.post(url, {"nota": "4.5"})
        matricula.refresh_from_db()
        self.assertEqual(matricula.nota, Decimal("4.5"))

    def test_estudiante_con_matriculas_no_se_elimina(self):
        services.matricular(self.estudiante, self.curso)
        self.client.post(reverse("estudiantes:eliminar", args=[self.estudiante.pk]))
        self.assertTrue(Estudiante.objects.filter(pk=self.estudiante.pk).exists())


class ApiTests(TestCase):
    def setUp(self):
        self.estudiante = crear_estudiante()
        self.curso = Curso.objects.create(codigo="BD101", nombre="BD", creditos=3, cupo_maximo=1)
        self.api = APIClient()

    def test_api_requiere_autenticacion(self):
        self.assertIn(self.api.get("/api/cursos/").status_code, (401, 403))

    def test_api_crea_y_rechaza_duplicado(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.api.force_authenticate(usuario)
        datos = {"estudiante": self.estudiante.pk, "curso": self.curso.pk}
        self.assertEqual(self.api.post("/api/matriculas/", datos, format="json").status_code, 201)
        self.assertEqual(self.api.post("/api/matriculas/", datos, format="json").status_code, 400)

    def test_api_cursos_incluye_cupos_disponibles(self):
        usuario = get_user_model().objects.create_user("docente", password="clave-segura-123")
        self.api.force_authenticate(usuario)
        respuesta = self.api.get("/api/cursos/")
        self.assertEqual(respuesta.json()["results"][0]["cupos_disponibles"], 1)
