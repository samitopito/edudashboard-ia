"""
Genera datos realistas de 4 clases de bachillerato con exámenes individuales.
Clases: 1ºA, 1ºB, 2ºA, 2ºB — ~20-22 alumnos cada una
Exámenes: 2 examenes + 2 controles + 1 trabajo + participación por trimestre y asignatura
"""
import random
import pandas as pd
import os
from datetime import date, timedelta

random.seed(2025)

# ── Clases ──────────────────────────────────────────────────────────────────
CLASES = {
    "1A": {
        "nombre": "1º Bachillerato A",
        "asignaturas": ["Lengua", "Matemáticas I", "Inglés", "Historia del Mundo", "Filosofía", "Física y Química", "Ed. Física", "Biología"],
    },
    "1B": {
        "nombre": "1º Bachillerato B",
        "asignaturas": ["Lengua", "Matemáticas I", "Inglés", "Historia del Mundo", "Filosofía", "Física y Química", "Ed. Física", "Latín"],
    },
    "2A": {
        "nombre": "2º Bachillerato A",
        "asignaturas": ["Lengua", "Matemáticas II", "Inglés", "Historia de España", "Historia de la Filosofía", "Física", "Química", "Ed. Física"],
    },
    "2B": {
        "nombre": "2º Bachillerato B",
        "asignaturas": ["Lengua", "Matemáticas II", "Inglés", "Historia de España", "Historia de la Filosofía", "Física", "Química", "Arte"],
    },
}

# ── Nombres por clase ────────────────────────────────────────────────────────
ALUMNOS_POR_CLASE = {
    "1A": [
        ("Alejandro", "García"), ("María", "Martínez"), ("Carlos", "López"),
        ("Lucía", "Sánchez"), ("Pablo", "González"), ("Ana", "Fernández"),
        ("Javier", "Pérez"), ("Elena", "Rodríguez"), ("Daniel", "Romero"),
        ("Sara", "Jiménez"), ("Adrián", "Álvarez"), ("Marta", "Torres"),
        ("Sergio", "Navarro"), ("Laura", "Domínguez"), ("Miguel", "Ramos"),
        ("Claudia", "Díaz"), ("David", "Gil"), ("Irene", "Vázquez"),
        ("Rubén", "Serrano"), ("Nuria", "Blanco"), ("Jorge", "Moreno"),
        ("Alba", "Molina"),
    ],
    "1B": [
        ("Iván", "Castro"), ("Patricia", "Ortega"), ("Hugo", "Ruiz"),
        ("Carmen", "Herrera"), ("Tomás", "Vargas"), ("Sofía", "Iglesias"),
        ("Marcos", "Peña"), ("Valeria", "Cano"), ("Óscar", "Cabrera"),
        ("Cristina", "Medina"), ("Andrés", "Guerrero"), ("Paula", "Reyes"),
        ("Roberto", "Cruz"), ("Natalia", "Flores"), ("Fernando", "Mora"),
        ("Beatriz", "Muñoz"), ("Guillermo", "Herrero"), ("Rocío", "León"),
        ("Ignacio", "Marín"), ("Silvia", "Santos"), ("Héctor", "Cortés"),
    ],
    "2A": [
        ("Álvaro", "Rubio"), ("Marina", "Prieto"), ("Raúl", "Pascual"),
        ("Eva", "Calvo"), ("Víctor", "Campos"), ("Cristóbal", "Vega"),
        ("Inés", "Fuentes"), ("Gonzalo", "Carrasco"), ("Pilar", "Aguilar"),
        ("Emilio", "Gutiérrez"), ("Rosa", "Ortiz"), ("Antonio", "Ríos"),
        ("Verónica", "Gallego"), ("Luis", "Caballero"), ("Celia", "Nieto"),
        ("Francisco", "Castillo"), ("Rebeca", "Delgado"), ("Juan", "Mendoza"),
        ("Miriam", "Reina"), ("Esteban", "Lara"),
    ],
    "2B": [
        ("Clara", "Ibáñez"), ("Diego", "Alonso"), ("Nerea", "Giménez"),
        ("Borja", "Parra"), ("Leire", "Soler"), ("Unai", "Ferrer"),
        ("Amaia", "Crespo"), ("Jon", "Suárez"), ("Itziar", "Ramos"),
        ("Mikel", "Bravo"), ("Ane", "Molina"), ("Oier", "Santana"),
        ("Garazi", "Núñez"), ("Aitor", "Vera"), ("Maider", "Montes"),
        ("Eneko", "Carrillo"), ("Uxue", "Heredia"), ("Aritz", "Moya"),
        ("Naiara", "Vicente"),
    ],
}

