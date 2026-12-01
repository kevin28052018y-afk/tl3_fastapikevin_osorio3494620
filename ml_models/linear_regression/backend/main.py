import joblib
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from train import entrenar

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = Path(__file__).resolve().parent / "model" / "linear_regression_model.joblib"

# Carga el modelo guardado; si no existe o es incompatible, lo entrena en memoria
try:
    model = joblib.load(MODEL_PATH)
except Exception:
    model = entrenar()


class AreaInput(BaseModel):
    area: float


@app.get("/")
def home():
    return {"estado": "API de regresion lineal activa", "docs": "/docs"}


@app.get("/predict")
def get_predict():
    return [{"area": a, "precio": float(model.predict([[a]])[0])} for a in range(70, 151, 10)]


@app.post("/predict")
def post_predict(data: AreaInput):
    return {"area": data.area, "precio": float(model.predict([[data.area]])[0])}
