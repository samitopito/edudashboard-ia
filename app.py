"""
EduDashboard IA — Sistema de análisis académico con IA
Presentación: IA en el ámbito educativo
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from utils.data_loader import cargar_datos, calcular_stats_clase, calcular_stats_alumno
from utils.ai_insights import generar_informe_alumno, generar_resumen_clase
from utils.obsidian_sync import guardar_informe_alumno, guardar_sesion, crear_indice

# ─── CONFIG ───────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EduDashboard — IES Ocho de Marzo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Colores IES Ocho de Marzo
IES_AZUL      = "#203154"
IES_ORO       = "#f0aa00"
IES_AZUL_CLARO = "#21a7d0"
IES_GRIS      = "#f7f7f7"

# ─── ESTILOS ──────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}

    /* Header institucional */
    .ies-header {{
        background: {IES_AZUL};
        border-bottom: 4px solid {IES_ORO};
        padding: 18px 24px;
        border-radius: 0 0 8px 8px;
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 24px;
    }}
    .ies-header h1 {{
        color: white;
        margin: 0;
        font-size: 1.4rem;
        font-weight: 700;
        letter-spacing: -0.3px;
    }}
    .ies-header p {{
        color: {IES_ORO};
        margin: 2px 0 0 0;
        font-size: 0.8rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}

    /* Cards de KPI */
    .metric-card {{
        background: {IES_AZUL};
        border-radius: 10px;
        padding: 20px 16px;
        color: white;
        text-align: center;
        margin-bottom: 10px;
        border-bottom: 3px solid {IES_ORO};
    }}
    .metric-card h2 {{ margin: 0; font-size: 2.4rem; font-weight: 700; }}
    .metric-card p  {{ margin: 4px 0 0 0; opacity: 0.8; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px; }}

    .metric-card-riesgo {{
        background: #6b1a1a;
        border-bottom: 3px solid #e74c3c;
        border-radius: 10px;
        padding: 20px 16px;
        color: white;
        text-align: center;
        margin-bottom: 10px;
    }}
    .metric-card-riesgo h2 {{ margin: 0; font-size: 2.4rem; font-weight: 700; }}
    .metric-card-riesgo p  {{ margin: 4px 0 0 0; opacity: 0.8; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px; }}

    .metric-card-ok {{
        background: #1a4a2e;
        border-bottom: 3px solid #2ecc71;
        border-radius: 10px;
        padding: 20px 16px;
        color: white;
        text-align: center;
        margin-bottom: 10px;
    }}
    .metric-card-ok h2 {{ margin: 0; font-size: 2.4rem; font-weight: 700; }}
    .metric-card-ok p  {{ margin: 4px 0 0 0; opacity: 0.8; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px; }}

    /* Badges */
    .badge-excelente {{ color: #155724; background: #d4edda; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }}
    .badge-notable   {{ color: #0c3a6b; background: #d0e8f7; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }}
    .badge-aprobado  {{ color: #7a5100; background: #fff3cd; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }}
    .badge-riesgo    {{ color: #721c24; background: #f8d7da; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }}

    /* Sidebar */
    div[data-testid="stSidebar"] {{ background: {IES_AZUL}; }}
    div[data-testid="stSidebar"] * {{ color: white !important; }}
    div[data-testid="stSidebar"] .stRadio label {{ color: rgba(255,255,255,0.85) !important; }}
    div[data-testid="stSidebar"] hr {{ border-color: rgba(240,170,0,0.4) !important; }}

    /* Sección títulos */
    h4 {{ color: {IES_AZUL}; font-weight: 600; border-bottom: 2px solid {IES_ORO}; padding-bottom: 6px; }}

    /* Info box IA */
    .stAlert {{ border-left: 4px solid {IES_ORO} !important; }}
</style>
""", unsafe_allow_html=True)


# ─── CARGA DE DATOS ───────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def load():
    return cargar_datos()


def get_badge(nota: float) -> str:
    if nota >= 8.5:   return '<span class="badge-excelente">Excelente</span>'
    if nota >= 7:     return '<span class="badge-notable">Notable</span>'
    if nota >= 5:     return '<span class="badge-aprobado">Aprobado</span>'
    return '<span class="badge-riesgo">En riesgo</span>'


