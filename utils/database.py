"""
Capa de persistencia SQLite para EduDashboard.
Inicializa el esquema y migra datos desde Excel si la BD no existe.
"""
import sqlite3
import os
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "edudashboard.db")
EXCEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "notas.xlsx")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Crea las tablas si no existen y migra datos desde Excel en el primer arranque."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS alumnos (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS asignaturas (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS notas (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            alumno_id      INTEGER NOT NULL REFERENCES alumnos(id),
            asignatura_id  INTEGER NOT NULL REFERENCES asignaturas(id),
            trimestre      INTEGER NOT NULL CHECK(trimestre IN (1, 2, 3)),
            examen         REAL,
            trabajo        REAL,
            participacion  REAL,
            nota_trimestre REAL NOT NULL
        );
    """)
    conn.commit()

    # Migrar desde Excel solo si la BD está vacía
    cursor.execute("SELECT COUNT(*) FROM notas")
    if cursor.fetchone()[0] == 0 and os.path.exists(EXCEL_PATH):
        _importar_desde_excel(conn)

    conn.close()


def _importar_desde_excel(conn: sqlite3.Connection):
    df = pd.read_excel(EXCEL_PATH, sheet_name="Notas_Detalle")
    cursor = conn.cursor()

    for alumno in df["Alumno"].unique():
        cursor.execute("INSERT OR IGNORE INTO alumnos (nombre) VALUES (?)", (alumno,))

    for asig in df["Asignatura"].unique():
        cursor.execute("INSERT OR IGNORE INTO asignaturas (nombre) VALUES (?)", (asig,))

    for _, row in df.iterrows():
        cursor.execute("SELECT id FROM alumnos WHERE nombre = ?", (row["Alumno"],))
        alumno_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM asignaturas WHERE nombre = ?", (row["Asignatura"],))
        asig_id = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO notas (alumno_id, asignatura_id, trimestre, examen, trabajo, participacion, nota_trimestre)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            alumno_id,
            asig_id,
            int(row["Trimestre"]),
            float(row.get("Examen", 0) or 0),
            float(row.get("Trabajo", 0) or 0),
            float(row.get("Participación", 0) or 0),
            float(row["Nota_Trimestre"]),
        ))

    conn.commit()
    print(f"Migración completada: {len(df)} registros importados desde Excel.")


def cargar_notas_df() -> pd.DataFrame:
    """Devuelve todas las notas como DataFrame con columnas compatibles con el resto de la app."""
    init_db()
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT
            a.nombre  AS Alumno,
            s.nombre  AS Asignatura,
            n.trimestre    AS Trimestre,
            n.examen       AS Examen,
            n.trabajo      AS Trabajo,
            n.participacion AS Participación,
            n.nota_trimestre AS Nota_Trimestre
        FROM notas n
        JOIN alumnos    a ON n.alumno_id     = a.id
        JOIN asignaturas s ON n.asignatura_id = s.id
        ORDER BY a.nombre, s.nombre, n.trimestre
    """, conn)
    conn.close()
    return df
