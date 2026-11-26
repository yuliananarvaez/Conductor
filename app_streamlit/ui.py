"""Componentes visuales (HTML/CSS) de la interfaz."""
import math

import streamlit as st

COLOR = {"atento": "#3DDC97", "distraido": "#FFB547"}
RIESGO_ALTO = "#FF5A5F"
NOMBRE = {"atento": "Atento", "distraido": "Distraído"}
ACCION = {"atento": "Sin acción", "distraido": "Alerta al conductor"}

FUENTES = ("https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600"
           "&family=Barlow+Condensed:wght@500;600;700"
           "&family=Barlow+Semi+Condensed:wght@500;600&display=swap")

CSS = f"""
<style>
@import url('{FUENTES}');
:root {{
  --asfalto:#131A24; --tablero:#1B2431; --borde:#2A3546; --tenue:#8D9AAD;
  --texto:#E6ECF3; --luz:#5CC8FF;
  --cond:'Barlow Condensed', 'Barlow', sans-serif;
  --semi:'Barlow Semi Condensed', 'Barlow', sans-serif;
}}
html, body, .stApp, .stMarkdown, p, li, label, input, textarea, select, button,
[data-testid="stWidgetLabel"], [data-baseweb="select"] div, [data-baseweb="tab"] {{
  font-family:'Barlow', sans-serif;
}}
h1, h2, h3, h4 {{ font-family:var(--cond) !important; letter-spacing:.01em; }}
.block-container {{ padding-top:2.2rem; padding-bottom:4rem; max-width:1240px; }}
[data-testid="stHeader"] {{ background:transparent; }}
[data-testid="stSidebar"] {{ background:#0F151E; border-right:1px solid var(--borde); }}

/* pestañas */
.stTabs [data-baseweb="tab-list"] {{ gap:.25rem; border-bottom:1px solid var(--borde); flex-wrap:wrap; }}
.stTabs [data-baseweb="tab"] {{ padding:.55rem 1rem;
  color:var(--tenue); }}
.stTabs [data-baseweb="tab"] p {{ font-family:var(--semi); font-size:1.08rem; font-weight:500; }}
.stTabs [aria-selected="true"] {{ color:var(--texto); }}
.stTabs [data-baseweb="tab-highlight"] {{ background:var(--luz); height:3px; }}

/* imágenes */
[data-testid="stImage"] img {{ border-radius:12px; border:1px solid var(--borde); }}
[data-testid="stFileUploaderDropzone"] {{ background:var(--tablero); border:1px dashed #3A4860;
  border-radius:12px; }}
[data-testid="stCameraInput"] video, [data-testid="stCameraInput"] img {{ border-radius:12px; }}

/* encabezado */
.hero {{ margin:0 0 1.6rem; }}
.hero h1 {{ font-size:clamp(2.1rem, 4.6vw, 3.4rem); font-weight:700; line-height:1.02; margin:0;
  padding:0; color:var(--texto); }}
.hero p {{ color:var(--tenue); font-size:clamp(1rem, 1.6vw, 1.15rem); max-width:62ch;
  margin:.6rem 0 1.2rem; }}
.carril {{ height:10px; border-radius:2px; background:
  repeating-linear-gradient(90deg, rgba(230,236,243,.85) 0 46px, transparent 46px 84px) center/100% 3px no-repeat,
  linear-gradient(90deg, #1E2836, #18202C); position:relative; }}
.carril::before, .carril::after {{ content:''; position:absolute; left:0; right:0; height:2px;
  background:#E9C46A; opacity:.55; }}
.carril::before {{ top:0; }} .carril::after {{ bottom:0; }}

/* paneles */
.panel {{ background:var(--tablero); border:1px solid var(--borde); border-radius:16px;
  padding:1.2rem 1.3rem; }}
.vacio {{ border:1px dashed #33405A; border-radius:16px; padding:2rem 1.4rem; text-align:center;
  color:var(--tenue); }}
.vacio svg {{ width:min(260px, 70%); height:auto; opacity:.9; }}
.vacio strong {{ display:block; color:var(--texto); font-family:var(--semi); font-size:1.2rem;
  font-weight:600; margin:.6rem 0 .2rem; }}

/* lectura del resultado */
.lectura {{ display:flex; flex-direction:column; align-items:center; text-align:center; }}
.lectura svg.gauge {{ width:100%; max-width:340px; height:auto; }}
.needle {{ transform-box:view-box; transform-origin:150px 150px; transform:rotate(var(--a));
  animation:barrido 1.1s cubic-bezier(.2,.8,.25,1); }}
@keyframes barrido {{ from {{ transform:rotate(0deg); }} }}
@media (prefers-reduced-motion: reduce) {{ .needle {{ animation:none; }} }}
.estado {{ font-family:var(--cond); font-weight:700; font-size:clamp(2rem, 3.6vw, 2.6rem);
  color:var(--c); line-height:1; margin-top:.2rem; }}
.accion {{ font-family:var(--semi); font-size:1.1rem; color:var(--texto); margin:.35rem 0 1rem; }}
.datos {{ display:flex; flex-wrap:wrap; justify-content:center; gap:.5rem; margin:0; }}
.datos div {{ background:#141C27; border:1px solid var(--borde); border-radius:10px;
  padding:.45rem .8rem; min-width:7.5rem; }}
.datos dt {{ color:var(--tenue); font-size:.82rem; }}
.datos dd {{ margin:0; font-family:var(--semi); font-weight:600; font-size:1.05rem;
  font-variant-numeric:tabular-nums; }}
.nota {{ color:var(--tenue); font-size:.9rem; margin-top:.8rem; }}

.reparto {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:.7rem;
  margin:1rem 0; }}
.reparto div {{ background:var(--tablero); border:1px solid var(--borde); border-left:4px solid var(--c);
  border-radius:12px; padding:.7rem 1rem; }}
.reparto dt {{ color:var(--tenue); font-size:.9rem; }}
.reparto dd {{ margin:0; font-family:var(--cond); font-weight:600; font-size:2rem;
  font-variant-numeric:tabular-nums; }}

/* subtítulos */
.stMarkdown p.seccion, p.seccion {{ font-family:var(--cond); font-size:1.45rem; font-weight:600;
  margin:0 0 .2rem; }}

/* tabla de desempeño */
.tabla {{ overflow-x:auto; border:1px solid var(--borde); border-radius:16px; background:var(--tablero); }}
.tabla table {{ width:100%; border-collapse:collapse; min-width:640px; }}
.tabla th {{ text-align:left; font-family:var(--semi); font-weight:600; color:var(--tenue);
  padding:.8rem 1rem; border-bottom:1px solid var(--borde); font-size:.95rem; }}
.tabla td {{ padding:.75rem 1rem; border-bottom:1px solid #222C3B; font-variant-numeric:tabular-nums; }}
.tabla tr:last-child td {{ border-bottom:none; }}
.tabla tr.top td:first-child {{ box-shadow:inset 3px 0 0 var(--luz); }}
.celda {{ display:flex; align-items:center; gap:.6rem; }}
.celda .pista {{ width:90px; height:7px; flex:none; }}
.celda .pista b {{ display:none; }}

/* ruta CRISP-DM */
.stMarkdown ol.ruta, .ruta {{ list-style:none; padding:0; margin:1rem 0 0; display:grid;
  grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:.8rem; counter-reset:paso; }}
.stMarkdown .ruta li, .ruta li {{ margin:0; background:var(--tablero); border:1px solid var(--borde); border-radius:14px;
  padding:1rem 1.1rem 1.1rem; counter-increment:paso; }}
.ruta li::before {{ content:counter(paso); display:inline-grid; place-items:center; width:1.9rem;
  height:1.9rem; border-radius:50%; border:2px solid var(--luz); color:var(--luz);
  font-family:var(--cond); font-weight:700; margin-bottom:.5rem; }}
.ruta h4 {{ margin:0 0 .3rem; font-size:1.2rem; font-weight:600; }}
.ruta p {{ margin:0; color:#C3CCD8; font-size:.95rem; line-height:1.5; }}

/* barra lateral */
.marca {{ display:flex; align-items:center; gap:.7rem; margin:-.6rem 0 1.4rem; }}
.marca svg {{ width:42px; height:42px; flex:none; }}
.marca b {{ font-family:var(--cond); font-weight:700; font-size:1.45rem; line-height:1.05; }}
.leyenda {{ margin:.4rem 0 0; }}
.leyenda div {{ display:flex; gap:.7rem; padding:.55rem 0; border-top:1px solid #222C3B; }}
.leyenda i {{ width:10px; height:10px; border-radius:50%; background:var(--c); margin-top:.38rem;
  flex:none; box-shadow:0 0 0 3px color-mix(in srgb, var(--c) 22%, transparent); }}
.stMarkdown .leyenda p, .leyenda p {{ margin:0; line-height:1.35; }}
.leyenda strong {{ display:block; font-family:var(--semi); font-weight:600; }}
.leyenda span {{ color:var(--tenue); font-size:.9rem; }}
</style>
"""


