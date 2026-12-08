"""Carga datos de ejemplo para la demostración: cursos, estudiantes, matrículas y notas."""
import random
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from cursos.models import Curso
from estudiantes.models import Estudiante
from matriculas import services
from matriculas.models import Matricula

CURSOS = [
    ("ING-A1", "Inglés básico A1", 3, 20),
    ("ING-A2", "Inglés básico A2", 3, 20),
    ("ING-B1", "Inglés intermedio B1", 4, 18),
    ("ING-B2", "Inglés intermedio alto B2", 4, 15),
    ("CONV-01", "Club de conversación", 2, 12),
    ("KIDS-01", "Inglés para niños", 2, 15),
    ("IELTS-01", "Preparación IELTS", 4, 10),
    ("FRA-A1", "Francés básico A1", 3, 15),
]

NOMBRES = [
    "Valentina", "Santiago", "Mariana", "Sebastián", "Isabella", "Mateo", "Sofía", "Samuel",
    "Daniela", "Alejandro", "Gabriela", "Nicolás", "Camila", "Andrés", "Laura", "Juan Pablo",
    "Natalia", "David", "Paula", "Felipe", "Sara", "Tomás", "Luciana", "Emmanuel",
    "Juliana", "Miguel Ángel", "Ana María", "Carlos", "Manuela", "Esteban",
]
APELLIDOS = [
    "Pérez Díaz", "Gómez Hoyos", "Martínez Petro", "Rodríguez Doria", "López Montes",
    "Hernández Ruiz", "García Negrete", "Díaz Pastrana", "Romero Lora", "Castro Espitia",
    "Vergara Salgado", "Ortiz Cogollo", "Ramos Galeano", "Suárez Tirado", "Arrieta Polo",
]


class Command(BaseCommand):
    help = "Crea el usuario demo y datos de ejemplo si la base está vacía."

    def handle(self, *args, **opciones):
        Usuario = get_user_model()
        demo, creado = Usuario.objects.get_or_create(
            username="demo", defaults={"first_name": "Usuario", "last_name": "Demo"}
        )
        if creado:
            demo.set_unusable_password()  # solo se entra con el botón de demostración
            demo.save()

        if Curso.objects.exists():
            self.stdout.write("Ya hay datos; no se carga nada.")
            return

        azar = random.Random(24)
        cursos = [
            Curso.objects.create(codigo=c, nombre=n, creditos=cr, cupo_maximo=cupo)
            for c, n, cr, cupo in CURSOS
        ]
        Curso.objects.create(codigo="ALE-A1", nombre="Alemán básico A1", creditos=3,
                             cupo_maximo=10, activo=False)

        estudiantes = []
        for i, nombre in enumerate(NOMBRES, start=1):
            apellido = APELLIDOS[i % len(APELLIDOS)]
            usuario_correo = nombre.split()[0].lower().translate(str.maketrans("áéíóú", "aeiou"))
            estudiantes.append(Estudiante.objects.create(
                codigo=f"EST-{i:04d}",
                nombres=nombre,
                apellidos=apellido,
                correo=f"{usuario_correo}.{i}@ejemplo.com",
                fecha_ingreso=date(2026, 1, 15) + timedelta(days=azar.randint(0, 300)),
                activo=i % 11 != 0,
            ))

        pesos = [6, 5, 4, 2, 3, 3, 1, 2]
        for est in estudiantes:
            if not est.activo:
                continue
            for curso in set(azar.choices(cursos, weights=pesos, k=azar.randint(1, 2))):
                try:
                    matricula = services.matricular(est, curso)
                except services.ReglaDeNegocioError:
                    continue
                suerte = azar.random()
                if suerte < 0.45:
                    services.registrar_nota(matricula, Decimal(azar.randint(28, 50)) / 10)
                elif suerte > 0.93:
                    services.retirar(matricula)

        self.stdout.write(self.style.SUCCESS(
            f"Demo lista: {Curso.objects.count()} cursos, {Estudiante.objects.count()} "
            f"estudiantes, {Matricula.objects.count()} matrículas."
        ))
