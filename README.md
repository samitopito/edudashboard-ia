# EduDashboard IA

Dashboard interactivo de análisis académico con Inteligencia Artificial.  
Desarrollado para el IES Ocho de Marzo (Cantabria).

## Descripción

Sistema que permite a los tutores visualizar el rendimiento académico de su clase, identificar alumnos en riesgo y generar informes personalizados por alumno usando IA (Claude de Anthropic).

**Funcionalidades:**
- Dashboard de clase: KPIs, evolución trimestral, ranking, distribución de notas
- Perfil individual: radar de asignaturas, evolución, informe IA personalizado
- Análisis IA del estado general de la clase
- Persistencia en SQLite (migración automática desde Excel)
- Sincronización opcional con Google Sheets
- Exportación de informes al vault de Obsidian

## Tecnologías

| Capa | Tecnología |
|------|------------|
| Frontend | Streamlit |
| Visualización | Plotly |
| IA | Claude API (Anthropic) |
| Base de datos | SQLite |
| Datos externos | Google Sheets API |
| Lenguaje | Python 3.10+ |

## Requisitos previos

- Python 3.10 o superior
- pip

## Instalación

```bash
# 1. Clonar el repositorio
git clone <url-del-repositorio>
cd 8DMARZO

# 2. Crear entorno virtual
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env y añadir tu ANTHROPIC_API_KEY
```

## Configuración

Edita el archivo `.env`:

```env
# Obligatorio para informes IA (obtener en console.anthropic.com)
ANTHROPIC_API_KEY=sk-ant-...

# Opcional: ID de Google Sheet con los datos
GOOGLE_SHEET_ID=

# Opcional: ruta al vault de Obsidian para exportar informes
OBSIDIAN_VAULT_PATH=
```

## Ejecución

```bash
# Generar datos de ejemplo (solo la primera vez si no hay Excel)
python generate_data.py

# Arrancar el dashboard
streamlit run app.py
```

La aplicación estará disponible en `http://localhost:8501`.

La base de datos SQLite se crea automáticamente en `data/edudashboard.db` con los datos del Excel en el primer arranque.

## Estructura del proyecto

```
8DMARZO/
├── app.py                  # Aplicación principal Streamlit
├── generate_data.py        # Generador de datos simulados
├── requirements.txt
├── .env.example
├── data/
│   ├── notas.xlsx          # Datos fuente (Excel)
│   └── edudashboard.db     # Base de datos SQLite (generada automáticamente)
└── utils/
    ├── database.py         # Capa de acceso a SQLite
    ├── data_loader.py      # Carga y estadísticas de datos
    ├── ai_insights.py      # Generación de informes con Claude
    └── obsidian_sync.py    # Exportación a Obsidian
```

## Google Sheets (opcional)

Para conectar con Google Sheets:

1. Crear un proyecto en [Google Cloud Console](https://console.cloud.google.com)
2. Activar las APIs: Google Sheets API y Google Drive API
3. Descargar `credentials.json` y colocarlo en la raíz del proyecto
4. Ejecutar `python setup_google_sheets.py` (autenticación OAuth)
5. Añadir el `GOOGLE_SHEET_ID` al archivo `.env`
