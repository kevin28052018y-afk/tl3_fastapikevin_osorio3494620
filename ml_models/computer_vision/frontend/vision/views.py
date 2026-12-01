from django.shortcuts import render
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
import cv2
import numpy as np

detector = None


def inicio(request):
    return render(request, 'vision/inicio.html')


def vision_artificial(request):
    return render(request, 'vision/vision.html')


@csrf_exempt
def detectar_rostros(request):
    global detector

    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    if 'frame' not in request.FILES:
        return JsonResponse({'error': 'No se recibió imagen'}, status=400)

    try:
        if detector is None:
            ruta = settings.BASE_DIR / 'haarcascade_frontalface_default.xml'
            if not ruta.exists():
                ruta = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'

            detector = cv2.CascadeClassifier(str(ruta))

            if detector.empty():
                detector = None
                return JsonResponse(
                    {'error': 'Clasificador no encontrado o inválido'},
                    status=500
                )

        archivo = request.FILES['frame']
        datos = np.frombuffer(archivo.read(), np.uint8)
        imagen = cv2.imdecode(datos, cv2.IMREAD_COLOR)

        if imagen is None:
            return JsonResponse({'error': 'Imagen inválida'}, status=400)

        gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
        gris = cv2.equalizeHist(gris)

        rostros_detectados = detector.detectMultiScale(
            gris,
            scaleFactor=1.1,
            minNeighbors=6,
            minSize=(80, 80)
        )

        rostros = [
            {
                'x': int(x),
                'y': int(y),
                'width': int(w),
                'height': int(h)
            }
            for (x, y, w, h) in rostros_detectados
        ]

        return JsonResponse({
            'total': len(rostros),
            'rostros': rostros
        })

    except Exception as error:
        detector = None
        return JsonResponse({'error': str(error)}, status=500)