# ── Fechas por trimestre ─────────────────────────────────────────────────────
TRIMESTRES = {
    1: {"inicio": date(2024, 9, 16), "fin": date(2024, 12, 20)},
    2: {"inicio": date(2025, 1, 8),  "fin": date(2025, 3, 28)},
    3: {"inicio": date(2025, 4, 7),  "fin": date(2025, 6, 20)},
}

TIPOS_EXAMEN = {
    "Examen":        {"peso": 0.50, "count": 2, "dificultad": 0.0},
    "Control":       {"peso": 0.20, "count": 2, "dificultad": 0.3},
    "Trabajo":       {"peso": 0.20, "count": 1, "dificultad": -0.5},
    "Participación": {"peso": 0.10, "count": 1, "dificultad": -0.8},
}

DESCRIPCIONES = {
    "Examen": ["Examen trimestral", "Examen de unidad", "Prueba escrita", "Examen de contenidos"],
    "Control": ["Control de lectura", "Control rápido", "Prueba corta", "Test de conceptos"],
    "Trabajo": ["Trabajo en grupo", "Proyecto individual", "Trabajo de investigación", "Presentación oral"],
    "Participación": ["Nota de participación", "Actitud en clase", "Intervenciones en debate"],
}


def fecha_aleatoria(trimestre: int) -> str:
    t = TRIMESTRES[trimestre]
    delta = (t["fin"] - t["inicio"]).days
    return (t["inicio"] + timedelta(days=random.randint(5, delta - 5))).strftime("%d/%m/%Y")


def nota_aleatoria(media: float, sigma: float = 1.2) -> float:
    return round(max(1.0, min(10.0, random.gauss(media, sigma))), 1)


def generar_perfil(asignaturas: list) -> dict:
    """Perfil académico: media base + variación por asignatura."""
    base = random.gauss(6.0, 1.6)
    # Algunos alumnos tienen tendencia de mejora, otros de bajada
    tendencia = random.uniform(-0.4, 0.6)
    perfil = {}
    for asig in asignaturas:
        perfil[asig] = {
            "media": max(2.0, min(9.5, random.gauss(base, 1.0))),
            "tendencia": tendencia + random.uniform(-0.2, 0.2),
        }
    return perfil


def generar_clase(clase_id: str) -> pd.DataFrame:
    clase_info = CLASES[clase_id]
    alumnos = ALUMNOS_POR_CLASE[clase_id]
    asignaturas = clase_info["asignaturas"]
    filas = []

    for nombre, apellido in alumnos:
        alumno_str = f"{nombre} {apellido}"
        perfil = generar_perfil(asignaturas)

        for asig in asignaturas:
            media_asig = perfil[asig]["media"]
            tendencia = perfil[asig]["tendencia"]

            for trimestre in [1, 2, 3]:
                mejora_trim = tendencia * (trimestre - 1)
                media_trim = media_asig + mejora_trim

                for tipo, cfg in TIPOS_EXAMEN.items():
                    for _ in range(cfg["count"]):
                        nota = nota_aleatoria(media_trim + cfg["dificultad"], sigma=1.1)
                        desc = random.choice(DESCRIPCIONES[tipo])
                        if tipo in ("Examen", "Control"):
                            desc = f"{desc} — {asig}"

                        filas.append({
                            "Clase":       clase_id,
                            "Clase_Nombre": clase_info["nombre"],
                            "Alumno":      alumno_str,
                            "Nombre":      nombre,
                            "Apellido":    apellido,
                            "Asignatura":  asig,
                            "Trimestre":   trimestre,
                            "Tipo":        tipo,
                            "Fecha":       fecha_aleatoria(trimestre),
                            "Nota":        nota,
                            "Nota_Max":    10,
                            "Descripcion": desc,
                        })

    return pd.DataFrame(filas)


