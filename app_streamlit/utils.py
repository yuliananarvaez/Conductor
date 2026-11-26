"""Carga de modelos, preprocesamiento e inferencia.

Replica exactamente el pipeline del notebook `modelo_conductor.ipynb`:
  imagen RGB -> resize 128x128 -> /255
    * CNN y MobileNetV2 reciben la imagen en [0, 1]
      (MobileNetV2 trae su propia capa Rescaling a [-1, 1]).
    * SVM, Random Forest, Perceptrón, MLP y SVR reciben:
      extractor MobileNetV2 (entrada x*2-1) -> 1280 características -> StandardScaler.
"""
from pathlib import Path
import os
import warnings

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
warnings.filterwarnings("ignore")

import cv2
import joblib
import numpy as np
import streamlit as st

# Busca ./modelos y, si no existe, ../modelos (estructura de proyecto_conductor/)
_AQUI = Path(__file__).parent
MODEL_DIR = next((d for d in (_AQUI / "modelos", _AQUI.parent / "modelos") if d.is_dir()),
                 _AQUI / "modelos")
IMG_SIZE = 128
CLASSES = ["atento", "distraido"]

# Modelos disponibles: nombre visible -> (archivo, tipo)
MODELOS = {
    "MobileNetV2 (transfer)": ("mobilenet.keras", "keras"),
    "MLP": ("mlp.pkl", "sk"),
    "Perceptrón": ("perceptron.pkl", "sk"),
    "CNN": ("cnn.keras", "keras"),
    "SVM": ("svm.pkl", "sk"),
    "Random Forest": ("random_forest.pkl", "sk"),
}
MODELO_POR_DEFECTO = "MobileNetV2 (transfer)"

# ---------------------------------------------------------------- carga
@st.cache_resource(show_spinner="Cargando modelo…")
def cargar_keras(archivo: str):
    import keras
    import tensorflow as tf
    tf.get_logger().setLevel("ERROR")
    return keras.saving.load_model(MODEL_DIR / archivo, compile=False)


@st.cache_resource(show_spinner="Cargando modelo…")
def cargar_sk(archivo: str):
    return joblib.load(MODEL_DIR / archivo)


def modelos_faltantes():
    necesarios = {a for a, _ in MODELOS.values()} | {
        "extractor_mobilenet.keras", "scaler.pkl", "svr_riesgo.pkl"}
    return sorted(a for a in necesarios if not (MODEL_DIR / a).exists())


# ---------------------------------------------------------------- preprocesamiento
def preprocesar(rgb: np.ndarray) -> np.ndarray:
    """RGB uint8 (H, W, 3) -> float32 (128, 128, 3) en [0, 1]."""
    return cv2.resize(rgb, (IMG_SIZE, IMG_SIZE)).astype("float32") / 255.0


def caracteristicas(lote: np.ndarray) -> np.ndarray:
    """Lote (N, 128, 128, 3) en [0, 1] -> características escaladas (N, 1280)."""
    extractor = cargar_keras("extractor_mobilenet.keras")
    scaler = cargar_sk("scaler.pkl")
    feat = extractor.predict(lote * 2.0 - 1.0, batch_size=32, verbose=0)
    return scaler.transform(feat.astype("float32"))


def _sigmoide(z):
    return 1.0 / (1.0 + np.exp(-z))


# ---------------------------------------------------------------- inferencia
def predecir(nombre: str, lote: np.ndarray, feats: np.ndarray | None = None):
    """Devuelve (clases_idx, prob_distraido, feats).

    prob_distraido es la probabilidad (keras, MLP, RF) o, para SVM y
    Perceptrón, la función de decisión pasada por una sigmoide (puntaje
    orientativo, no una probabilidad calibrada).
    """
    archivo, tipo = MODELOS[nombre]
    if tipo == "keras":
        p = cargar_keras(archivo).predict(lote, batch_size=32, verbose=0)
        return p.argmax(1), p[:, 1], feats
    if feats is None:
        feats = caracteristicas(lote)
    m = cargar_sk(archivo)
    pred = m.predict(feats)
    if hasattr(m, "predict_proba") and getattr(m, "probability", True):
        prob = m.predict_proba(feats)[:, 1]
    else:
        prob = _sigmoide(m.decision_function(feats))
    return pred, prob, feats


def riesgo(feats: np.ndarray) -> np.ndarray:
    """Nivel de riesgo 0–100 estimado por el SVR."""
    return np.clip(cargar_sk("svr_riesgo.pkl").predict(feats), 0, 100)