def color_nota(nota: float) -> str:
    if nota >= 8.5: return "#2ecc71"
    if nota >= 7:   return "#3498db"
    if nota >= 5:   return "#f39c12"
    return "#e74c3c"


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:16px 0 8px 0; border-bottom: 2px solid rgba(240,170,0,0.5); margin-bottom:16px;">
        <div style="font-size:1.1rem; font-weight:700; color:white;">EduDashboard IA</div>
        <div style="font-size:0.72rem; color:#f0aa00; text-transform:uppercase; letter-spacing:1px; margin-top:2px;">IES Ocho de Marzo</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    try:
        df = load()
        alumnos = sorted(df["Alumno"].unique().tolist())
        st.success(f"{len(alumnos)} alumnos cargados")
    except FileNotFoundError as e:
        st.error(str(e))
        st.stop()

    st.markdown("### Navegación")
    vista = st.radio(
        "Vista",
        ["📊 Dashboard de Clase", "👤 Perfil de Alumno", "ℹ️ Acerca de"],
        label_visibility="collapsed"
    )

    if vista == "👤 Perfil de Alumno":
        st.markdown("### Seleccionar alumno")
        alumno_sel = st.selectbox("Alumno", alumnos, label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**Fuente de datos**")
    fuente = "Google Sheets" if os.getenv("GOOGLE_SHEET_ID", "").strip() else "Excel local"
    st.info(f"📂 {fuente}")

    if st.button("🔄 Actualizar datos"):
        st.cache_data.clear()
        st.rerun()


# ─── VISTA: DASHBOARD DE CLASE ────────────────────────────────────────────────
if vista == "📊 Dashboard de Clase":
    # Header institucional
    st.markdown(f"""
    <div class="ies-header">
        <div>
            <h1>Dashboard de Rendimiento Académico</h1>
            <p>Instituto de Educación Secundaria Ocho de Marzo — Cantabria</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    stats = calcular_stats_clase(df)

    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class="metric-card">
            <h2>{stats['media_general']:.1f}</h2><p>Media general</p></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="metric-card">
            <h2>{stats['total']}</h2><p>Alumnos</p></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="metric-card-riesgo">
            <h2>{stats['en_riesgo']}</h2><p>En riesgo (&lt; 5)</p></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="metric-card-ok">
            <h2>{stats['destacados']}</h2><p>Destacados (≥ 8.5)</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Fila 1: Evolución trimestral + Distribución de notas
    col_a, col_b = st.columns([1, 1])

    with col_a:
        st.markdown("#### Evolución trimestral de la clase")
        fig_evo = go.Figure()
        trims = [1, 2, 3]
        medias = [stats["media_t1"], stats["media_t2"], stats["media_t3"]]
        fig_evo.add_trace(go.Scatter(
            x=["1er Trimestre", "2º Trimestre", "3er Trimestre"],
            y=medias,
            mode="lines+markers+text",
            text=[f"{m:.1f}" for m in medias],
            textposition="top center",
            line=dict(color=IES_AZUL, width=3),
            marker=dict(size=12, color=IES_ORO),
            fill="tozeroy",
            fillcolor="rgba(32,49,84,0.1)"
        ))
        fig_evo.add_hline(y=5, line_dash="dash", line_color="#e74c3c", annotation_text="Aprobado")
        fig_evo.update_layout(
            yaxis=dict(range=[0, 10], title="Media"),
            height=300, margin=dict(t=20, b=20),
            plot_bgcolor="white",
            paper_bgcolor="white"
        )
        st.plotly_chart(fig_evo, use_container_width=True)

    with col_b:
        st.markdown("#### Distribución de notas finales")
        media_alumno = df.groupby("Alumno")["Nota_Trimestre"].mean().reset_index()
        media_alumno.columns = ["Alumno", "Media"]
        media_alumno["Estado"] = media_alumno["Media"].apply(
            lambda x: "Excelente" if x >= 8.5 else ("Notable" if x >= 7 else ("Aprobado" if x >= 5 else "En riesgo"))
        )
        conteo = media_alumno["Estado"].value_counts().reset_index()
        conteo.columns = ["Estado", "Alumnos"]
        colores = {"Excelente": "#2ecc71", "Notable": "#3498db", "Aprobado": "#f39c12", "En riesgo": "#e74c3c"}
        fig_dist = px.pie(
            conteo, values="Alumnos", names="Estado",
            color="Estado", color_discrete_map=colores,
            hole=0.4
        )
        fig_dist.update_layout(height=300, margin=dict(t=20, b=20))
        st.plotly_chart(fig_dist, use_container_width=True)

    # Fila 2: Media por asignatura
    st.markdown("#### Rendimiento por asignatura")
    media_asig = df.groupby("Asignatura")["Nota_Trimestre"].mean().sort_values(ascending=True).reset_index()
    media_asig.columns = ["Asignatura", "Media"]
    media_asig["Color"] = media_asig["Media"].apply(color_nota)

    fig_asig = go.Figure(go.Bar(
        x=media_asig["Media"],
        y=media_asig["Asignatura"],
        orientation="h",
        marker_color=media_asig["Color"],
        text=[f"{m:.1f}" for m in media_asig["Media"]],
        textposition="outside"
    ))
    fig_asig.add_vline(x=5, line_dash="dash", line_color="#e74c3c")
    fig_asig.update_layout(
        xaxis=dict(range=[0, 11], title="Media"),
        height=320, margin=dict(t=10, b=10),
        plot_bgcolor="white", paper_bgcolor="white"
    )
    st.plotly_chart(fig_asig, use_container_width=True)

    # Fila 3: Tabla ranking + Evolución por asignatura trimestral
    col_c, col_d = st.columns([1, 1])

    with col_c:
        st.markdown("#### Ranking de alumnos")
        ranking = media_alumno.sort_values("Media", ascending=False).reset_index(drop=True)
        ranking.index += 1
        ranking["Media"] = ranking["Media"].apply(lambda x: f"{x:.1f}")
        ranking["Estado"] = ranking.apply(
            lambda r: get_badge(float(r["Media"])), axis=1
        )
        st.markdown(ranking[["Alumno", "Media", "Estado"]].to_html(
            escape=False, index=True
        ), unsafe_allow_html=True)

    with col_d:
        st.markdown("#### Comparativa trimestral por asignatura")
        evol = df.groupby(["Asignatura", "Trimestre"])["Nota_Trimestre"].mean().reset_index()
        evol.columns = ["Asignatura", "Trimestre", "Media"]
        evol["Trimestre"] = evol["Trimestre"].map({1: "T1", 2: "T2", 3: "T3"})
        fig_evol_asig = px.line(
            evol, x="Trimestre", y="Media", color="Asignatura",
            markers=True, line_shape="spline"
        )
        fig_evol_asig.add_hline(y=5, line_dash="dash", line_color="#e74c3c")
        fig_evol_asig.update_layout(
            yaxis=dict(range=[0, 10]),
            height=420, margin=dict(t=10, b=10),
            plot_bgcolor="white", paper_bgcolor="white"
        )
        st.plotly_chart(fig_evol_asig, use_container_width=True)

    # Análisis IA de la clase
    st.markdown("---")
    st.markdown("#### 🤖 Análisis IA — Estado de la clase")
    with st.spinner("Generando análisis con IA..."):
        resumen = generar_resumen_clase(stats)
    st.info(resumen)

    col_save1, col_save2 = st.columns([1, 4])
    with col_save1:
        if st.button("💾 Guardar en Obsidian"):
            path = guardar_sesion(resumen, stats)
            crear_indice()
            st.success(f"Guardado en: {path}")


# ─── VISTA: PERFIL DE ALUMNO ──────────────────────────────────────────────────
elif vista == "👤 Perfil de Alumno":
    stats_alumno = calcular_stats_alumno(df, alumno_sel)
    media = stats_alumno["media_general"]

    st.markdown(f"# 👤 {alumno_sel}")
    col_badge, col_media, _, _ = st.columns([1, 1, 2, 2])
    with col_badge:
        st.markdown(get_badge(media), unsafe_allow_html=True)
    with col_media:
        st.metric("Media general", f"{media:.1f} / 10")

    st.markdown("---")

    col1, col2 = st.columns([1, 1])

    with col1:
        # Radar chart de asignaturas
        st.markdown("#### Perfil por asignatura")
        asigs = list(stats_alumno["notas"].keys())
        medias_asig = [stats_alumno["notas"][a]["media"] for a in asigs]

        fig_radar = go.Figure(go.Scatterpolar(
            r=medias_asig + [medias_asig[0]],
            theta=asigs + [asigs[0]],
            fill="toself",
            fillcolor="rgba(32,49,84,0.25)",
            line=dict(color=IES_AZUL, width=2),
            marker=dict(size=6)
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(range=[0, 10], tickfont=dict(size=10))),
            height=350, margin=dict(t=20, b=20)
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with col2:
        # Evolución trimestral del alumno
        st.markdown("#### Evolución trimestral")
        evol_data = []
        for asig, notas in stats_alumno["notas"].items():
            for t_key, t_label in [("T1", "1er Trim"), ("T2", "2º Trim"), ("T3", "3er Trim")]:
                evol_data.append({"Asignatura": asig, "Trimestre": t_label, "Nota": notas[t_key]})

        df_evol = pd.DataFrame(evol_data)
        fig_evol = px.line(
            df_evol, x="Trimestre", y="Nota", color="Asignatura",
            markers=True, line_shape="spline"
        )
        fig_evol.add_hline(y=5, line_dash="dash", line_color="#e74c3c", annotation_text="Aprobado")
        fig_evol.update_layout(
            yaxis=dict(range=[0, 10]),
            height=350, margin=dict(t=20, b=20),
            plot_bgcolor="white", paper_bgcolor="white"
        )
        st.plotly_chart(fig_evol, use_container_width=True)

    # Tabla detalle de notas
    st.markdown("#### Detalle de notas")
    tabla_notas = []
    for asig, notas in stats_alumno["notas"].items():
        tendencia = "↑" if notas["T3"] > notas["T1"] else ("↓" if notas["T3"] < notas["T1"] else "→")
        tabla_notas.append({
            "Asignatura": asig,
            "T1": notas["T1"],
            "T2": notas["T2"],
            "T3": notas["T3"],
            "Media": notas["media"],
            "Tendencia": tendencia,
        })
    df_tabla = pd.DataFrame(tabla_notas).sort_values("Media", ascending=False)

    def color_celdas(val):
        if isinstance(val, float):
            c = color_nota(val)
            return f"color: {c}; font-weight: bold"
        return ""

    st.dataframe(
        df_tabla.style.applymap(color_celdas, subset=["T1", "T2", "T3", "Media"]),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    # Puntos fuertes y débiles
    col_f, col_d2 = st.columns(2)
    with col_f:
        st.success(f"**Punto fuerte:** {stats_alumno['mejor_asignatura']}")
    with col_d2:
        st.error(f"**A reforzar:** {stats_alumno['peor_asignatura']}")

    # Informe IA
    st.markdown("#### 🤖 Informe personalizado IA")
    with st.spinner(f"Generando informe de {alumno_sel.split()[0]}..."):
        informe = generar_informe_alumno(stats_alumno)
    st.info(informe)

    col_s1, col_s2 = st.columns([1, 4])
    with col_s1:
        if st.button("💾 Guardar en Obsidian"):
            path = guardar_informe_alumno(alumno_sel, informe, stats_alumno)
            crear_indice()
            st.success(f"Guardado: {path}")


# ─── VISTA: ACERCA DE ─────────────────────────────────────────────────────────
elif vista == "ℹ️ Acerca de":
    st.markdown("# EduDashboard IA")
    st.markdown("""
    ### Sistema de análisis académico con Inteligencia Artificial

    Desarrollado como demostración del potencial de la IA en el ámbito educativo.

    **Tecnologías:**
    - **Streamlit** — Dashboard interactivo
    - **Plotly** — Visualizaciones dinámicas
    - **Claude (Anthropic)** — Análisis e informes personalizados
    - **Google Sheets** — Fuente de datos en tiempo real
    - **Obsidian** — Base de conocimiento y archivo de informes

    **Flujo del sistema:**
    ```
    Google Sheets  ──►  Python (Pandas)  ──►  Dashboard Streamlit
         │                                           │
         └──────────────────────────────►  Claude IA ──► Informes
                                                    │
                                              Obsidian Vault
    ```

    **Casos de uso reales:**
    - El profesor actualiza notas en Google Sheets → dashboard se actualiza solo
    - IA genera feedback personalizado para cada alumno en segundos
    - Los informes quedan archivados automáticamente en Obsidian
    - Un click → informe completo listo para enviar a padres/alumnos
    """)
