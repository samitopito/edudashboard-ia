"""
Genera el PDF de documentacion del proyecto EduDashboard IA.
"""
from fpdf import FPDF, XPos, YPos
import os

AZUL   = (32, 49, 84)
ORO    = (240, 170, 0)
GRIS   = (245, 245, 245)
NEGRO  = (30, 30, 30)
BLANCO = (255, 255, 255)

OUTPUT = os.path.join(os.path.dirname(__file__), "EduDashboard_IA_Documentacion.pdf")

PAGE_W  = 210
MARGIN  = 15
USABLE  = PAGE_W - 2 * MARGIN  # 180mm


class PDF(FPDF):
    def header(self):
        self.set_fill_color(*AZUL)
        self.rect(0, 0, 210, 14, "F")
        self.set_y(3)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*ORO)
        self.cell(0, 8, "EduDashboard IA - Proyecto Final Vibe Coding", align="C")
        self.ln(12)

    def footer(self):
        self.set_y(-13)
        self.set_draw_color(*ORO)
        self.set_line_width(0.5)
        self.line(15, self.get_y(), 195, self.get_y())
        self.set_font("Helvetica", "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Pagina {self.page_no()}", align="C")

    def section_title(self, title):
        self.ln(4)
        self.set_fill_color(*AZUL)
        self.set_text_color(*BLANCO)
        self.set_font("Helvetica", "B", 12)
        self.cell(USABLE, 10, f"  {title}", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        self.set_draw_color(*ORO)
        self.set_line_width(0.8)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(4)
        self.set_text_color(*NEGRO)

    def subsection(self, title):
        self.ln(2)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*AZUL)
        self.cell(USABLE, 7, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(*NEGRO)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*NEGRO)
        self.multi_cell(USABLE, 6, text)
        self.ln(1)

    def bullet(self, items):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*NEGRO)
        for item in items:
            x = self.get_x()
            self.set_x(MARGIN + 5)
            self.cell(5, 6, "-")
            self.multi_cell(USABLE - 10, 6, item)

    def table(self, rows, col1_w=55):
        col2_w = USABLE - col1_w
        row_h  = 7

        # Header
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*AZUL)
        self.set_text_color(*BLANCO)
        self.cell(col1_w, row_h, rows[0][0], border=1, fill=True)
        self.cell(col2_w, row_h, rows[0][1], border=1, fill=True,
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        self.set_font("Helvetica", "", 9)
        for i, row in enumerate(rows[1:]):
            self.set_fill_color(*GRIS) if i % 2 == 0 else self.set_fill_color(*BLANCO)
            self.set_text_color(*NEGRO)

            # Calcula altura necesaria para el texto de la segunda columna
            lines = self.multi_cell(col2_w, 6, row[1], dry_run=True, output="LINES")
            h = max(6, 6 * len(lines))

            y_before = self.get_y()
            x_before = self.get_x()

            self.cell(col1_w, h, row[0], border=1, fill=True)
            self.multi_cell(col2_w, 6, row[1], border=1, fill=True)

            self.set_y(y_before + h)

        self.ln(3)

    def info_box(self, text):
        self.set_fill_color(230, 240, 255)
        self.set_draw_color(*AZUL)
        self.set_line_width(0.3)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(32, 49, 84)
        self.multi_cell(USABLE, 6, text, border=1, fill=True)
        self.set_text_color(*NEGRO)
        self.ln(2)

    def code_block(self, text):
        self.set_font("Courier", "", 9)
        self.set_fill_color(*GRIS)
        self.set_text_color(40, 40, 40)
        self.multi_cell(USABLE, 5, text, border=1, fill=True)
        self.set_text_color(*NEGRO)
        self.ln(3)


def build():
    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(MARGIN, 18, MARGIN)

    # ── PORTADA ────────────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.set_fill_color(*AZUL)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_y(70)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(*BLANCO)
    pdf.cell(0, 14, "EduDashboard IA", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(*ORO)
    pdf.cell(0, 10, "Sistema de analisis academico con Inteligencia Artificial",
             align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.ln(10)
    pdf.set_draw_color(*ORO)
    pdf.set_line_width(1)
    pdf.line(50, pdf.get_y(), 160, pdf.get_y())
    pdf.ln(12)

    pdf.set_font("Helvetica", "", 11)
    meta = [
        ("Proyecto", "Proyecto Final - Modulo Vibe Coding"),
        ("Autor",    "Samuel"),
        ("Email",    "neuronalinkia@gmail.com"),
        ("GitHub",   "github.com/samitopito/edudashboard-ia"),
        ("Fecha",    "Mayo 2026"),
    ]
    for label, value in meta:
        pdf.set_text_color(180, 195, 220)
        pdf.cell(40, 8, label + ":", align="R")
        pdf.set_text_color(*BLANCO)
        pdf.cell(0, 8, value, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ── SECCION 1: DESCRIPCION ─────────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("1. Descripcion general del sistema")

    pdf.subsection("Que problema resuelve")
    pdf.body_text(
        "Los tutores de educacion secundaria dedican horas a recopilar manualmente datos de "
        "calificaciones, calcular medias y redactar informes para cada alumno. "
        "Este proceso es repetitivo, propenso a errores y consume tiempo que podria dedicarse "
        "a la atencion directa al alumnado."
    )

    pdf.subsection("Para que sirve")
    pdf.body_text(
        "EduDashboard IA automatiza el analisis del rendimiento academico de una clase completa. "
        "Con un solo vistazo, el tutor identifica alumnos en riesgo, compara asignaturas, "
        "ve la evolucion trimestral y genera informes personalizados para cada alumno en segundos "
        "mediante Inteligencia Artificial (Claude de Anthropic)."
    )

    pdf.subsection("Vision global de la solucion")
    pdf.body_text(
        "La aplicacion lee los datos academicos desde una base de datos SQLite (con importacion "
        "automatica desde Excel o sincronizacion opcional con Google Sheets), los procesa con "
        "Pandas y los presenta en un dashboard interactivo desarrollado con Streamlit. "
        "La capa de IA (Claude API) genera analisis contextualizados para cada alumno y para la "
        "clase en conjunto. Los informes se exportan automaticamente al vault de Obsidian."
    )

    pdf.body_text("Flujo del sistema:")
    pdf.code_block(
        "  Excel / Google Sheets\n"
        "         |\n"
        "         v\n"
        "    SQLite (database.py)       <- Persistencia principal\n"
        "         |\n"
        "         v\n"
        "  Pandas DataFrame (data_loader.py)\n"
        "         |\n"
        "    ------+--------\n"
        "    |              |\n"
        "    v              v\n"
        "  Plotly       Claude API\n"
        "  (graficos)   (informes IA)\n"
        "    |              |\n"
        "    v              v\n"
        "   Dashboard Streamlit  ->  Obsidian Vault"
    )

    pdf.subsection("Herramientas de Vibe Coding utilizadas")
    pdf.bullet([
        "Claude Code (Anthropic) - desarrollo asistido por IA: generacion, depuracion y refactorizacion de codigo",
        "Cursor - editor con IA integrada para autocompletado y sugerencias contextuales",
        "Claude.ai - consultas de arquitectura, diseno del esquema de BD y revision de decisiones tecnicas",
    ])
    pdf.ln(2)

    pdf.subsection("Tecnologias empleadas")
    pdf.table([
        ["Tecnologia",           "Uso"],
        ["Python 3.10+",         "Lenguaje principal"],
        ["Streamlit >=1.35",     "Dashboard web interactivo"],
        ["Plotly >=5.18",        "Visualizaciones dinamicas: lineas, barras, radar, pie"],
        ["SQLite (stdlib)",      "Base de datos local - persistencia principal"],
        ["Pandas >=2.0",         "Carga, transformacion y analisis de datos"],
        ["Claude API (Anthropic)","Generacion de informes IA personalizados por alumno"],
        ["Google Sheets API",    "Sincronizacion de datos opcional en tiempo real"],
        ["gspread >=6.0",        "Cliente Python para Google Sheets"],
        ["python-dotenv",        "Gestion de variables de entorno"],
        ["openpyxl",             "Lectura de archivos Excel para importacion inicial"],
        ["Git + GitHub",         "Control de versiones y almacenamiento del repositorio"],
    ])

    # ── SECCION 2: DECISIONES TECNICAS ────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("2. Decisiones tecnicas y aprendizaje")

    pdf.subsection("2.1  SQLite como base de datos principal")
    pdf.body_text(
        "Se eligio SQLite frente a otras opciones porque es parte de la libreria estandar de "
        "Python (sin instalacion adicional), es suficiente para el volumen de datos de un aula "
        "(cientos de registros, no millones) y simplifica el despliegue: la BD es un unico "
        "archivo local. La migracion automatica desde Excel en el primer arranque garantiza que "
        "el proyecto funcione desde el primer momento sin configuracion manual."
    )

    pdf.subsection("2.2  Arquitectura en capas")
    pdf.body_text(
        "El proyecto esta estructurado en tres capas bien diferenciadas:\n"
        "  - Datos: database.py gestiona el esquema y el acceso a SQLite\n"
        "  - Logica: data_loader.py transforma los datos en estadisticas\n"
        "  - Presentacion: app.py renderiza el dashboard\n"
        "Esta separacion hace el codigo mantenible y facilita cambiar la fuente de datos "
        "(SQLite -> PostgreSQL) sin tocar la UI."
    )

    pdf.subsection("2.3  Claude API con fallback sin clave")
    pdf.body_text(
        "La integracion con Claude API incluye un fallback automatico: si no hay API key "
        "configurada, la aplicacion genera informes basicos con datos calculados localmente. "
        "Esto permite que el dashboard funcione completamente offline y que cualquier usuario "
        "pueda probarlo sin necesidad de crear una cuenta en Anthropic."
    )

    pdf.subsection("2.4  Control de versiones con ramas por funcionalidad")
    pdf.body_text(
        "El desarrollo se organizo en cuatro ramas mergeadas a main:\n"
        "  - feature/sqlite-db:      capa de persistencia SQLite\n"
        "  - feature/ai-insights:    integracion Claude API\n"
        "  - feature/google-sheets:  sincronizacion y generador de datos\n"
        "  - feature/dashboard-ui:   interfaz Streamlit completa\n"
        "Cada rama representa una funcionalidad cohesionada, facilitando la revision del "
        "historial y la trazabilidad de cambios."
    )

    pdf.subsection("Alternativas valoradas")
    pdf.table([
        ["Decision",              "Alternativa descartada y motivo"],
        ["SQLite",                "PostgreSQL/Supabase: excesivo para datos de un aula; requiere servidor externo"],
        ["Streamlit",             "Flask/FastAPI + React: mayor complejidad sin beneficio para este caso"],
        ["Excel como importacion","CSV: Excel es el formato que usan los profesores en la realidad"],
        ["Claude API",            "GPT-4o: Claude genera informes en espanol mas naturales"],
        ["SQLite local",          "Solo Google Sheets: depende de conexion a internet y credenciales OAuth"],
    ])

    pdf.subsection("Funcionalidades y mejoras futuras")
    pdf.bullet([
        "Autenticacion de usuario (login para el tutor) con sesiones seguras",
        "Exportacion directa de informes a PDF desde la propia aplicacion",
        "Panel de administracion para anadir o editar alumnos y notas desde la UI",
        "Comparativa entre clases o cursos escolares distintos",
        "Notificaciones automaticas por email a padres cuando un alumno entra en riesgo",
        "Deploy en la nube (Streamlit Cloud o Vercel) para acceso sin instalacion local",
        "Integracion con sistemas de gestion escolar (Rayuela, Seneca) via API",
    ])

    # ── SECCION 3: INSTALACION ─────────────────────────────────────────────────
    pdf.add_page()
    pdf.section_title("3. Instrucciones de instalacion y ejecucion")

    pdf.body_text("Requisitos previos: Python 3.10 o superior y pip instalado.")

    steps = [
        ("1. Clonar el repositorio",
         "git clone https://github.com/samitopito/edudashboard-ia\ncd edudashboard-ia"),
        ("2. Crear entorno virtual",
         "python -m venv venv\nvenv\\Scripts\\activate"),
        ("3. Instalar dependencias",
         "pip install -r requirements.txt"),
        ("4. Configurar variables de entorno",
         "cp .env.example .env\n# Editar .env y poner ANTHROPIC_API_KEY"),
        ("5. Generar datos de ejemplo (primera vez)",
         "python generate_data.py"),
        ("6. Arrancar la aplicacion",
         "streamlit run app.py"),
    ]

    for title, code in steps:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*AZUL)
        pdf.cell(USABLE, 7, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.code_block("  " + code)

    pdf.info_box(
        "La base de datos SQLite (data/edudashboard.db) se crea automaticamente en el primer "
        "arranque, migrando los datos del Excel. No se requiere configuracion adicional de BD. "
        "La aplicacion estara disponible en http://localhost:8501"
    )

    pdf.subsection("Repositorio GitHub")
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*AZUL)
    pdf.cell(USABLE, 7, "https://github.com/samitopito/edudashboard-ia",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*NEGRO)

    pdf.ln(6)
    pdf.set_draw_color(*ORO)
    pdf.set_line_width(0.8)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(5)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6,
             "Proyecto desarrollado con herramientas de Vibe Coding - Modulo Vibe Coding 2026",
             align="C")

    pdf.output(OUTPUT)
    print(f"PDF generado: {OUTPUT}")


if __name__ == "__main__":
    build()
