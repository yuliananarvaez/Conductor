"""Sistema de monitoreo del conductor — interfaz Streamlit.

Ejecutar:  streamlit run app.py
"""
import numpy as np
import streamlit as st
from PIL import Image, ImageOps

import ui
import utils as U

st.set_page_config(page_title="Monitoreo del conductor", page_icon="🚗", layout="wide",
                   initial_sidebar_state="auto")
ui.estilos()


# ================================================================ lógica
def leer_imagen(archivo) -> np.ndarray:
    return np.array(ImageOps.exif_transpose(Image.open(archivo)).convert("RGB"))


def analizar_imagen(rgb, modelo):
    lote = U.preprocesar(rgb)[None]
    pred, prob, feats = U.predecir(modelo, lote)
    if feats is None:
        feats = U.caracteristicas(lote)
    clase = U.CLASSES[int(pred[0])]
    p = float(prob[0])
    confianza = p if clase == "distraido" else 1 - p
    riesgo = float(U.riesgo(feats)[0])

    c1, c2 = st.columns([1.15, 1], gap="large")
    with c1:
        st.image(rgb, width="stretch")
    with c2:
        ui.lectura(clase, riesgo, confianza=confianza, modelo=modelo)


# ================================================================ barra lateral
with st.sidebar:
    ui.html(f'<div class="marca">{ui.VOLANTE}<b>Monitoreo<br>del conductor</b></div>')
    faltan = U.modelos_faltantes()
    modelo = st.selectbox("Modelo principal", list(U.MODELOS),
                          index=list(U.MODELOS).index(U.MODELO_POR_DEFECTO),
                          help="MobileNetV2 es el modelo con mejor equilibrio entre ambas clases.")
    st.write("")
    ui.html("""<p class="seccion">Cómo responde el sistema</p><div class="leyenda">
      <div style="--c:#3DDC97"><i></i><p><strong>Atento</strong><span>Sin acción</span></p></div>
      <div style="--c:#FFB547"><i></i><p><strong>Distraído</strong><span>Alerta al conductor</span></p></div>
      </div>""")

# ================================================================ encabezado
ui.html("""<header class="hero"><h1>Monitoreo del conductor</h1>
  <p>Clasifica si quien conduce está atento o distraído a partir de una foto o de la cámara, y
  estima el nivel de riesgo.</p><div class="carril"></div></header>""")

if faltan:
    st.error("Faltan estos archivos en la carpeta modelos: " + ", ".join(faltan))
    st.stop()

tab_img, tab_cam, tab_res, tab_info = st.tabs(["Imagen", "Cámara", "Desempeño", "Proyecto"])

# ================================================================ imagen
with tab_img:
    archivos = st.file_uploader("Imágenes del conductor", type=["jpg", "jpeg", "png"],
                                accept_multiple_files=True)
    if not archivos:
        ui.vacio("Sube una imagen para empezar",
                 "Acepta JPG o PNG. Puedes subir varias y se analizan una tras otra.")
    for i, f in enumerate(archivos or []):
        if i:
            st.divider()
        st.markdown(f"#### {f.name}")
        analizar_imagen(leer_imagen(f), modelo)

# ================================================================ cámara
with tab_cam:
    foto = st.camera_input("Toma una foto del conductor")
    if foto is not None:
        analizar_imagen(leer_imagen(foto), modelo)

# ================================================================ desempeño
RESULTADOS = [
    ("MobileNetV2 (transfer)", 0.756, 0.756, 0.72, 0.792),
    ("MLP", 0.723, 0.707, 0.49, 0.955),
    ("Perceptrón", 0.693, 0.681, 0.50, 0.887),
    ("CNN", 0.552, 0.472, 0.16, 0.941),
    ("SVM", 0.559, 0.453, 0.12, 1.000),
    ("Random Forest", 0.537, 0.416, 0.08, 0.992),
]


def _celda(v, color):
    return (f'<div class="celda"><span class="pista" style="--c:{color}">'
            f'<i style="width:{v * 100:.0f}%"></i><b></b></span>{v:.3f}</div>')


