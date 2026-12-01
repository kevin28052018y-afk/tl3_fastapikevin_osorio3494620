
from django.shortcuts import render
from django.http import JsonResponse
from django.conf import settings
from pathlib import Path

import cv2
import numpy as np

detector = None


def inicio(request):
    return render(request, 'vision/inicio.html')


def vision_artificial(request):
    return render(request, 'vision/vision.html')


def detectar_rostros(request):
    global detector

    print("\n========== DETECCION DE ROSTROS ==========")

    if request.method != 'POST':
        print("ERROR: La solicitud no es POST")
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    if 'frame' not in request.FILES:
        print("ERROR: No se recibió el fotograma")
        return JsonResponse({'error': 'No se recibió imagen'}, status=400)

    print("1. Imagen recibida correctamente")

    try:
        if detector is None:

            ruta = settings.BASE_DIR / 'haarcascade_frontalface_default.xml'

            print("2. Ruta del clasificador:", ruta)
            print("3. Existe el archivo:", ruta.exists())

            detector = cv2.CascadeClassifier(str(ruta))

            if detector.empty():
                detector = None
                print("ERROR: No se pudo cargar el clasificador")

                return JsonResponse(
                    {'error': 'Clasificador no encontrado o inválido'},
                    status=500
                )

            print("4. Clasificador cargado correctamente")

        archivo = request.FILES['frame']

        datos = np.frombuffer(archivo.read(), np.uint8)

        imagen = cv2.imdecode(datos, cv2.IMREAD_COLOR)

        if imagen is None:
            print("ERROR: Imagen inválida")
            return JsonResponse({'error': 'Imagen inválida'}, status=400)

        alto, ancho = imagen.shape[:2]

        print("5. Imagen procesada:", ancho, "x", alto)

        gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
        gris = cv2.equalizeHist(gris)

        rostros_detectados = detector.detectMultiScale(
    gris,
    scaleFactor=1.1,
    minNeighbors=6,
    minSize=(80, 80)
)

        print("6. Rostros encontrados:", len(rostros_detectados))

        rostros = []

        for (x, y, w, h) in rostros_detectados:
            rostros.append({
                'x': int(x),
                'y': int(y),
                'width': int(w),
                'height': int(h)
            })

        print("========== FIN DETECCION ==========\n")

        return JsonResponse({
            'total': len(rostros),
            'rostros': rostros
        })

    except Exception as error:
        detector = None

        print("ERROR GENERAL:", str(error))

        return JsonResponse(
            {'error': str(error)},
            status=500
        )
