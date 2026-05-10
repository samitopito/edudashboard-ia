"""
Conecta con Google Sheets via OAuth CLI (sin navegador).
Te da un enlace — lo abres, autorizas, copias el código y lo pegas aquí.
"""
import gspread
import pandas as pd
import os
import json
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from dotenv import load_dotenv

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

TOKEN_FILE = "token.json"
CREDS_FILE = "credentials.json"


def autenticar() -> Credentials:
    """Autentica por consola: te da URL, pegas el código."""
    creds = None

    # Si ya hay token guardado, reutilizarlo
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, SCOPES)
            # Modo consola: muestra URL y pide código
            creds = flow.run_local_server(port=0, open_browser=True)

        # Guardar token para próximas veces
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
        print(f"Token guardado en {TOKEN_FILE}")

    return creds


def conectar(creds: Credentials) -> gspread.Client:
    import google.auth.transport.requests
    authed_session = google.auth.transport.requests.AuthorizedSession(creds)
    gc = gspread.Client(auth=creds)
    gc.session = authed_session
    return gc


def crear_sheet(gc: gspread.Client) -> gspread.Spreadsheet:
    sh = gc.create("EduDashboard IA — IES Ocho de Marzo")
    sh.share(None, perm_type="anyone", role="writer")
    print(f"Sheet creado: {sh.url}")
    return sh


def poblar_sheet(sh: gspread.Spreadsheet):
    df = pd.read_excel("data/notas.xlsx", sheet_name="Notas_Detalle")
    df_resumen = pd.read_excel("data/notas.xlsx", sheet_name="Resumen")
    df_alumnos = pd.read_excel("data/notas.xlsx", sheet_name="Alumnos")

    # Convertir NaN a string vacío para evitar errores al subir
    df = df.fillna("")
    df_resumen = df_resumen.fillna("")
    df_alumnos = df_alumnos.fillna("")

    # Hoja 1: Notas detalle
    ws1 = sh.get_worksheet(0)
    ws1.update_title("Notas_Detalle")
    ws1.clear()
    data1 = [df.columns.tolist()] + df.values.tolist()
    ws1.update(data1, value_input_option="USER_ENTERED")
    _formato_cabecera(ws1, len(df.columns))
    print(f"  Notas_Detalle: {len(df)} filas")

    # Hoja 2: Resumen
    ws2 = sh.add_worksheet("Resumen", rows=300, cols=20)
    data2 = [df_resumen.columns.tolist()] + df_resumen.values.tolist()
    ws2.update(data2, value_input_option="USER_ENTERED")
    _formato_cabecera(ws2, len(df_resumen.columns))
    print(f"  Resumen: {len(df_resumen)} filas")

    # Hoja 3: Alumnos
    ws3 = sh.add_worksheet("Alumnos", rows=50, cols=10)
    data3 = [df_alumnos.columns.tolist()] + df_alumnos.values.tolist()
    ws3.update(data3, value_input_option="USER_ENTERED")
    _formato_cabecera(ws3, len(df_alumnos.columns))
    print(f"  Alumnos: {len(df_alumnos)} filas")

    return sh.url


def _formato_cabecera(ws: gspread.Worksheet, num_cols: int):
    try:
        end_col = chr(64 + min(num_cols, 26))
        ws.format(f"A1:{end_col}1", {
            "backgroundColor": {"red": 0.18, "green": 0.41, "blue": 0.62},
            "textFormat": {"bold": True, "foregroundColor": {"red": 1.0, "green": 1.0, "blue": 1.0}},
        })
    except Exception as e:
        print(f"  (formato cabecera omitido: {e})")


def actualizar_env(sheet_id: str):
    env_path = ".env"
    if os.path.exists(env_path):
        with open(env_path) as f:
            contenido = f.read()
        if "GOOGLE_SHEET_ID=" in contenido:
            lineas = contenido.splitlines()
            nuevas = [
                f"GOOGLE_SHEET_ID={sheet_id}" if l.startswith("GOOGLE_SHEET_ID=") else l
                for l in lineas
            ]
            with open(env_path, "w") as f:
                f.write("\n".join(nuevas))
        else:
            with open(env_path, "a") as f:
                f.write(f"\nGOOGLE_SHEET_ID={sheet_id}\n")
    print(f".env actualizado: GOOGLE_SHEET_ID={sheet_id}")


if __name__ == "__main__":
    print("=== EduDashboard — Conectando con Google Sheets ===\n")
    print("Se abrirá el navegador para autorizar el acceso.")
    print("Si no se abre, copia la URL que aparezca y pégala en el navegador.\n")

    creds = autenticar()
    gc = conectar(creds)
    print("\nConectado. Creando spreadsheet...")
    sh = crear_sheet(gc)
    print("Subiendo datos...")
    url = poblar_sheet(sh)
    actualizar_env(sh.id)

    print()
    print("=" * 55)
    print(f"LISTO. Sheet URL: {url}")
    print(f"Sheet ID: {sh.id}")
    print()
    print("Ahora ejecuta: streamlit run app.py")