with tab_res:
    ui.html("""<p class="seccion">Resultados con conductores nuevos</p>
      <p style="color:#8D9AAD;margin:0 0 1rem;max-width:70ch">710 imágenes de prueba (355 atento y
      355 distraído) de conductores que el modelo no vio durante el entrenamiento.</p>""")
    filas = "".join(
        f'<tr class="{"top" if i == 0 else ""}"><td><strong>{m}</strong></td><td>{a:.3f}</td>'
        f'<td>{_celda(f1, "#5CC8FF")}</td><td>{_celda(ra, ui.COLOR["atento"])}</td>'
        f'<td>{_celda(rd, ui.COLOR["distraido"])}</td></tr>'
        for i, (m, a, f1, ra, rd) in enumerate(RESULTADOS))
    ui.html(f"""<div class="tabla"><table><thead><tr><th>Modelo</th><th>Accuracy</th>
      <th>F1 macro</th><th>Recall atento</th><th>Recall distraído</th></tr></thead>
      <tbody>{filas}</tbody></table></div>""")
    ui.html("""<dl class="reparto">
      <div style="--c:#5CC8FF"><dt>SVR de riesgo, error absoluto medio</dt><dd>28.37</dd></div>
      <div style="--c:#5CC8FF"><dt>SVR de riesgo, R²</dt><dd>0.115</dd></div></dl>""")
    ui.html("""<div class="panel" style="max-width:80ch;line-height:1.6">
      <p style="margin-top:0"><strong>MobileNetV2</strong> es el único modelo que reconoce bien las dos
      clases, por eso es el principal por defecto.</p>
      <p><strong>SVM, Random Forest y CNN</strong> casi nunca dejan pasar una distracción, pero porque
      clasifican casi todo como distraído: su recall de atento está entre 0,08 y 0,16.</p>
      <p style="margin-bottom:0"><strong>El MLP supera al perceptrón</strong> gracias a sus capas
      ocultas no lineales, y la CNN entrenada desde cero se sobreajusta a los conductores de
      entrenamiento.</p></div>""")

# ================================================================ proyecto
with tab_info:
    ui.html("""<p class="seccion">Cómo se construyó, paso a paso</p>
    <ol class="ruta">
      <li><h4>Comprensión del negocio</h4><p>Detectar si el conductor está atento o distraído. El
      error más grave es no alertar cuando se debía, así que se prioriza el recall de la clase
      distraído.</p></li>
      <li><h4>Comprensión de los datos</h4><p>State Farm Distracted Driver Detection: c0 como atento y
      c1 a c9 como distraído, separados por conductor. 3.496 imágenes de entrenamiento, 772 de
      validación y 710 de prueba, balanceadas.</p></li>
      <li><h4>Preparación</h4><p>Imágenes RGB a 128×128 normalizadas. Para los modelos clásicos,
      1.280 características extraídas con MobileNetV2 y estandarizadas solo con entrenamiento.</p></li>
      <li><h4>Modelado</h4><p>SVM con búsqueda de hiperparámetros, Random Forest, Perceptrón, MLP,
      una CNN propia con aumento de datos, MobileNetV2 con transfer learning y un SVR de riesgo.</p></li>
      <li><h4>Evaluación</h4><p>Accuracy, precisión, recall y F1 macro, más el recall de la clase
      distraído, sobre conductores no vistos.</p></li>
      <li><h4>Despliegue</h4><p>Esta aplicación: clasificación de imágenes y fotos tomadas con la
      cámara, con el nivel de riesgo estimado.</p></li>
    </ol>
    <div class="panel" style="margin-top:1rem;max-width:80ch;line-height:1.6">
      <p class="seccion" style="font-size:1.2rem">Limitaciones</p>
      <p style="margin:.3rem 0 0">Las fotos de State Farm son tomas laterales desde el puesto del
      copiloto. Con otras perspectivas, como una cámara frontal, el desempeño del modelo puede bajar.</p></div>""")
