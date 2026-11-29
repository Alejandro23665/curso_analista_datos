"""Área de interés: IA aplicada y Arquitecto de agentes.

Enfocada exclusivamente en IA y agentes (sin relleno de backend general ni capítulos duplicados):
- Bloques A, B, C y E: reutilizan los módulos de LLMs, Contexto/RAG, Agentes y Evaluación/LLMOps de la ruta principal
  (el progreso se comparte automáticamente con la ruta AI Engineer).
- Bloque D ("Agentes hoy"): 7 temas nuevos sobre patrones de diseño, frameworks/SDKs, modelos de razonamiento,
  agentes de navegador/computador, protocolo A2A, agentes de larga duración y voz en tiempo real, cerrando con el
  proyecto final `proyecto-agente-mcp`.
"""
from .temas_hoy import TOPICS

AREA = {
    "slug": "arquitecto-agentes",
    "title": "IA aplicada y Arquitecto de agentes",
    "order": 0,
    "description": "Currículo enfocado 100% en IA y agentes modernos: fundamentos de LLMs, contexto y RAG de producción, "
                   "tool calling y MCP, harnesses, LangGraph, patrones de diseño, SDKs de agentes, modelos de razonamiento, "
                   "computer use, protocolo A2A, agentes durables, voz en tiempo real y LLMOps.",
    "notice": "**Progreso compartido con la ruta principal:** los temas de los bloques A, B, C, E y el proyecto final del bloque D "
              "son los mismos que en la ruta *AI Engineer*; lo que completes aquí cuenta automáticamente allá. El bloque D añade "
              "7 temas exclusivos sobre el estado actual de los agentes.",
    "blocks": [
        {
            "label": "A",
            "title": "Fundamentos de LLMs",
            "description": "Cómo funcionan los LLMs por dentro, laboratorio práctico con el SDK de un modelo, Prompt Engineering "
                           "sistemático con salidas estructuradas y Python asíncrono para concurrencia, timeouts y streaming.",
            "topics": [
                "ia-llm-fundamentos",
                "ia-sdk-lab",
                "ia-prompt-structured",
                "python-async",
            ],
        },
        {
            "label": "B",
            "title": "Contexto y RAG",
            "description": "Context engineering y gestión de memoria, RAG base y de producción (búsqueda híbrida, reranking y citas), "
                           "IA multimodal (visión, PDFs complejos y audio), asistentes Text-to-SQL y proyecto Capstone de RAG con evals.",
            "topics": [
                "ia-context-memoria",
                "ia-llm-rag",
                "ia-rag-avanzado",
                "ia-multimodal",
                "ia-text-to-sql",
                "proyecto-rag-evals",
            ],
        },
        {
            "label": "C",
            "title": "Agentes",
            "description": "Tool calling y MCP (incluida autenticación OAuth 2.1 y riesgos de seguridad), Agent Harnesses para hacer "
                           "fiable un agente, orquestación con LangGraph y sistemas multi-agente, y desarrollo con agentes de código.",
            "topics": [
                "ia-agentes",
                "ia-agent-harness",
                "ia-orquestacion-multiagente",
                "ia-agentes-codigo",
            ],
        },
        {
            "label": "D",
            "title": "Agentes hoy",
            "description": "Patrones de diseño, comparativa real de frameworks y SDKs, modelos de razonamiento, agentes de navegador y "
                           "computador, protocolo A2A, agentes de larga duración, voz en tiempo real y proyecto Capstone final con MCP.",
            "topics": [
                "ag-patrones",
                "ag-frameworks",
                "ag-razonamiento",
                "ag-computer-use",
                "ag-a2a",
                "ag-larga-duracion",
                "ag-voz-realtime",
                "proyecto-agente-mcp",
            ],
        },
        {
            "label": "E",
            "title": "Evaluación, seguridad y LLMOps",
            "description": "Evaluación sistemática (evals y trayectorias), defensa contra prompt injection, fugas de datos y red teaming, "
                           "y observabilidad, caching y control de costos en producción.",
            "topics": [
                "ia-evals-seguridad",
                "ia-seguridad",
                "ia-observabilidad-llmops",
            ],
        },
    ],
}
