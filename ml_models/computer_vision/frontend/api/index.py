import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from django.core.wsgi import get_wsgi_application

_django_app = get_wsgi_application()

PREFIJO = "/api/index"


def app(environ, start_response):
    # Si Vercel entrega la ruta como /api/index/..., la devolvemos a la ruta real
    for clave in ("PATH_INFO", "REQUEST_URI", "RAW_URI"):
        valor = environ.get(clave)
        if valor and valor.startswith(PREFIJO):
            valor = valor[len(PREFIJO):] or "/"
            environ[clave] = valor
    return _django_app(environ, start_response)
