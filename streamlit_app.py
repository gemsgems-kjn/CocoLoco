import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path


def configurar_pagina() -> None:
    st.set_page_config(
        page_title="NeuroCognitive Assessment System",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def aplicar_estilo() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg: #f4f7fb;
            --primary: #0b2e4a;
            --secondary: #2f6f95;
            --accent: #4c7bd9;
            --success: #2e8b57;
            --warning: #f59e0b;
            --danger: #dc2626;
            --text-muted: #5b6b7a;
        }

        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #f8fbff 0%, #eef4fb 100%);
        }

        .stApp {
            font-family: "Segoe UI", "Inter", sans-serif;
        }

        .main-title {
            font-size: 2.2rem;
            font-weight: 800;
            color: var(--primary);
            margin-bottom: 0.2rem;
            letter-spacing: -0.02em;
        }

        .subtitle {
            font-size: 1rem;
            color: var(--text-muted);
            margin-bottom: 0.7rem;
        }

        .info-pill {
            display: inline-block;
            padding: 6px 12px;
            font-size: 0.9rem;
            color: var(--secondary);
            background: #eef6ff;
            border-radius: 999px;
            margin-bottom: 1rem;
        }

        .section-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--primary);
            margin-top: 1rem;
            margin-bottom: 0.35rem;
        }

        .card {
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #e2e8f0;
            padding: 18px;
            border-radius: 14px;
            box-shadow: 0 8px 24px rgba(11, 46, 74, 0.08);
            margin-bottom: 14px;
        }

        .stMetric {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            padding: 10px 12px;
            border-radius: 12px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
        }

        [data-testid="stSidebar"] {
            background: #f8fbff;
            border-right: 1px solid #e5edf5;
        }

        .sidebar-card {
            background: white;
            border: 1px solid #e2e8f0;
            padding: 14px;
            border-radius: 12px;
            margin-bottom: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def cargar_datos() -> pd.DataFrame:
    ruta_csv = Path(__file__).with_name("resultados.csv")

    if ruta_csv.exists():
        df = pd.read_csv(ruta_csv)
    else:
        st.warning("No se encontró resultados.csv; se mostrará una vista vacía.")
        df = pd.DataFrame({"resultado": [], "nivel": []})

    if "resultado" not in df.columns:
        df["resultado"] = pd.Series(dtype="object")
    if "nivel" not in df.columns:
        df["nivel"] = pd.Series(dtype="float64")

    return df


def calcular_metricas(df: pd.DataFrame) -> tuple[int, int, int, float]:
    total = int(len(df))
    aciertos = int(len(df[df["resultado"] == "CORRECTO"]))
    errores = int(len(df[df["resultado"] == "INCORRECTO"]))
    precision = round((aciertos / total) * 100, 2) if total > 0 else 0.0
    return total, aciertos, errores, precision


def obtener_estado(precision: float) -> tuple[str, str, str]:
    if precision >= 85:
        return "🟢 NORMAL", "green", "Rendimiento estable dentro del rango esperado."
    if precision >= 60:
        return "🟡 LEVE ALTERACIÓN", "orange", "Se recomienda seguimiento y refuerzo progresivo."
    return "🔴 RIESGO COGNITIVO", "red", "Se recomienda valoración clínica más detallada."


def render_header() -> None:
    st.markdown("<div class='main-title'>🧠 NeuroCognitive Memory Assessment System</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='subtitle'>Evaluación clínica de memoria auditiva mediante MFCC + DTW</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='info-pill'>📅 Fecha de evaluación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>",
        unsafe_allow_html=True,
    )


def render_kpis(total: int, aciertos: int, errores: int, precision: float) -> None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📋 Evaluaciones", total)
    col2.metric("✅ Correctas", aciertos)
    col3.metric("⚠️ Errores", errores)
    col4.metric("🎯 Precisión", f"{precision:.2f}%")


def render_estado(precision: float) -> None:
    estado, color, recomendacion = obtener_estado(precision)
    st.markdown("<div class='section-title'>🧬 Estado neurocognitivo</div>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class='card'>
            <b>Diagnóstico estimado:</b> <span style='color:{color}; font-weight:700'>{estado}</span><br>
            <b>Interpretación:</b> Basado en desempeño de memoria auditiva y consistencia de patrones MFCC + DTW<br>
            <b>Recomendación:</b> {recomendacion}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_graficos(df: pd.DataFrame) -> None:
    st.markdown("<div class='section-title'>📊 Análisis de respuestas</div>", unsafe_allow_html=True)
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(8, 4))
    counts = df["resultado"].value_counts()
    colors = ["#2e8b57", "#dc2626"]
    counts.plot(kind="bar", ax=ax, color=colors[: len(counts)])
    ax.set_title("Distribución de resultados clínicos")
    ax.set_ylabel("Frecuencia")
    ax.set_xlabel("Resultado")
    ax.tick_params(axis="x", rotation=0)
    st.pyplot(fig)

    if "nivel" in df.columns and not df["nivel"].dropna().empty:
        st.markdown("<div class='section-title'>📈 Progresión cognitiva</div>", unsafe_allow_html=True)
        fig2, ax2 = plt.subplots(figsize=(8, 4))
        ax2.plot(df["nivel"], marker="o", linewidth=2.2, color="#4c7bd9")
        ax2.set_title("Evolución de dificultad")
        ax2.set_ylabel("Nivel alcanzado")
        ax2.set_xlabel("Evaluación")
        st.pyplot(fig2)


def render_historial(df: pd.DataFrame) -> None:
    st.markdown("<div class='section-title'>📋 Registro de evaluaciones</div>", unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_sidebar(total: int, precision: float) -> None:
    st.sidebar.title("🧾 Ficha del paciente")
    st.sidebar.markdown(
        """
        <div class='sidebar-card'>
            <b>Paciente:</b> Evaluación anónima<br>
            <b>Sistema:</b> NeuroMemory v1.0<br>
            <b>Método:</b> MFCC + DTW
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.divider()
    st.sidebar.metric("Precisión global", f"{precision:.1f}%")
    st.sidebar.metric("Total evaluaciones", total)


def main() -> None:
    configurar_pagina()
    aplicar_estilo()
    render_header()

    df = cargar_datos()
    total, aciertos, errores, precision = calcular_metricas(df)

    render_kpis(total, aciertos, errores, precision)
    st.divider()
    render_estado(precision)
    st.divider()
    render_graficos(df)
    st.divider()
    render_historial(df)
    render_sidebar(total, precision)


if __name__ == "__main__":
    main()
