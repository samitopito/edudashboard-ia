"""
Sube todos los datos al Google Sheet ya creado.
Requiere token.json (generado por auth_google.py)
"""
import pandas as pd
import json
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

def subir_hoja(service, nombre_hoja, df, sheet_gid=None):
    """Sube un DataFrame a una hoja del spreadsheet."""
    valores = [df.columns.tolist()] + df.fillna("").values.tolist()
    # Convertir a strings seguros
    valores = [[str(v) if not isinstance(v, (int, float)) else round(v, 2) if isinstance(v, float) else v
                for v in row] for row in valores]

    # Verificar si la hoja existe, si no crearla
    meta = service.spreadsheets().get(spreadsheetId=SHEET_ID).execute()
    hojas_existentes = [s["properties"]["title"] for s in meta["sheets"]]

    if nombre_hoja not in hojas_existentes:
        body = {"requests": [{"addSheet": {"properties": {"title": nombre_hoja}}}]}
        service.spreadsheets().batchUpdate(spreadsheetId=SHEET_ID, body=body).execute()

    rango = f"{nombre_hoja}!A1"
    service.spreadsheets().values().update(
        spreadsheetId=SHEET_ID,
        range=rango,
        valueInputOption="USER_ENTERED",
        body={"values": valores},
    ).execute()
    print(f"  ✓ {nombre_hoja}: {len(df)} filas")


def formatear_cabeceras(service, nombre_hoja):
    """Cabecera azul IES + negrita."""
    meta = service.spreadsheets().get(spreadsheetId=SHEET_ID).execute()
    sheet_id = next(
        s["properties"]["sheetId"]
        for s in meta["sheets"]
        if s["properties"]["title"] == nombre_hoja
    )
    requests = [{
        "repeatCell": {
            "range": {"sheetId": sheet_id, "startRowIndex": 0, "endRowIndex": 1},
            "cell": {
                "userEnteredFormat": {
                    "backgroundColor": {"red": 0.125, "green": 0.192, "blue": 0.329},
                    "textFormat": {
                        "bold": True,
                        "foregroundColor": {"red": 1, "green": 1, "blue": 1},
                        "fontSize": 11,
                    },
                }
            },
            "fields": "userEnteredFormat(backgroundColor,textFormat)",
        }
    }, {
        "autoResizeDimensions": {
            "dimensions": {"sheetId": sheet_id, "dimension": "COLUMNS", "startIndex": 0, "endIndex": 15}
        }
    }]
    service.spreadsheets().batchUpdate(spreadsheetId=SHEET_ID, body={"requests": requests}).execute()


def main():
    creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    service = build("sheets", "v4", credentials=creds)

    df_detalle = pd.read_excel("data/notas.xlsx", sheet_name="Notas_Detalle")
    df_resumen = pd.read_excel("data/notas.xlsx", sheet_name="Resumen")
    df_alumnos = pd.read_excel("data/notas.xlsx", sheet_name="Alumnos")

    # Renombrar Hoja1 → Notas_Detalle
    meta = service.spreadsheets().get(spreadsheetId=SHEET_ID).execute()
    primera_hoja = meta["sheets"][0]
    if primera_hoja["properties"]["title"] == "Hoja 1":
        sheet_id_0 = primera_hoja["properties"]["sheetId"]
        service.spreadsheets().batchUpdate(
            spreadsheetId=SHEET_ID,
            body={"requests": [{"updateSheetProperties": {
                "properties": {"sheetId": sheet_id_0, "title": "Notas_Detalle"},
                "fields": "title"
            }}]}
        ).execute()

    print("Subiendo datos al Google Sheet...")
    subir_hoja(service, "Notas_Detalle", df_detalle)
    subir_hoja(service, "Resumen",       df_resumen)
    subir_hoja(service, "Alumnos",       df_alumnos)

    print("Aplicando formato...")
    for hoja in ["Notas_Detalle", "Resumen", "Alumnos"]:
        formatear_cabeceras(service, hoja)

    print()
    print("=" * 50)
    print(f"Sheet listo: https://docs.google.com/spreadsheets/d/{SHEET_ID}")
    print("El dashboard se actualiza automáticamente.")


if __name__ == "__main__":
    main()
