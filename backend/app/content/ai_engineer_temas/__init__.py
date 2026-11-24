"""Temas de la ruta AI Engineer que viven en un archivo por tema (cada módulo define TOPIC)."""

from . import ia_automatizaciones, ia_sdk_lab, ia_seguridad, ia_text_to_sql, python_async, sys_despliegue

TOPICS = [m.TOPIC for m in (python_async, ia_sdk_lab, ia_automatizaciones, ia_text_to_sql, ia_seguridad, sys_despliegue)]