def calcular_nota_trimestre(df_clase: pd.DataFrame) -> pd.DataFrame:
    """Añade columna Nota_Trimestre ponderada por tipo."""
    pesos = {t: cfg["peso"] for t, cfg in TIPOS_EXAMEN.items()}

    def nota_pond(grupo):
        total_peso = 0
        total_nota = 0
        for tipo, peso in pesos.items():
            notas_tipo = grupo[grupo["Tipo"] == tipo]["Nota"]
            if len(notas_tipo) > 0:
                total_nota += notas_tipo.mean() * peso
                total_peso += peso
        return round(total_nota / total_peso, 2) if total_peso > 0 else 0

    trim_notas = (
        df_clase.groupby(["Alumno", "Asignatura", "Trimestre"])
        .apply(nota_pond, include_groups=False)
        .reset_index()
        .rename(columns={0: "Nota_Trimestre"})
    )
    return df_clase.merge(trim_notas, on=["Alumno", "Asignatura", "Trimestre"])


def guardar_todo(dfs: dict):
    os.makedirs("data", exist_ok=True)

    # JSON por clase para el dashboard
    resumen_clases = []
    for clase_id, df in dfs.items():
        clase_nombre = CLASES[clase_id]["nombre"]

        # JSON de exámenes de la clase
        df.to_json(f"data/{clase_id}_examenes.json", orient="records", force_ascii=False, indent=2)

        # Resumen trimestral por alumno/asignatura (compatible con lib/data.ts)
        pivot = df.drop_duplicates(["Alumno", "Asignatura", "Trimestre"])[
            ["Alumno", "Nombre", "Apellido", "Asignatura", "Trimestre", "Nota_Trimestre"]
        ]
        pivot.to_json(f"data/{clase_id}_notas.json", orient="records", force_ascii=False, indent=2)

        # Stats de la clase
        media = df.drop_duplicates(["Alumno", "Asignatura", "Trimestre"])["Nota_Trimestre"].mean()
        resumen_clases.append({
            "id": clase_id,
            "nombre": clase_nombre,
            "alumnos": df["Alumno"].nunique(),
            "asignaturas": df["Asignatura"].nunique(),
            "media_general": round(media, 2),
        })

    # Índice de clases
    pd.DataFrame(resumen_clases).to_json("data/clases.json", orient="records", force_ascii=False, indent=2)

    # Excel con una hoja por clase
    with pd.ExcelWriter("data/notas_v2.xlsx", engine="openpyxl") as writer:
        for clase_id, df in dfs.items():
            df.to_excel(writer, sheet_name=CLASES[clase_id]["nombre"][:31], index=False)

    print("Archivos generados:")
    for clase_id in dfs:
        print(f"  data/{clase_id}_examenes.json")
        print(f"  data/{clase_id}_notas.json")
    print("  data/clases.json")
    print("  data/notas_v2.xlsx")


if __name__ == "__main__":
    print("Generando datos de 4 clases...")
    dfs = {}
    for clase_id in CLASES:
        print(f"  Generando {CLASES[clase_id]['nombre']}...")
        df = generar_clase(clase_id)
        df = calcular_nota_trimestre(df)
        dfs[clase_id] = df
        n_alumnos = df["Alumno"].nunique()
        n_registros = len(df)
        print(f"    {n_alumnos} alumnos, {n_registros} registros de evaluación")

    guardar_todo(dfs)

    total = sum(len(d) for d in dfs.values())
    print(f"\nTotal: {total} registros en 4 clases")
    print("Listo. Ejecuta upload_sheets_v2.py para subir a Google Sheets.")
