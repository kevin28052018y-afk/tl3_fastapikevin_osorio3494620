from django.conf import settings
from django.shortcuts import render


def calculadora(request):
    return render(request, "app_prediccion/calculadora.html", {"api_url": settings.API_URL})
