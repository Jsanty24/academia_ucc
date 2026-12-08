"""Punto de entrada WSGI. En Vercel crea la base de demostración al arrancar."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

if os.environ.get("VERCEL"):
    # El disco de Vercel es de solo lectura, salvo /tmp: la base vive allí y se
    # reinicia con los datos de ejemplo cada vez que la función arranca en frío.
    os.environ.setdefault("RUTA_BD", "/tmp/academia.sqlite3")

application = get_wsgi_application()

if os.environ.get("VERCEL"):
    from django.core.management import call_command

    call_command("migrate", interactive=False, verbosity=0)
    call_command("cargar_demo", verbosity=0)

app = application  # nombre que busca el runtime de Python de Vercel
