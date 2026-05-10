"""
Genera datos simulados de 25 alumnos de bachillerato
y los sube a Google Sheets (opcional) o guarda en Excel local.
"""
import random
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

random.seed(42)

NOMBRES = [
    "Alejandro", "María", "Carlos", "Lucía", "Pablo", "Ana", "Javier", "Elena",
    "Daniel", "Sara", "Adrián", "Marta", "Sergio", "Laura", "Miguel", "Claudia",
    "David", "Irene", "Rubén", "Nuria", "Jorge", "Alba", "Iván", "Patricia", "Hugo"
]

APELLIDOS = [
    "García", "Martínez", "López", "Sánchez", "González", "Fernández", "Pérez",
    "Rodríguez", "Romero", "Jiménez", "Álvarez", "Torres", "Navarro", "Domínguez",
    "Ramos", "Díaz", "Gil", "Vázquez", "Serrano", "Blanco", "Moreno", "Molina",
    "Castro", "Ortega", "Ruiz"
]

ASIGNATURAS = [
    "Lengua",
    "Matemáticas",
    "Inglés",
    "Historia",
    "Filosofía",
    "Física",
    "Química",
    "Ed. Física",
]

def nota_aleatoria(media: float, desviacion: float = 1.5) -> float:
    nota = random.gauss(media, desviacion)
    return round(max(1.0, min(10.0, nota)), 1)

def generar_perfil_alumno():
    """Cada alumno tiene una media base y variación por asignatura."""
    media_global = random.gauss(5.8, 1.8)
    return {
        asig: random.gauss(media_global, 1.2)
        for asig in ASIGNATURAS
    }

def generar_datos():
    alumnos = []
    apellidos_usados = list(APELLIDOS)
    random.shuffle(apellidos_usados)

    for i, nombre in enumerate(NOMBRES):
        apellido = apellidos_usados[i]
        perfil = generar_perfil_alumno()

        for asig in ASIGNATURAS:
            media_asig = perfil[asig]
            # Tendencia: T3 suele mejorar un poco respecto a T1
            for trimestre in [1, 2, 3]:
                mejora = (trimestre - 1) * random.uniform(-0.3, 0.5)
                examen   = nota_aleatoria(media_asig + mejora)
                trabajo  = nota_aleatoria(media_asig + mejora + 0.3)
                participacion = nota_aleatoria(media_asig + mejora + 0.5)
                nota_trim = round(examen * 0.6 + trabajo * 0.3 + participacion * 0.1, 2)

                alumnos.append({
                    "ID": i + 1,
                    "Alumno": f"{nombre} {apellido}",
                    "Nombre": nombre,
                    "Apellido": apellido,
                    "Asignatura": asig,
                    "Trimestre": trimestre,
                    "Examen": examen,
                    "Trabajo": trabajo,
                    "Participacion": participacion,
                    "Nota_Trimestre": nota_trim,
                })

    df = pd.DataFrame(alumnos)

    # Calcular nota final por alumno y asignatura
    media_final = (
        df.groupby(["ID", "Alumno", "Asignatura"])["Nota_Trimestre"]
        .mean()
        .round(2)
        .reset_index()
        .rename(columns={"Nota_Trimestre": "Nota_Final"})
    )
    df = df.merge(media_final, on=["ID", "Alumno", "Asignatura"])
    return df


def guardar_excel(df: pd.DataFrame, path: str = "data/notas.xlsx"):
    os.makedirs("data", exist_ok=True)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Hoja principal: todos los datos
        df.to_excel(writer, sheet_name="Notas_Detalle", index=False)

        # Hoja resumen: una fila por alumno/asignatura con las tres notas trimestrales
        pivot = df.pivot_table(
            index=["ID", "Alumno", "Asignatura"],
            columns="Trimestre",
            values="Nota_Trimestre",
            aggfunc="first"
        ).round(2)
        pivot.columns = ["T1", "T2", "T3"]
        pivot["Media_Final"] = pivot[["T1", "T2", "T3"]].mean(axis=1).round(2)
        pivot = pivot.reset_index()
        pivot.to_excel(writer, sheet_name="Resumen", index=False)

        # Hoja alumnos con media general
        media_alumno = (
            df.groupby(["ID", "Alumno"])["Nota_Trimestre"]
            .mean()
            .round(2)
            .reset_index()
            .rename(columns={"Nota_Trimestre": "Media_General"})
        )
        media_alumno["Estado"] = media_alumno["Media_General"].apply(
            lambda x: "Excelente" if x >= 8.5 else ("Notable" if x >= 7 else ("Aprobado" if x >= 5 else "Suspenso"))
        )
        media_alumno.to_excel(writer, sheet_name="Alumnos", index=False)

    print(f"Excel guardado en {path}")
    return path


def subir_a_google_sheets(df: pd.DataFrame):
    """Sube los datos a Google Sheets si hay credenciales disponibles."""
    try:
        import gspread
        from google.oauth2.service_account import Credentials

        creds_path = "credentials.json"
        if not os.path.exists(creds_path):
            print("No se encontró credentials.json — usando solo datos locales.")
            return None

        scopes = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        gc = gspread.authorize(creds)

        sheet_id = os.getenv("GOOGLE_SHEET_ID")
        if sheet_id:
            sh = gc.open_by_key(sheet_id)
        else:
            sh = gc.create("EduDashboard - Datos")
            sh.share(None, perm_type="anyone", role="reader")
            print(f"Google Sheet creado: {sh.url}")

        # Subir hoja de notas
        worksheet = sh.get_worksheet(0)
        worksheet.update_title("Notas_Detalle")
        worksheet.clear()
        worksheet.update([df.columns.tolist()] + df.values.tolist())

        print(f"Datos subidos a Google Sheets: {sh.url}")
        return sh.url

    except Exception as e:
        print(f"Google Sheets no disponible: {e}")
        return None


if __name__ == "__main__":
    print("Generando datos de 25 alumnos...")
    df = generar_datos()
    path = guardar_excel(df)
    print(f"Total registros: {len(df)}")
    print(f"Alumnos: {df['Alumno'].nunique()}")
    print(f"Asignaturas: {df['Asignatura'].nunique()}")
    url = subir_a_google_sheets(df)
    if url:
        print(f"Sheet URL: {url}")
    print("Listo.")
