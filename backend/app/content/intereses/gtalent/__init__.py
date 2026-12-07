"""Área de interés: Plan de preparación para la prueba técnica de G-Talent."""

from .temas import TOPICS

AREA = {
    "slug": "prueba-gtalent",
    "title": "Reto G-Talent: FastAPI y Limpieza de Datos",
    "order": 0,
    "description": (
        "Plan intensivo y progresivo desde cero para aprobar una prueba técnica de 2 a 3 horas "
        "enfocada en un endpoint con FastAPI o un script de extracción y limpieza de datos en Python."
    ),
    "notice": (
        "**Pensado para arrancar desde nivel 1:** sin teoría de relleno. Dedica el **80 % del tiempo "
        "a escribir código** (ejercicios autocorregidos aquí mismo + práctica local) y el 20 % a leer. "
        "A un ritmo de 2 horas al día puedes completarlo en **7 a 10 días**; si tienes menos tiempo, "
        "prioriza los temas 1, 2, 4 y 6."
    ),
    "blocks": [
        {
            "label": "A",
            "title": "Python práctico, limpieza y extracción de datos",
            "description": (
                "Recupera soltura escribiendo Python desde cero, domina las 6 operaciones clásicas "
                "de limpieza de datos (ETL) y aprende a extraer información segura desde APIs externas."
            ),
            "topics": [
                "gt-python-arranque",
                "gt-limpieza-datos",
                "gt-extraccion-apis",
            ],
        },
        {
            "label": "B",
            "title": "FastAPI completo: de cero a producción y datos",
            "description": (
                "Construye endpoints limpios con validación Pydantic y manejo de errores, domina CRUD completo, "
                "APIRouter, Depends, base de datos con SQLAlchemy, autenticación (API Key/JWT), CORS, async y "
                "BackgroundTasks, y únelo con limpieza de CSV/JSON."
            ),
            "topics": [
                "gt-fastapi-base",
                "gt-fastapi-datos",
                "gt-fastapi-arquitectura",
                "gt-fastapi-produccion",
            ],
        },
        {
            "label": "C",
            "title": "Calidad de entrega y simulacros cronometrados",
            "description": (
                "Estrategia minuto a minuto para las 2–3 horas, pruebas básicas con pytest, "
                "plantilla de README y 2 simulacros completos tipo G-Talent."
            ),
            "topics": [
                "gt-simulacro-prueba",
            ],
        },
    ],
}