def html(s: str):
    st.markdown(s, unsafe_allow_html=True)


def estilos():
    html(CSS)


# ----------------------------------------------------------------- velocímetro
def _punto(v, r, cx=150, cy=150):
    t = math.radians(180 - 1.8 * v)
    return cx + r * math.cos(t), cy - r * math.sin(t)


def _arco(a, b, r):
    x1, y1 = _punto(a, r)
    x2, y2 = _punto(b, r)
    return f"M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f}"


def velocimetro(valor: float, color: str) -> str:
    v = max(0.0, min(100.0, float(valor)))
    zonas = "".join(
        f'<path d="{_arco(a, b, 118)}" stroke="{c}" stroke-width="5" fill="none" opacity=".55"/>'
        for a, b, c in ((0, 40, COLOR["atento"]), (40, 75, COLOR["distraido"]),
                        (75, 100, RIESGO_ALTO)))
    marcas = []
    for k in range(0, 101, 5):
        mayor = k % 20 == 0
        x1, y1 = _punto(k, 104 if mayor else 99)
        x2, y2 = _punto(k, 92 if mayor else 93)
        marcas.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                      f'stroke="{"#C9D3E0" if mayor else "#5A687D"}" stroke-width="{2 if mayor else 1.3}"/>')
        if mayor:
            tx, ty = _punto(k, 77)
            marcas.append(f'<text x="{tx:.1f}" y="{ty + 5:.1f}" text-anchor="middle" fill="#8D9AAD" '
                          f'font-family="Barlow Semi Condensed" font-size="14">{k}</text>')
    activo = (f'<path d="{_arco(0, max(v, 0.6), 106)}" stroke="{color}" stroke-width="12" '
              f'fill="none" stroke-linecap="round"/>')
    return f"""
<svg class="gauge" viewBox="0 0 300 200" role="img" aria-label="Nivel de riesgo {v:.0f} de 100">
  <path d="{_arco(0, 100, 106)}" stroke="#141C27" stroke-width="12" fill="none" stroke-linecap="round"/>
  {activo}{zonas}{''.join(marcas)}
  <g class="needle" style="--a:{1.8 * v:.1f}deg">
    <path d="M150,146 L44,150 L150,154 Z" fill="#E6ECF3"/>
  </g>
  <circle cx="150" cy="150" r="11" fill="#1B2431" stroke="#E6ECF3" stroke-width="3"/>
  <text x="150" y="188" text-anchor="middle" fill="#E6ECF3" font-family="Barlow Condensed"
        font-weight="700" font-size="30">{v:.0f}<tspan font-size="15" fill="#8D9AAD" font-weight="500"> / 100 de riesgo</tspan></text>
</svg>"""


def lectura(estado, riesgo, confianza=None, modelo=None):
    datos = []
    if confianza is not None:
        datos.append(("Confianza", f"{confianza:.0%}"))
    if modelo:
        datos.append(("Modelo", modelo))
    dl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in datos)
    html(f"""<div class="panel lectura" style="--c:{COLOR[estado]}">
      {velocimetro(riesgo, COLOR[estado])}
      <div class="estado">{NOMBRE[estado]}</div>
      <p class="accion">{ACCION[estado]}</p>
      <dl class="datos">{dl}</dl></div>""")


def vacio(titulo, texto):
    html(f"""<div class="vacio">{velocimetro(0, '#3A4860')}
      <strong>{titulo}</strong><span>{texto}</span></div>""")


VOLANTE = """<svg viewBox="0 0 48 48" aria-hidden="true">
  <circle cx="24" cy="24" r="19" fill="none" stroke="#5CC8FF" stroke-width="4"/>
  <circle cx="24" cy="24" r="5.5" fill="#5CC8FF"/>
  <path d="M6 22 Q24 16 42 22 M24 29.5 L24 43" stroke="#5CC8FF" stroke-width="4" fill="none"
        stroke-linecap="round"/></svg>"""
