"""
Carga datos desde SQLite (fuente principal), Google Sheets o Excel como fallback.
"""
import pandas as pd
import os
from dotenv import load_dotenv
from utils.database import cargar_notas_df, init_db

load_dotenv()

LOCAL_PATH = "data/notas.xlsx"


def cargar_datos() -> pd.DataFrame:
    """Carga desde SQLite. Si Google Sheets está configurado, sincroniza primero."""
    sheet_id = os.getenv("GOOGLE_SHEET_ID", "").strip()

    if sheet_id:
        try:
            return _cargar_google_sheets(sheet_id)
        except Exception as e:
            print(f"Google Sheets no disponible ({e}), usando SQLite.")

    return cargar_notas_df()


def _cargar_excel() -> pd.DataFrame:
    if not os.path.exists(LOCAL_PATH):
        raise FileNotFoundError(
            f"No se encontró {LOCAL_PATH}. Ejecuta: python generate_data.py"
        )
    return pd.read_excel(LOCAL_PATH, sheet_name="Notas_Detalle")


def _cargar_google_sheets(sheet_id: str) -> pd.DataFrame:
    import gspread

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    gc = gspread.oauth(
        credentials_filename="credentials.json",
        authorized_user_filename="token.json",
        scopes=scopes,
    )
    sh = gc.open_by_key(sheet_id)
    ws = sh.worksheet("Notas_Detalle")
    data = ws.get_all_records()
    return pd.DataFrame(data)


def calcular_stats_clase(df: pd.DataFrame) -> dict:
    media_general = df["Nota_Trimestre"].mean()

    # Medias por alumno para clasificar
    media_alumno = df.groupby("Alumno")["Nota_Trimestre"].mean()

    # Medias por trimestre (clase entera)
    media_trim = df.groupby("Trimestre")["Nota_Trimestre"].mean()

    # Mejores y peores asignaturas
    media_asig = df.groupby("Asignatura")["Nota_Trimestre"].mean().sort_values(ascending=False)

    return {
        "media_general": media_general,
        "total": df["Alumno"].nunique(),
        "en_riesgo": int((media_alumno < 5).sum()),
        "destacados": int((media_alumno >= 8.5).sum()),
        "media_t1": float(media_trim.get(1, 0)),
        "media_t2": float(media_trim.get(2, 0)),
        "media_t3": float(media_trim.get(3, 0)),
        "top_asignaturas": media_asig.head(3).index.tolist(),
        "bottom_asignaturas": media_asig.tail(3).index.tolist(),
        "media_por_asignatura": media_asig.to_dict(),
    }


def calcular_stats_alumno(df: pd.DataFrame, nombre: str) -> dict:
    df_a = df[df["Alumno"] == nombre]
    media_general = df_a["Nota_Trimestre"].mean()

    notas = {}
    for asig in df_a["Asignatura"].unique():
        df_asig = df_a[df_a["Asignatura"] == asig]
        notas[asig] = {
            "T1": float(df_asig[df_asig["Trimestre"] == 1]["Nota_Trimestre"].values[0]) if len(df_asig[df_asig["Trimestre"] == 1]) > 0 else 0,
            "T2": float(df_asig[df_asig["Trimestre"] == 2]["Nota_Trimestre"].values[0]) if len(df_asig[df_asig["Trimestre"] == 2]) > 0 else 0,
            "T3": float(df_asig[df_asig["Trimestre"] == 3]["Nota_Trimestre"].values[0]) if len(df_asig[df_asig["Trimestre"] == 3]) > 0 else 0,
            "media": round(df_asig["Nota_Trimestre"].mean(), 2),
        }

    media_por_asig = {k: v["media"] for k, v in notas.items()}
    mejor = max(media_por_asig, key=media_por_asig.get)
    peor = min(media_por_asig, key=media_por_asig.get)

    return {
        "nombre": nombre,
        "media_general": float(media_general),
        "notas": notas,
        "mejor_asignatura": mejor,
        "peor_asignatura": peor,
    }
