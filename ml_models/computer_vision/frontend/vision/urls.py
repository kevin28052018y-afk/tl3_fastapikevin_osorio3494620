
from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('vision/', views.vision_artificial, name='vision'),
    path(
        'detect/',
        views.detectar_rostros,
        name='detect_faces'
    ),
]
