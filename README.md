# 🧠 CocoLoco

Aplicación web en Streamlit para visualizar resultados de evaluación neurocognitiva con métricas, diagnóstico estimado y gráficos.

## 🚀 Ejecutar localmente

### Opción 1: con uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync
uv run streamlit run streamlit_app.py
```

### Opción 2: con pip

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 📦 Archivos importantes

- [streamlit_app.py](streamlit_app.py): aplicación principal
- [resultados.csv](resultados.csv): datos de ejemplo para mostrar gráficos y métricas
- [requirements.txt](requirements.txt): dependencias necesarias

## ☁️ Publicar en Streamlit Cloud

1. Sube este repositorio a GitHub.
2. En Streamlit Cloud, conecta el repositorio.
3. Selecciona [streamlit_app.py](streamlit_app.py) como archivo principal.
4. Espera a que instale las dependencias desde [requirements.txt](requirements.txt).

