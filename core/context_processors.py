from django.conf import settings


def academia(request):
    return {"NOMBRE_ACADEMIA": settings.NOMBRE_ACADEMIA, "MODO_DEMO": settings.MODO_DEMO}
