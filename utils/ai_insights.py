"""
Genera informes personalizados por alumno usando Claude API.
"""
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

def get_client():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key.startswith("sk-ant-..."):
        return None
    return anthropic.Anthropic(api_key=api_key)


def generar_informe_alumno(alumno_data: dict) -> str:
    """
    alumno_data: {
        "nombre": str,
        "notas": {asignatura: {"T1": x, "T2": x, "T3": x, "media": x}},
        "media_general": float,
        "mejor_asignatura": str,
        "peor_asignatura": str,
    }
    """
    client = get_client()
    if not client:
        return _informe_fallback(alumno_data)

    prompt = f"""Eres un orientador educativo. Analiza el rendimiento de este alumno y genera un informe breve (3-4 párrafos) en español, cercano y constructivo.

Alumno: {alumno_data['nombre']}
Media general: {alumno_data['media_general']:.1f}/10

Notas por asignatura y trimestre:
"""
    for asig, datos in alumno_data['notas'].items():
        tendencia = "↑" if datos.get('T3', 0) > datos.get('T1', 0) else "↓" if datos.get('T3', 0) < datos.get('T1', 0) else "→"
        prompt += f"  - {asig}: T1={datos.get('T1','?')} | T2={datos.get('T2','?')} | T3={datos.get('T3','?')} | Media={datos.get('media','?')} {tendencia}\n"

    prompt += f"""
Mejor asignatura: {alumno_data['mejor_asignatura']}
Asignatura a reforzar: {alumno_data['peor_asignatura']}

El informe debe incluir:
1. Valoración general del curso
2. Puntos fuertes concretos
3. Áreas de mejora con recomendaciones prácticas
4. Motivación personalizada para el alumno

Tono: cercano, honesto, motivador. Máximo 200 palabras."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def generar_resumen_clase(stats_clase: dict) -> str:
    """Genera un resumen del estado de la clase."""
    client = get_client()
    if not client:
        return _resumen_fallback(stats_clase)

    prompt = f"""Eres un orientador educativo. Resume el estado académico de la clase en 2-3 párrafos.

Media de la clase: {stats_clase['media_general']:.1f}/10
Alumnos en riesgo (nota < 5): {stats_clase['en_riesgo']}
Alumnos destacados (nota ≥ 8.5): {stats_clase['destacados']}
Total alumnos: {stats_clase['total']}

Asignaturas con mejor rendimiento: {', '.join(stats_clase['top_asignaturas'])}
Asignaturas con peor rendimiento: {', '.join(stats_clase['bottom_asignaturas'])}

Evolución trimestral (media clase): T1={stats_clase['media_t1']:.1f} | T2={stats_clase['media_t2']:.1f} | T3={stats_clase['media_t3']:.1f}

Genera un análisis útil para el tutor con observaciones y recomendaciones. Máximo 150 palabras."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text


def _informe_fallback(data: dict) -> str:
    media = data['media_general']
    nombre = data['nombre'].split()[0]
    estado = "excelente" if media >= 8.5 else "bueno" if media >= 7 else "correcto" if media >= 5 else "preocupante"
    return (
        f"{nombre} tiene un rendimiento {estado} con una media de {media:.1f}/10. "
        f"Destaca especialmente en {data['mejor_asignatura']}. "
        f"Debería dedicar más atención a {data['peor_asignatura']}.\n\n"
        f"[Configura ANTHROPIC_API_KEY en .env para informes IA completos]"
    )


def _resumen_fallback(stats: dict) -> str:
    return (
        f"La clase tiene una media de {stats['media_general']:.1f}/10. "
        f"{stats['en_riesgo']} alumnos están en riesgo de suspenso y "
        f"{stats['destacados']} tienen rendimiento excelente.\n\n"
        f"[Configura ANTHROPIC_API_KEY en .env para análisis IA completo]"
    )
