# Frameworks y SDKs de agentes

Una de las preguntas que más tiempo hace perder al aprender agentes es: *"¿Uso LangGraph, OpenAI Agents SDK, Google ADK, Claude Agent SDK, Pydantic AI, CrewAI o lo hago sin framework?"*. La respuesta honesta es que **todos implementan las mismas cuatro piezas**: un bucle de modelo + herramientas, gestión de estado/memoria, delegación (handoffs/subagentes) y hooks de trazabilidad/seguridad. Lo que cambia es **cuánto control te dan** y **a qué ecosistema te atan**.

---

## 1. Sin framework vs. con framework

Antes de elegir una librería, entiende el intercambio real:
- **Sin framework (SDK nativo del proveedor + tu bucle en Python):** 60–100 líneas de código, cero magia oculta, control total de prompts y errores. Ideal para aprender cómo funciona todo por debajo y para agentes simples en producción.
- **Con framework / Agent SDK:** te ahorra escribir infraestructura repetitiva (checkpoints en base de datos, streaming de eventos, trazas OpenTelemetry, validación de esquemas, handoffs entre agentes, reintentos y pausa para aprobación humana).

Regla práctica: **si tu agente cabe en 150 líneas claras con el SDK del proveedor, no metas un framework pesado**. Cuando necesites estado persistente, pausas largas, múltiples agentes o trazabilidad estandarizada, un SDK de agentes paga su complejidad.

---

## 2. Mapa de los frameworks y SDKs actuales

| Herramienta | Filosofía principal | Punto fuerte | Principal compromiso |
|---|---|---|---|
| **LangGraph** | Grafos de estado explícitos (nodos, aristas, checkpoints) | Máximo control en flujos complejos, persistencia, *human-in-the-loop* y ejecución durable | Curva de aprendizaje más alta; más código inicial |
| **OpenAI Agents SDK** | Primitivas minimalistas: `Agent`, `Tool`, `Handoff`, `Guardrail` | Muy simple, rápido de leer, trazas integradas, soporta otros proveedores vía adaptadores | Menos control fino de grafos complejos que LangGraph |
| **Google ADK (Agent Development Kit)** | Arquitectura jerárquica de agentes + flujos (`Sequential`, `Parallel`, `Loop`) | Nativo para Gemini, streaming bidireccional (audio/video), MCP y A2A integrados | Más orientado al ecosistema Google Cloud / Vertex (aunque soporta LiteLLM) |
| **Claude Agent SDK** | El mismo *harness* de Claude Code como librería (archivos, bash, subagentes, MCP, hooks) | Excelente para agentes autónomos de código, investigación y tareas de larga duración | Acoplado a modelos Claude |
| **Pydantic AI** | Tipado fuerte estilo FastAPI: dependencias inyectadas, salidas tipadas con Pydantic | Código Python muy limpio, fácil de testear con mocks y agnóstico al proveedor | Ecosistema más joven para orquestación distribuida compleja |
| **CrewAI** | Equipos por roles (`Agent` con rol/objetivo + `Task` + `Crew` + `Flows`) | Prototipado muy rápido de flujos multi-agente orientados a negocio | Menos transparente en depuración si solo usas `Crew` sin `Flows` |

---

## 3. El mismo agente en dos estilos distintos

Supón un agente pequeño con una herramienta `consultar_stock(sku)` que devuelve una respuesta estructurada. Mira cómo cambian las primitivas, pero **la lógica de fondo es idéntica**:

### Estilo minimalista / tipado (Pydantic AI / OpenAI Agents SDK)

```python
# Pseudocódigo representativo estilo Pydantic AI
agent = Agent(
    "openai:gpt-4.1-mini",
    system_prompt="Responde usando solo la herramienta de stock.",
    output_type=RespuestaStock,
)

@agent.tool_plain
def consultar_stock(sku: str) -> dict:
    return {"sku": sku, "disponible": 14}
```

El framework maneja el bucle de tool calling, valida los argumentos y valida que la respuesta final cumpla el modelo `RespuestaStock`.

### Estilo grafo de estado explícito (LangGraph)

```python
# Pseudocódigo representativo estilo LangGraph
graph = StateGraph(EstadoAgente)
graph.add_node("modelo", llamar_modelo)
graph.add_node("herramientas", ejecutar_herramientas)
graph.add_conditional_edges("modelo", decidir_siguiente, {"tool": "herramientas", "fin": END})
graph.add_edge("herramientas", "modelo")
app = graph.compile(checkpointer=PostgresSaver(...))
```

Aquí ves explícitamente cada transición y puedes insertar un `interrupt()` antes de ejecutar herramientas peligrosas o guardar el estado exacto en PostgreSQL tras cada nodo.

---

## 4. Cómo elegir sin equivocarte

Usa estas cinco preguntas antes de instalar nada:

1. **¿Necesitas cambiar de proveedor de LLM fácilmente?** Prioriza **Pydantic AI** o **LangGraph** (agnósticos).
2. **¿Tu flujo tiene pausas largas, aprobaciones humanas o ramificaciones complejas?** **LangGraph** (o Temporal + SDK ligero).
3. **¿Quieres un agente que edite código, lea archivos y ejecute comandos con un harness probado?** **Claude Agent SDK**.
4. **¿Quieres empezar en 30 minutos con código limpio, tipado y fácil de probar con `pytest`?** **Pydantic AI** o **OpenAI Agents SDK**.
5. **¿Necesitas audio/video en tiempo real o interoperabilidad A2A desde el inicio?** **Google ADK**.

---

## 5. Cómo evitar quedar atrapado (*vendor lock-in*)

Aunque uses un framework, mantén tu lógica de negocio **fuera** del framework:
- **Tus herramientas** deben ser funciones Python puras (o servidores MCP) que se pueden probar sin importar el framework.
- **Tus prompts y esquemas Pydantic** viven en archivos propios, no escondidos dentro de clases del framework.
- **Tu evaluación (evals)** prueba la función `ejecutar_agente(entrada) -> salida`: así puedes migrar de un SDK a otro y verificar con tus mismos tests si mejoró o empeoró.

---

## 6. Errores frecuentes

| Error | Por qué falla | Solución |
|---|---|---|
| Elegir el framework más popular en redes sin mirar el caso | Añade abstracciones que estorban al depurar | Evaluar según estado, proveedor, streaming y necesidad de grafo |
| Mezclar lógica de negocio dentro de nodos del framework | Imposible migrar o probar unitariamente | Separar servicios/herramientas puras de la capa de orquestación |
| Usar un framework multi-agente para un problema de 1 agente | 3× más latencia y complejidad innecesaria | Empezar con 1 agente + buenas herramientas |
| No mirar cómo expone trazas y errores | En producción no sabes qué prompt se envió realmente | Exigir trazas claras (OpenTelemetry / Langfuse) desde el día 1 |
