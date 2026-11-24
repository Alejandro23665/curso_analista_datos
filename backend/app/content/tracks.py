"""Rutas de aprendizaje (perfiles profesionales).

Cada ruta ordena los temas en secciones propias. Un tema puede estar en varias rutas: como el progreso se guarda
por tema, al completarlo cuenta en todas las rutas que lo incluyen.
"""

import os

FUNDAMENTOS = ["python-fundamentos", "python-estructuras", "python-datos"]
SQL_COMPLETO = ["sql-select", "sql-agregaciones", "sql-joins", "sql-subconsultas-cte", "sql-ventanas", "sql-avanzado"]
EMPLEO = ["empleo-portafolio", "empleo-entrevistas"]

TRACKS = [
    {
        "slug": "ai-engineer",
        "title": "AI Engineer",
        "icon": "🤖",
        "description": "De los fundamentos de Python a sistemas de IA en producción: primero una demo desplegada, después salir al mercado "
                       "mientras profundizas en RAG, agentes, evaluación y producción.",
        "sections": [
            {
                "title": "Módulo 1 · Python y lógica",
                "topics": [
                    "python-fundamentos", "python-estructuras", "logica-trazar", "logica-patrones",
                    "logica-descomponer", "python-datos", "sys-python-pro", "leer-depurar-codigo", "de-herramientas",
                ],
                "description": "La base para que lo demás no se olvide: sintaxis, lógica, leer y depurar código, terminal y Git. "
                               "De «Linux, Git y Docker» estudia ahora la terminal y Git; Docker lo usarás de verdad en el módulo 8.",
            },
            {
                "title": "Módulo 2 · SQL esencial",
                "topics": ["sql-select", "sql-agregaciones", "sql-joins", "sql-subconsultas-cte"],
                "description": "Lo que se usa a diario: filtros, agregaciones, JOIN y CTE. Las funciones de ventana van en el módulo 4, "
                               "cuando prepares entrevistas.",
            },
            {
                "title": "Módulo 3 · Tu primera demo con IA",
                "topics": ["sys-apis", "python-async", "ia-llm-fundamentos", "ia-sdk-lab", "ia-prompt-structured", "ia-llm-rag",
                           "sys-seguridad", "frontend-ia"],
                "description": "APIs con FastAPI, Python asíncrono, cómo funcionan los LLM, un laboratorio con llamadas reales a un modelo, "
                               "prompts y salidas estructuradas, RAG, seguridad e interfaz con streaming. "
                               "Al terminar construye y despliega la demo del chatbot para tu portafolio.",
            },
            {
                "title": "Módulo 4 · Salir al mercado (en paralelo)",
                "topics": ["freelance-clientes", "ia-automatizaciones", "empleo-ia", "algoritmos-entrevistas", "empleo-entrevistas",
                           "sql-ventanas", "ingles-tecnico"],
                "description": "Empieza en cuanto tengas la demo y combínalo con los módulos siguientes: propuestas, automatizaciones "
                               "para clientes (webhooks, bots, OAuth), postulaciones y práctica de entrevistas cada semana, no al final.",
            },
            {
                "title": "Módulo 5 · Contexto y RAG de producción",
                "topics": ["ia-context-memoria", "ia-rag-avanzado", "ia-multimodal", "ia-text-to-sql", "proyecto-rag-evals"],
                "description": "Presupuesto de contexto y memoria, búsqueda híbrida, reranking, citas, documentos complejos "
                               "y asistentes que consultan la base de datos. "
                               "Cierra con el primer proyecto de portafolio: un RAG con evaluación.",
            },
            {
                "title": "Módulo 6 · Agentes",
                "topics": ["ia-agentes", "ia-agent-harness", "ia-orquestacion-multiagente", "ia-agentes-codigo", "proyecto-agente-mcp"],
                "description": "Tool calling, MCP, el arnés que hace fiable a un agente, grafos de estado y agentes de código. "
                               "Cierra con el segundo proyecto: un agente con herramientas, permisos y trazas.",
            },
            {
                "title": "Módulo 7 · Evaluación, observabilidad y seguridad de IA",
                "topics": ["ia-evals-seguridad", "ia-seguridad", "ia-observabilidad-llmops"],
                "description": "Lo que más diferencia a un junior: medir con conjuntos de evaluación, defender el sistema de la inyección "
                               "de instrucciones, leer trazas y controlar costos.",
            },
            {
                "title": "Módulo 8 · Producción",
                "topics": ["sys-bd-apps", "sys-calidad", "sys-arquitectura", "sys-despliegue", "proyecto-mvp"],
                "description": "Transacciones e índices, pruebas y CI/CD, arquitectura, despliegue en la nube y tu MVP en producción "
                               "con usuarios reales.",
            },
            {
                "title": "Módulo 9 · Entender los modelos por dentro",
                "topics": ["ml-matematicas", "estadistica", "ml-clasico", "ml-redes", "pandas-basico"],
                "description": "Vectores, probabilidad, entrenamiento, sobreajuste y redes neuronales: el vocabulario para leer "
                               "documentación y entender por qué los modelos se comportan como lo hacen.",
            },
            {
                "title": "Más adelante · Especialización",
                "topics": ["ml-pytorch", "ml-mini-gpt", "ia-finetuning-lora", "ia-inferencia-serving", "sys-diseno", "est-ab-testing"],
                "description": "Rara vez se piden a un junior que integra IA con APIs. Estúdialos cuando ya tengas ingresos o empleo, "
                               "o cuando un proyecto lo exija.",
            },
        ],
    },
    {
        "slug": "ingeniero-datos",
        "title": "Ingeniero de datos",
        "icon": "🛠️",
        "description": "Construye los sistemas que mueven, limpian y sirven los datos: pipelines, bases de datos, calidad y cloud.",
        "sections": [
            {"title": "Fundamentos de Python", "topics": FUNDAMENTOS + ["sys-python-pro"]},
            {"title": "SQL a fondo", "topics": SQL_COMPLETO},
            {"title": "Python para datos", "topics": ["pandas-basico", "pandas-limpieza", "pandas-transformacion", "ia-asistida"]},
            {"title": "Bases de datos y sistemas", "topics": ["de-modelado", "sys-bd-apps", "de-herramientas", "sys-calidad"]},
            {"title": "Pipelines y plataforma de datos", "topics": ["de-python-etl", "de-orquestacion-dbt", "de-cloud", "proyecto-pipeline"]},
            {"title": "Analítica e IA", "topics": ["estadistica", "ml-sklearn", "ia-llm-fundamentos", "ia-llm-rag"]},
            {"title": "Camino al empleo", "topics": EMPLEO},
        ],
    },
    {
        "slug": "producto",
        "title": "Ingeniero de producto y startups",
        "icon": "🚀",
        "description": "Diseña y construye sistemas y productos completos (backend, seguridad, arquitectura, despliegue) y aprende a validarlos con clientes reales.",
        "sections": [
            {"title": "Fundamentos de Python y lógica",
             "topics": ["python-fundamentos", "python-estructuras", "logica-trazar", "logica-patrones", "logica-descomponer",
                        "python-datos", "sys-python-pro", "leer-depurar-codigo", "de-herramientas"],
             "description": "Incluye tres temas de lógica (seguir código a mano, patrones y cómo resolver problemas): la base para que lo demás "
                            "no se olvide. Git desde el principio, y a leer y depurar código."},
            {"title": "SQL para el trabajo y las entrevistas",
             "topics": ["sql-select", "sql-agregaciones", "sql-joins", "sql-subconsultas-cte", "sql-ventanas"],
             "description": "Incluye CTE y funciones de ventana: son lo que más se pregunta en las pruebas técnicas."},
            {"title": "APIs e IA: tu primera demo",
             "topics": ["sys-apis", "ia-asistida", "ia-llm-fundamentos", "ia-llm-rag", "sys-seguridad", "frontend-ia"],
             "description": "Al terminar construye la demo del chatbot (backend + interfaz desplegada) para tu portafolio."},
            {"title": "Salir al mercado (en paralelo)",
             "topics": ["freelance-clientes", "empleo-ia", "algoritmos-entrevistas", "empleo-entrevistas", "ingles-tecnico"],
             "description": "Empieza en cuanto tengas la demo y combínala con las secciones siguientes: propuestas freelance, "
                            "postulaciones y práctica de entrevistas cada semana, no al final."},
            {"title": "IA a fondo: agentes, evaluación y desarrollo con agentes",
             "topics": ["ia-agentes-codigo", "ia-agentes", "ia-evals-seguridad", "ia-seguridad"],
             "description": "Convierte tu demo en un sistema con herramientas, evaluado y seguro: es lo que más te diferencia como junior."},
            {"title": "Bases de datos y producción", "topics": ["de-modelado", "sys-bd-apps", "sys-calidad", "sys-arquitectura"]},
            {"title": "Producto y startup", "topics": ["bi-metricas", "est-ab-testing", "startup-mvp", "proyecto-mvp"]},
            {"title": "Más adelante: nivel semi-senior", "topics": ["sys-diseno", "sys-distribuida"],
             "description": "Rara vez se piden a un junior. Estúdialos cuando ya tengas ingresos o empleo."},
        ],
    },
    {
        "slug": "analista",
        "title": "Analista de datos",
        "icon": "📊",
        "description": "Convierte datos en decisiones: SQL, pandas, estadística, BI (Excel y Power BI) y comunicación.",
        "sections": [
            {"title": "Fundamentos de Python", "topics": FUNDAMENTOS},
            {"title": "SQL para análisis", "topics": SQL_COMPLETO},
            {"title": "Análisis con Python", "topics": ["pandas-basico", "pandas-limpieza", "pandas-transformacion", "visualizacion", "ia-asistida"]},
            {"title": "Estadística aplicada", "topics": ["estadistica", "est-probabilidad", "est-inferencia", "est-ab-testing", "est-regresion", "proyecto-eda"]},
            {"title": "BI y comunicación", "topics": ["bi-metricas", "bi-excel", "bi-powerbi", "data-storytelling", "proyecto-dashboard"]},
            {"title": "Machine learning", "topics": ["ml-sklearn"]},
            {"title": "Camino al empleo", "topics": EMPLEO},
        ],
    },
]

# Rutas que se muestran en la web. Las demás siguen definidas (y su progreso guardado), solo ocultas.
# Para reactivarlas: variable de entorno ACTIVE_TRACKS, por ejemplo "ai-engineer,producto,ingeniero-datos,analista".
ACTIVE_TRACKS = [s.strip() for s in os.getenv("ACTIVE_TRACKS", "ai-engineer").split(",") if s.strip()]


def visible_tracks():
    visibles = [t for slug in ACTIVE_TRACKS for t in TRACKS if t["slug"] == slug]
    return visibles or TRACKS


def get_track(slug):
    """Devuelve la ruta visible pedida o, si no existe o está oculta, la primera ruta visible."""
    visibles = visible_tracks()
    return next((t for t in visibles if t["slug"] == slug), visibles[0])


def track_topic_slugs(track):
    return [slug for section in track["sections"] for slug in section["topics"]]


def visible_topic_slugs():
    return {slug for t in visible_tracks() for slug in track_topic_slugs(t)}


def tracks_with_topic(topic_slug):
    return [{"slug": t["slug"], "title": t["title"], "icon": t["icon"]}
            for t in visible_tracks() if topic_slug in track_topic_slugs(t)]
