import streamlit as st
import pandas as pd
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
    if "colores_correctos" not in df.columns:
        df["colores_correctos"] = pd.Series(dtype="float64")
    if "total_colores" not in df.columns:
        df["total_colores"] = pd.Series(dtype="float64")
    if "tiempo_reaccion_segundos" not in df.columns and "tiempo_reaccion" not in df.columns:
        df["tiempo_reaccion_segundos"] = pd.Series(dtype="float64")

    return df


def calcular_metricas(df: pd.DataFrame) -> tuple[int, int, int, float, float, float]:
    total = int(len(df))
    aciertos = int(len(df[df["resultado"] == "CORRECTO"]))
    errores = int(len(df[df["resultado"] == "INCORRECTO"]))

    if "colores_correctos" in df.columns and "total_colores" in df.columns:
        colores_correctos = pd.to_numeric(df["colores_correctos"], errors="coerce")
        total_colores = pd.to_numeric(df["total_colores"], errors="coerce")
        valid = pd.notna(colores_correctos) & pd.notna(total_colores) & (total_colores > 0)
        if valid.any():
            precision = round((colores_correctos[valid].sum() / total_colores[valid].sum()) * 100, 2)
        else:
            precision = round((aciertos / total) * 100, 2) if total > 0 else 0.0
    else:
        precision = round((aciertos / total) * 100, 2) if total > 0 else 0.0

    reaction_col = "tiempo_reaccion_segundos" if "tiempo_reaccion_segundos" in df.columns else "tiempo_reaccion" if "tiempo_reaccion" in df.columns else None
    if reaction_col is not None:
        tiempos = pd.to_numeric(df[reaction_col], errors="coerce").dropna()
        tiempo_reaccion = round(float(tiempos.mean()), 2) if not tiempos.empty else 0.0
    else:
        tiempo_reaccion = 0.0

    penalizacion_errores = errores * 10
    penalizacion_demora = max(0.0, (tiempo_reaccion - 2.0) * 2.0)
    puntaje_total = round(precision - penalizacion_errores - penalizacion_demora, 2)

    return total, aciertos, errores, precision, tiempo_reaccion, puntaje_total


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


def render_kpis(total: int, aciertos: int, errores: int, precision: float, tiempo_reaccion: float, puntaje_total: float) -> None:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📋 Evaluaciones", total)
    col2.metric("✅ Correctas", aciertos)
    col3.metric("⚠️ Errores", errores)
    col4.metric("🎯 Precisión", f"{precision:.2f}%")

    col5, col6 = st.columns(2)
    col5.metric("⏱️ Tiempo de reacción", f"{tiempo_reaccion:.2f} s")
    col6.metric("🏁 Puntaje total", f"{puntaje_total:.2f}")


def render_estado(precision: float) -> None:
    estado, color, recomendacion = obtener_estado(precision)
    st.markdown("<div class='section-title'>🧬 Estado neurocognitivo</div>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class='card'>
            <b>Diagnóstico estimado:</b> <span style='color:{color}; font-weight:700'>{estado}</span><br>
            <b>Precisión:</b> colores correctos en orden / total de colores × 100<br>
            <b>Tiempo de reacción:</b> tiempo desde que termina el estímulo hasta que inicia la respuesta verbal<br>
            <b>Puntaje total:</b> precisión menos penalización por errores y demora<br>
            <b>Recomendación:</b> {recomendacion}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_graficos(df: pd.DataFrame) -> None:
    st.markdown("<div class='section-title'>📊 Análisis de respuestas</div>", unsafe_allow_html=True)

    counts = df["resultado"].value_counts().reindex(["CORRECTO", "INCORRECTO"], fill_value=0)
    counts_df = pd.DataFrame({"Frecuencia": counts})
    st.bar_chart(counts_df, use_container_width=True)

    if "nivel" in df.columns and not df["nivel"].dropna().empty:
        st.markdown("<div class='section-title'>📈 Progresión cognitiva</div>", unsafe_allow_html=True)
        nivel_series = df["nivel"].dropna()
        st.line_chart(nivel_series, use_container_width=True)


def render_historial(df: pd.DataFrame) -> None:
    st.markdown("<div class='section-title'>📋 Registro de evaluaciones</div>", unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_sidebar(total: int, precision: float, tiempo_reaccion: float, puntaje_total: float) -> None:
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
    st.sidebar.metric("Tiempo de reacción", f"{tiempo_reaccion:.2f} s")
    st.sidebar.metric("Puntaje total", f"{puntaje_total:.2f}")
    st.sidebar.metric("Total evaluaciones", total)


def main() -> None:
    configurar_pagina()
    aplicar_estilo()
    render_header()

    df = cargar_datos()
    total, aciertos, errores, precision, tiempo_reaccion, puntaje_total = calcular_metricas(df)

    render_kpis(total, aciertos, errores, precision, tiempo_reaccion, puntaje_total)
    st.divider()
    render_estado(precision)
    st.divider()
    render_graficos(df)
    st.divider()
    render_historial(df)
    render_sidebar(total, precision, tiempo_reaccion, puntaje_total)


if __name__ == "__main__":
    main()
