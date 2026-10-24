# AcademiaUCC

Sistema web de gestión académica (estudiantes, cursos y matrículas) con Django 5.2,
Bootstrap 5 y una API REST con Django REST Framework.

## Qué hace
- Inicio de sesión y panel con indicadores (totales y cursos más demandados).
- CRUD de estudiantes y cursos con validación, búsqueda y paginación.
- Matrículas con reglas de negocio (cupos, duplicados, estudiante/curso activos),
  retiro y registro de notas.
- API REST: `/api/cursos/` y `/api/matriculas/`.

## Instalación
```bash
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
cp .env.example .env             # y reemplaza SECRET_KEY (ver instrucciones dentro)
python manage.py makemigrations estudiantes cursos matriculas
python manage.py migrate
python manage.py createsuperuser
```

## Ejecución
```bash
python manage.py runserver       # http://127.0.0.1:8000
python manage.py test            # pruebas automatizadas
```

## Arquitectura
Monolito modular en capas: `templates/` (presentación) → `urls/views/forms`
(controladores) → `matriculas/services.py` (reglas de negocio) → `models.py` (datos).
La API reutiliza los servicios, de modo que las reglas no se duplican.
