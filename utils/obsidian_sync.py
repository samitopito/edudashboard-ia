"""
Sincroniza informes y sesiones con el vault de Obsidian.
"""
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

VAULT = os.getenv("OBSIDIAN_VAULT_PATH", "C:/Users/samuel/Desktop/samu")
BASE_PATH = f"{VAULT}/Proyectos/EduDashboard"


def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def guardar_informe_alumno(nombre: str, informe: str, datos: dict):
    """Guarda el informe de un alumno en Obsidian."""
    _ensure_dir(f"{BASE_PATH}/alumnos")
    nombre_archivo = nombre.replace(" ", "_").replace("/", "-")
    path = f"{BASE_PATH}/alumnos/{nombre_archivo}.md"

    fecha = datetime.now().strftime("%Y-%m-%d")
    media = datos.get("media_general", 0)
    mejor = datos.get("mejor_asignatura", "")
    peor = datos.get("peor_asignatura", "")

    contenido = f"""---
nombre: {nombre}
media_general: {media:.1f}
mejor_asignatura: {mejor}
asignatura_refuerzo: {peor}
ultima_actualizacion: {fecha}
tags: [educacion, alumno, bachillerato]
---

# Informe de {nombre}

**Media general:** {media:.1f}/10
**Mejor asignatura:** {mejor}
**A reforzar:** {peor}

## Análisis IA

{informe}

## Notas por asignatura

| Asignatura | T1 | T2 | T3 | Media |
|------------|----|----|----|----|
"""
    for asig, notas in datos.get("notas", {}).items():
        contenido += f"| {asig} | {notas.get('T1','?')} | {notas.get('T2','?')} | {notas.get('T3','?')} | {notas.get('media','?')} |\n"

    contenido += f"\n---\n*Generado el {fecha} por EduDashboard IA*\n"

    with open(path, "w", encoding="utf-8") as f:
        f.write(contenido)

    return path


def guardar_sesion(resumen_clase: str, stats: dict):
    """Guarda el resumen de sesión en Obsidian."""
    _ensure_dir(f"{BASE_PATH}/sesiones")
    fecha = datetime.now().strftime("%Y-%m-%d")
    path = f"{BASE_PATH}/sesiones/{fecha}.md"

    contenido = f"""---
fecha: {fecha}
media_clase: {stats.get('media_general', 0):.1f}
alumnos_riesgo: {stats.get('en_riesgo', 0)}
alumnos_destacados: {stats.get('destacados', 0)}
tags: [educacion, clase, bachillerato, sesion]
---

# Sesión EduDashboard — {fecha}

## Estado de la clase

| Métrica | Valor |
|---------|-------|
| Media general | {stats.get('media_general', 0):.1f}/10 |
| Total alumnos | {stats.get('total', 0)} |
| En riesgo (< 5) | {stats.get('en_riesgo', 0)} |
| Destacados (≥ 8.5) | {stats.get('destacados', 0)} |
| Evolución T1→T3 | {stats.get('media_t1', 0):.1f} → {stats.get('media_t3', 0):.1f} |

## Análisis IA

{resumen_clase}

---
*Generado por EduDashboard IA*
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(contenido)

    return path


def crear_indice():
    """Crea o actualiza el índice del proyecto en Obsidian."""
    _ensure_dir(BASE_PATH)
    path = f"{BASE_PATH}/README.md"
    fecha = datetime.now().strftime("%Y-%m-%d")

    contenido = f"""---
proyecto: EduDashboard
fecha_creacion: {fecha}
tags: [educacion, ia, dashboard]
---

# EduDashboard — Sistema IA para Educación

Dashboard interactivo con análisis de rendimiento académico potenciado por IA.

## Estructura
- [[alumnos/]] — Informes individuales por alumno
- [[sesiones/]] — Resúmenes de sesión diarios

## Acceso
Ejecutar: `streamlit run app.py` en `C:/Users/samuel/Desktop/8DMARZO`

---
*Generado automáticamente por EduDashboard*
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(contenido)

    return path
