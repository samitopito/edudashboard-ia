"""
Sube los datos de 4 clases al Google Sheet.
Cada clase = una hoja separada con exámenes individuales.
Requiere token.json (ya autorizado)
"""
import json
import pandas as pd
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv
import os

load_dotenv()

SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
TOKEN    = "token.json"
SCOPES   = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]

CLASES = {
    "1A": "1º Bach A",
    "1B": "1º Bach B",
    "2A": "2º Bach A",
    "2B": "2º Bach B",
}

COLOR_CABECERA = {"red": 0.125, "green": 0.192, "blue": 0.329}  # #203154


def get_service():
    creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    return build("sheets", "v4", credentials=creds)


def get_sheet_id(service, titulo):
    meta = service.spreadsheets().get(spreadsheetId=SHEET_ID).execute()
    for s in meta["sheets"]:
        if s["properties"]["title"] == titulo:
            return s["properties"]["sheetId"]
    return None


def crear_hoja_si_no_existe(service, titulo):
    if get_sheet_id(service, titulo) is None:
        body = {"requests": [{"addSheet": {"properties": {"title": titulo}}}]}
        service.spreadsheets().batchUpdate(spreadsheetId=SHEET_ID, body=body).execute()
        print(f"  Hoja creada: {titulo}")


def subir_datos(service, titulo, df):
    valores = [df.columns.tolist()] + [
        [str(v) if isinstance(v, str) else (round(v, 2) if isinstance(v, float) else v)
         for v in row]
        for row in df.values.tolist()
    ]
    service.spreadsheets().values().clear(
        spreadsheetId=SHEET_ID, range=f"{titulo}!A:Z"
    ).execute()
    service.spreadsheets().values().update(
        spreadsheetId=SHEET_ID,
        range=f"{titulo}!A1",
        valueInputOption="USER_ENTERED",
        body={"values": valores},
    ).execute()
    print(f"  {titulo}: {len(df)} filas subidas")


def formatear_hoja(service, titulo):
    sheet_id = get_sheet_id(service, titulo)
    if sheet_id is None:
        return
    requests = [
        {
            "repeatCell": {
                "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 1},
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": COLOR_CABECERA,
                        "textFormat": {
                            "bold": True,
                            "foregroundColor": {"red": 1, "green": 1, "blue": 1},
                            "fontSize": 10,
                        },
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat)",
            }
        },
        {
            "autoResizeDimensions": {
                "dimensions": {
                    "sheetId": sheet_id,
                    "dimension": "COLUMNS",
                    "startIndex": 0,
                    "endIndex": 15,
                }
            }
        },
        {
            "updateSheetProperties": {
                "properties": {"sheetId": sheet_id, "gridProperties": {"frozenRowCount": 1}},
                "fields": "gridProperties.frozenRowCount",
            }
        },
    ]
    service.spreadsheets().batchUpdate(
        spreadsheetId=SHEET_ID, body={"requests": requests}
    ).execute()


def main():
    if not SHEET_ID:
        print("ERROR: GOOGLE_SHEET_ID no está en .env")
        return

    service = get_service()
    print(f"Sheet: https://docs.google.com/spreadsheets/d/{SHEET_ID}\n")

    for clase_id, titulo in CLASES.items():
        json_path = f"data/{clase_id}_examenes.json"
        if not os.path.exists(json_path):
            print(f"  SKIP {titulo} — archivo no encontrado: {json_path}")
            continue

        df = pd.read_json(json_path)
        # Columnas a subir (sin redundantes)
        cols = ["Alumno", "Asignatura", "Trimestre", "Tipo", "Fecha", "Nota", "Nota_Max", "Descripcion", "Nota_Trimestre"]
        df = df[[c for c in cols if c in df.columns]]

        crear_hoja_si_no_existe(service, titulo)
        subir_datos(service, titulo, df)
        formatear_hoja(service, titulo)

    # Hoja índice de clases
    clases_json = "data/clases.json"
    if os.path.exists(clases_json):
        df_clases = pd.read_json(clases_json)
        crear_hoja_si_no_existe(service, "Resumen_Centro")
        subir_datos(service, "Resumen_Centro", df_clases)
        formatear_hoja(service, "Resumen_Centro")

    print(f"\nListo. Sheet actualizado.")
    print(f"https://docs.google.com/spreadsheets/d/{SHEET_ID}")


if __name__ == "__main__":
    main()
