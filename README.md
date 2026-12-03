# ML Models: proyectos de Machine Learning

Colección de cuatro proyectos de Machine Learning y desarrollo web, cada uno con un enfoque distinto:
regresión, clasificación, visión artificial y un bot conversacional.

| Proyecto | Qué hace | Tecnologías | Demo |
|---|---|---|---|
| [`linear_regression`](./linear_regression) | Estima el precio de una vivienda según sus m² | FastAPI, scikit-learn, Django | [Frontend](https://proactive-abundance-production-a9bf2cf9.up.railway.app/) · [API](https://tl3fastapikevinosorio3494620-production.up.railway.app/) |
| [`ramdom_forest`](./ramdom_forest) | Clasifica 5 enfermedades a partir de 34 variables clínicas | scikit-learn, Streamlit, Plotly | [Streamlit](https://kevinrandomforest3494620.streamlit.app/) |
| [`computer_vision`](./computer_vision) | Detecta rostros en tiempo real con la cámara | OpenCV, Django | [Railway](https://tl3fastapikevinosorio3494620-production-3a1018d6.up.railway.app/) |
| [`chatbot`](./chatbot) | Bot de Telegram con datos curiosos de deportes | pyTelegramBotAPI, Flask | Ejecución local o Vercel |

## Estructura

```
ml_models/
├── linear_regression/     # Regresión lineal: backend FastAPI + frontend Django
├── ramdom_forest/         # Random Forest: scripts de datos/entrenamiento + app Streamlit
├── computer_vision/       # Visión artificial: notebook + app Django con OpenCV
└── chatbot/               # Bot de Telegram (polling y webhook en Vercel)
```

Cada proyecto es independiente y tiene sus propias dependencias (`requirements.txt`), así que
conviene usar un entorno virtual distinto para cada uno.

---

## 1. Regresión lineal: calculadora de vivienda

Un modelo `LinearRegression` entrenado con 9 ejemplos (70 a 150 m²) se expone con una API
FastAPI. Una calculadora en Django consume la API y muestra el precio estimado en pesos colombianos.

- **Frontend:** https://proactive-abundance-production-a9bf2cf9.up.railway.app/
- **API:** https://tl3fastapikevinosorio3494620-production.up.railway.app/ (documentación en `/docs`)

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/` | Estado de la API |
| `GET` | `/predict` | Predicciones de ejemplo de 70 a 150 m² |
| `POST` | `/predict` | Precio estimado para `{"area": 100}` |

**Ejecutar en local** (dos terminales):

```bash
# Backend
cd linear_regression/backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd linear_regression/frontend
pip install -r requirements.txt
export API_URL=http://localhost:8000     # Windows PowerShell: $env:API_URL="http://localhost:8000"
python manage.py runserver 8001
```

Abre http://localhost:8001. Más detalles en [`linear_regression/README.md`](./linear_regression/README.md).

---

## 2. Random Forest: diagnóstico clínico de apoyo

Un `RandomForestClassifier` de 200 árboles, entrenado con 5000 pacientes sintéticos, clasifica
entre infarto, neumonía, gripe, ansiedad y gastroenteritis. La app en Streamlit recibe los datos
del paciente y muestra el diagnóstico más probable con la probabilidad de cada enfermedad.

- **Demo:** https://kevinrandomforest3494620.streamlit.app/

> Proyecto académico con datos sintéticos. No sirve para diagnosticar a nadie.

**Ejecutar en local:**

```bash
cd ramdom_forest
pip install -r requirements.txt

# Opcional: regenerar el dataset y reentrenar el modelo (desde ramdom_forest)
python 1.Crear_dataset.py
python 2.Entrenar_modelo.py

# La app se ejecuta desde la raíz del repositorio
cd ..
streamlit run ml_models/ramdom_forest/3.Predecir_enfermedad.py
```

Más detalles en [`ramdom_forest/README.md`](./ramdom_forest/README.md).

---

## 3. Visión artificial: detección de rostros

Aplicación Django que activa la cámara del navegador, envía un fotograma cada 300 ms al servidor
y usa OpenCV con un clasificador **Haar Cascade** para encontrar rostros. El navegador dibuja un
recuadro sobre cada rostro y muestra cuántos hay. La carpeta incluye también `main.ipynb`, un
notebook que explica el proceso paso a paso con una imagen y con video.

- **Demo (solo frontend):** https://tl3fastapikevinosorio3494620-production-3a1018d6.up.railway.app/

| Ruta | Descripción |
|---|---|
| `/` | Página de inicio |
| `/vision/` | Cámara y detección en tiempo real |
| `/detect/` | `POST` con un campo `frame` (imagen). Devuelve `{"total": n, "rostros": [{x, y, width, height}]}` |

**Ejecutar en local:**

```bash
cd computer_vision/frontend
pip install -r requirements.txt
export DJANGO_DEBUG=True                 # Windows PowerShell: $env:DJANGO_DEBUG="True"
python manage.py runserver
```

Abre http://localhost:8000/vision/ y permite el acceso a la cámara. La cámara solo funciona en
`localhost` o con HTTPS.

**Variables de entorno:**

| Variable | Para qué sirve |
|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django. Define una propia en producción |
| `DJANGO_DEBUG` | `True` activa el modo de depuración (por defecto es `False`) |

El despliegue en Vercel está configurado en `computer_vision/frontend/vercel.json`.

---

## 4. Chatbot de Telegram

Bot que responde con un dato curioso del deporte que le escribas (fútbol, baloncesto, tenis,
ciclismo, béisbol, natación, atletismo, voleibol, golf y boxeo). Incluye `bot.py` para ejecutarlo en
tu computador (*polling*) y `api/index.py` para desplegarlo en Vercel (*webhook* con Flask).

**Ponerlo a funcionar:**

1. En Telegram, habla con [@BotFather](https://t.me/BotFather), envía `/newbot` y copia el **token**.
2. Instala y ejecuta:

```bash
cd chatbot
pip install -r requirements.txt

export TOKEN="tu_token_aqui"             # Windows PowerShell: $env:TOKEN="tu_token_aqui"
python bot.py
```

3. Abre tu bot en Telegram, envía `/start` y escribe un deporte, por ejemplo `futbol`.

Para desplegarlo en Vercel, define la variable `TOKEN` en el proyecto y registra el webhook
abriendo en el navegador:

```
https://api.telegram.org/botTU_TOKEN/setWebhook?url=https://TU_DOMINIO.vercel.app/api/webhook
```

No subas el token al repositorio. Si se publica, revócalo con `/revoke` en BotFather.

---

## Requisitos generales

- Python 3.9 o superior
- `pip` y, recomendado, un entorno virtual por proyecto:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

## Autor

Kevin Alejandro Osorio Parra  
Tecnología en Análisis y Desarrollo de Software · Ficha 3494620