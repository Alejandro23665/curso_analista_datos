"""Bloque D ("Agentes hoy") del área IA aplicada y Arquitecto de agentes."""
from ..._helpers import checklist, py, quiz

SK_PATRONES = "Agentes hoy: patrones de diseño"
SK_FRAMEWORKS = "Agentes hoy: frameworks y SDKs"
SK_RAZONAMIENTO = "Agentes hoy: modelos de razonamiento"
SK_COMPUTER_USE = "Agentes hoy: navegador y computador"
SK_A2A = "Agentes hoy: protocolo A2A"
SK_DURABLE = "Agentes hoy: larga duración"
SK_VOZ = "Agentes hoy: voz en tiempo real"

_CAPITULO = ""

TOPICS = [
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-patrones",
        "title": "Patrones de diseño de agentes",
        "summary": "Router, prompt chaining, paralelización, plan-and-execute, reflexión (evaluator-optimizer), supervisor-workers y cuándo NO usar un agente.",
        "hours": 6,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-pat-router", "Enrutador de peticiones", SK_PATRONES,
                "Implementa `enrutar_peticion(texto, reglas, defecto='general')` para un patrón *Routing*.\n\n"
                "- `reglas` es una lista de tuplas `(ruta, palabras_clave)` en orden de prioridad.\n"
                "- Compara sin distinguir mayúsculas/minúsculas: devuelve la primera `ruta` que tenga al menos una palabra clave "
                "contenida en `texto`.\n"
                "- Si ninguna coincide, devuelve `defecto`.",
                """
def enrutar_peticion(texto, reglas, defecto="general"):
    pass
""",
                """
def enrutar_peticion(texto, reglas, defecto="general"):
    t = texto.lower()
    for ruta, palabras in reglas:
        if any(p.lower() in t for p in palabras):
            return ruta
    return defecto
""",
                """
reglas = [
    ("facturacion", ["factura", "reembolso", "cobro"]),
    ("soporte", ["error", "bug", "falla"]),
]
assert enrutar_peticion("Necesito una FACTURA del mes", reglas) == "facturacion"
assert enrutar_peticion("Hay un error al iniciar sesión", reglas) == "soporte"
assert enrutar_peticion("Hola, ¿qué horario tienen?", reglas) == "general"
assert enrutar_peticion("Otro tema", reglas, defecto="triage") == "triage"
""",
                hint="Convierte `texto` a minúsculas y recorre `reglas` en orden usando `any(p.lower() in t for p in palabras)`.",
            ),
            py(
                "agh-pat-reflexion", "Bucle de reflexión (Evaluator-Optimizer)", SK_PATRONES,
                "Escribe `bucle_reflexion(generar, evaluar, max_rondas=3)` que ejecute el patrón *Evaluator-Optimizer*:\n\n"
                "- En cada ronda (de `1` a `max_rondas`), llama a `generar(feedback)` (en la ronda 1, `feedback` es `None`) para obtener `solucion`.\n"
                "- Llama a `evaluar(solucion)`, que devuelve `(ok, feedback)` donde `ok` es `bool`.\n"
                "- Si `ok` es `True`, detente y devuelve `(solucion, ronda_actual, True)`.\n"
                "- Si se agotan las `max_rondas` sin aprobar, devuelve `(ultima_solucion, max_rondas, False)`.",
                """
def bucle_reflexion(generar, evaluar, max_rondas=3):
    pass
""",
                """
def bucle_reflexion(generar, evaluar, max_rondas=3):
    feedback = None
    solucion = None
    for ronda in range(1, max_rondas + 1):
        solucion = generar(feedback)
        ok, feedback = evaluar(solucion)
        if ok:
            return solucion, ronda, True
    return solucion, max_rondas, False
""",
                """
intentos = []
def gen(fb):
    intentos.append(fb)
    return "borrador_v1" if fb is None else "borrador_corregido"

def ev(sol):
    return (True, "") if sol == "borrador_corregido" else (False, "falta ejemplo")

assert bucle_reflexion(gen, ev, max_rondas=3) == ("borrador_corregido", 2, True)
assert intentos == [None, "falta ejemplo"]
assert bucle_reflexion(lambda fb: "malo", lambda s: (False, "reintenta"), max_rondas=2) == ("malo", 2, False)
""",
                hint="Mantén `feedback = None` antes del bucle `for ronda in range(1, max_rondas + 1):` y retorna en cuanto `ok` sea `True`.",
            ),
            quiz(
                "agh-pat-q1", "¿Flujo fijo o agente autónomo?", SK_PATRONES,
                "Una empresa recibe facturas en PDF y siempre necesita: 1) extraer fecha, proveedor y total, 2) validar el cálculo, y 3) guardar en base de datos. ¿Qué patrón es mejor?",
                [
                    "Un agente autónomo multi-agente con supervisor y 10 herramientas",
                    "Encadenamiento de prompts (Prompt Chaining) con validación determinista entre pasos",
                    "Reflexión abierta sin límite de rondas",
                    "Un agente de computador haciendo clics en Excel",
                ],
                1,
                "Los pasos son conocidos y siempre los mismos. Un flujo fijo con validación determinista es más barato, rápido y fiable que un agente autónomo.",
            ),
            quiz(
                "agh-pat-q2", "Ventaja del patrón Supervisor-Workers", SK_PATRONES,
                "¿Cuál es la principal ventaja arquitectónica de delegar búsquedas largas a subagentes (workers) en vez de hacerlo todo en el agente principal?",
                [
                    "Elimina el costo de tokens de entrada",
                    "Aísla el contexto: el ruido de leer muchos documentos se queda en el subagente y al supervisor solo llega un resumen limpio",
                    "Hace que el modelo nunca alucine",
                    "Evita tener que escribir herramientas",
                ],
                1,
                "Aislar el contexto y los permisos por subagente evita contaminar la ventana del coordinador con resultados crudos extensos.",
            ),
            checklist(
                "agh-pat-chk1", "Diseñar el patrón de tu próximo sistema de IA", SK_PATRONES,
                "Antes de programar un agente nuevo, aplica esta lista de diseño:",
                [
                    "Verifiqué si el problema se resuelve con una sola llamada o un flujo fijo (Prompt Chaining / Routing) antes de usar un bucle autónomo.",
                    "Si las entradas son heterogéneas, definí un Router para separar prompts y asignar modelos según dificultad.",
                    "Para tareas con criterio objetivo (tests, JSON válido), limité la reflexión a 2–3 rondas máximo.",
                    "Separé las subtareas independientes que pueden correr en paralelo para reducir latencia.",
                    "Definí explícitamente cuándo el sistema debe detenerse o escalar a un humano.",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-frameworks",
        "title": "Frameworks y SDKs de agentes",
        "summary": "LangGraph, OpenAI Agents SDK, Google ADK, Claude Agent SDK, Pydantic AI y CrewAI: diferencias reales, cómo elegir y cómo evitar vendor lock-in.",
        "hours": 6,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-fw-adaptador", "Adaptador neutro de herramientas (evitar vendor lock-in)", SK_FRAMEWORKS,
                "Para no acoplar tus herramientas a un solo proveedor, defines cada herramienta una vez y la traduces al formato del SDK. "
                "Escribe `adaptar_herramienta(nombre, descripcion, parametros, formato)`:\n\n"
                "- Si `formato == 'openai'`, devuelve:\n"
                "  `{'type': 'function', 'function': {'name': nombre, 'description': descripcion, 'parameters': parametros}}`\n"
                "- Si `formato == 'anthropic'`, devuelve:\n"
                "  `{'name': nombre, 'description': descripcion, 'input_schema': parametros}`\n"
                "- Para cualquier otro formato, lanza `ValueError`.",
                """
def adaptar_herramienta(nombre, descripcion, parametros, formato):
    pass
""",
                """
def adaptar_herramienta(nombre, descripcion, parametros, formato):
    if formato == "openai":
        return {
            "type": "function",
            "function": {"name": nombre, "description": descripcion, "parameters": parametros},
        }
    if formato == "anthropic":
        return {"name": nombre, "description": descripcion, "input_schema": parametros}
    raise ValueError("Formato no soportado: " + str(formato))
""",
                """
schema = {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}
o = adaptar_herramienta("buscar", "Busca docs", schema, "openai")
assert o == {"type": "function", "function": {"name": "buscar", "description": "Busca docs", "parameters": schema}}
a = adaptar_herramienta("buscar", "Busca docs", schema, "anthropic")
assert a == {"name": "buscar", "description": "Busca docs", "input_schema": schema}
try:
    adaptar_herramienta("buscar", "Busca docs", schema, "otro")
    assert False, "debió lanzar ValueError"
except ValueError:
    pass
""",
                hint="Comprueba `formato == 'openai'`, `formato == 'anthropic'` y en el `else` lanza `ValueError`.",
            ),
            py(
                "agh-fw-elegir", "Selector de arquitectura de framework", SK_FRAMEWORKS,
                "Escribe `recomendar_framework(requisitos)` donde `requisitos` es un dict con claves booleanas opcionales:\n\n"
                "- Si `simple_sin_estado` es `True` -> devuelve `'sdk_nativo'`\n"
                "- Si `grafo_y_checkpoints` es `True` -> devuelve `'langgraph'`\n"
                "- Si `agente_codigo_cli` es `True` -> devuelve `'claude_agent_sdk'`\n"
                "- Si `voz_o_a2a` es `True` -> devuelve `'google_adk'`\n"
                "- En cualquier otro caso -> devuelve `'pydantic_ai'`\n\n"
                "Evalúa las condiciones en ese mismo orden de prioridad.",
                """
def recomendar_framework(requisitos):
    pass
""",
                """
def recomendar_framework(requisitos):
    if requisitos.get("simple_sin_estado"):
        return "sdk_nativo"
    if requisitos.get("grafo_y_checkpoints"):
        return "langgraph"
    if requisitos.get("agente_codigo_cli"):
        return "claude_agent_sdk"
    if requisitos.get("voz_o_a2a"):
        return "google_adk"
    return "pydantic_ai"
""",
                """
assert recomendar_framework({"simple_sin_estado": True, "grafo_y_checkpoints": True}) == "sdk_nativo"
assert recomendar_framework({"grafo_y_checkpoints": True}) == "langgraph"
assert recomendar_framework({"agente_codigo_cli": True}) == "claude_agent_sdk"
assert recomendar_framework({"voz_o_a2a": True}) == "google_adk"
assert recomendar_framework({}) == "pydantic_ai"
""",
                hint="Usa `requisitos.get(clave)` respetando el orden exacto de las reglas.",
            ),
            quiz(
                "agh-fw-q1", "¿Cuándo NO necesitas un framework?", SK_FRAMEWORKS,
                "Tienes un agente sencillo con 3 herramientas de solo lectura, sin pausas largas ni múltiples agentes. ¿Qué enfoque suele ser mejor?",
                [
                    "Instalar dos frameworks a la vez por si acaso",
                    "Usar el SDK nativo del proveedor (o Pydantic AI ligero) con funciones Python puras, sin abstracciones innecesarias",
                    "Usar un framework multi-agente con 5 roles",
                    "Reescribir el protocolo HTTP desde cero",
                ],
                1,
                "Cuando el flujo cabe en ~100 líneas claras, un SDK ligero o nativo te da control total, menos bugs ocultos y depuración directa.",
            ),
            quiz(
                "agh-fw-q2", "Cómo evitar quedar atrapado en un framework", SK_FRAMEWORKS,
                "¿Cuál es la mejor práctica para poder migrar tu agente de un framework a otro en el futuro?",
                [
                    "Poner toda la lógica de negocio y SQL dentro de los nodos del framework",
                    "Mantener herramientas, prompts, esquemas Pydantic y evals como módulos independientes de la capa de orquestación",
                    "No usar nunca tipos ni esquemas de validación",
                    "Copiar el código fuente del framework dentro de tu repositorio",
                ],
                1,
                "Si tus herramientas (o servidores MCP), prompts y evals son independientes del framework, cambiar el orquestador solo toca una capa fina.",
            ),
            checklist(
                "agh-fw-chk1", "Evaluación práctica de un SDK de agentes", SK_FRAMEWORKS,
                "Construye el mismo mini-agente (1 herramienta + salida estructurada) y verifica:",
                [
                    "Mis herramientas son funciones Python puras (o MCP) que se pueden probar con pytest sin importar el framework.",
                    "Puedo inspeccionar exactamente el prompt, los mensajes y los argumentos de herramientas enviados en cada turno.",
                    "Verifiqué cómo maneja el framework errores de herramientas, límites de pasos y timeouts.",
                    "Probé al menos dos opciones (por ejemplo Pydantic AI o OpenAI Agents SDK vs. LangGraph) sobre la misma tarea.",
                    "Documenté por qué elegí esa herramienta según requisitos de estado, proveedor y trazabilidad.",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-razonamiento",
        "title": "Modelos de razonamiento",
        "summary": "Test-time compute, tokens de pensamiento, reasoning_effort, costo real, prompts para modelos razonadores y enrutamiento híbrido.",
        "hours": 6,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-raz-costo", "Costo real incluyendo tokens de pensamiento", SK_RAZONAMIENTO,
                "En modelos de razonamiento, los tokens de pensamiento (`tokens_pensamiento`) se cobran al **precio de salida**. "
                "Escribe `costo_con_razonamiento(tokens_entrada, tokens_pensamiento, tokens_respuesta, precio_entrada, precio_salida)` "
                "donde los precios son en USD por **millón** de tokens. Devuelve el costo total redondeado a 6 decimales.",
                """
def costo_con_razonamiento(tokens_entrada, tokens_pensamiento, tokens_respuesta, precio_entrada, precio_salida):
    pass
""",
                """
def costo_con_razonamiento(tokens_entrada, tokens_pensamiento, tokens_respuesta, precio_entrada, precio_salida):
    salida_total = tokens_pensamiento + tokens_respuesta
    total = (tokens_entrada * precio_entrada + salida_total * precio_salida) / 1_000_000
    return round(total, 6)
""",
                """
# 2000 entrada a $3/M = 0.006; (3000 pensamiento + 500 respuesta) = 3500 salida a $15/M = 0.0525 -> 0.0585
assert costo_con_razonamiento(2000, 3000, 500, 3, 15) == 0.0585
assert costo_con_razonamiento(1000, 0, 200, 1, 4) == 0.0018
assert costo_con_razonamiento(0, 0, 0, 5, 20) == 0.0
""",
                hint="Suma `tokens_pensamiento + tokens_respuesta` como tokens de salida antes de multiplicar por `precio_salida`.",
            ),
            py(
                "agh-raz-esfuerzo", "Elegir nivel de esfuerzo de razonamiento", SK_RAZONAMIENTO,
                "Escribe `elegir_esfuerzo(complejidad, latencia_max_s)` para asignar `reasoning_effort` dinámicamente:\n\n"
                "- `complejidad` va de 1 a 10; `latencia_max_s` es la latencia máxima aceptable en segundos.\n"
                "- Si `latencia_max_s <= 2` o `complejidad <= 2`: devuelve `'none'`.\n"
                "- Si `complejidad <= 5` o `latencia_max_s <= 5`: devuelve `'low'`.\n"
                "- Si `complejidad <= 8` o `latencia_max_s <= 15`: devuelve `'medium'`.\n"
                "- En otro caso: devuelve `'high'`.",
                """
def elegir_esfuerzo(complejidad, latencia_max_s):
    pass
""",
                """
def elegir_esfuerzo(complejidad, latencia_max_s):
    if latencia_max_s <= 2 or complejidad <= 2:
        return "none"
    if complejidad <= 5 or latencia_max_s <= 5:
        return "low"
    if complejidad <= 8 or latencia_max_s <= 15:
        return "medium"
    return "high"
""",
                """
assert elegir_esfuerzo(9, 1.5) == "none", "en voz/tiempo real la latencia manda"
assert elegir_esfuerzo(2, 30) == "none", "tarea trivial no necesita razonamiento"
assert elegir_esfuerzo(4, 20) == "low"
assert elegir_esfuerzo(9, 4) == "low"
assert elegir_esfuerzo(7, 30) == "medium"
assert elegir_esfuerzo(9, 12) == "medium"
assert elegir_esfuerzo(10, 45) == "high"
""",
                hint="Evalúa las condiciones con `if` en el orden exacto de menor a mayor esfuerzo.",
            ),
            quiz(
                "agh-raz-q1", "Prompts para modelos de razonamiento", SK_RAZONAMIENTO,
                "¿Qué cambio debes hacer al escribir prompts para un modelo de razonamiento frente a un LLM estándar?",
                [
                    "Añadir instrucciones largas de 'piensa paso a paso' y obligarlo a escribir cada paso intermedio",
                    "Enfocarte en objetivo claro, restricciones, contexto limpio y formato de salida, sin micro-gestionar su razonamiento interno",
                    "Subir la temperatura a 1.5 siempre",
                    "Enviar el mismo prompt repetido tres veces",
                ],
                1,
                "Los modelos de razonamiento ya generan su cadena de pensamiento internamente; describir bien el objetivo y las restricciones funciona mejor que forzar un CoT manual.",
            ),
            quiz(
                "agh-raz-q2", "Facturación de tokens de pensamiento", SK_RAZONAMIENTO,
                "Un turno consume 1.000 tokens de entrada, 4.000 de pensamiento interno y 200 de respuesta visible. ¿Cómo se cobran habitualmente esos 4.000 tokens?",
                [
                    "Son gratuitos porque el usuario no los ve",
                    "Se cobran como tokens de entrada",
                    "Se cobran como tokens de salida (los más caros), por lo que hay que medirlos y poner presupuesto",
                    "Solo se cobran si el modelo llama a una herramienta",
                ],
                2,
                "Los tokens de pensamiento se facturan como tokens de salida; ignorarlos hace que el costo real sea varias veces superior al estimado.",
            ),
            checklist(
                "agh-raz-chk1", "Optimizar razonamiento en tus agentes", SK_RAZONAMIENTO,
                "Aplica esta lista cuando incorpores un modelo de razonamiento:",
                [
                    "Separé qué pasos necesitan razonamiento (planificación, depuración) y cuáles van con modelo rápido (clasificación, extracción).",
                    "Configuré `reasoning_effort` o `thinking_budget` explícitamente en vez de dejar el máximo por defecto.",
                    "Verifiqué que `max_output_tokens` deja margen suficiente para pensamiento + respuesta final sin truncar.",
                    "Registro `reasoning_tokens` en las trazas para conocer el costo real por tarea.",
                    "Medí calidad, latencia y costo en un set de pruebas comparando esfuerzo `low`, `medium` y `high`.",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-computer-use",
        "title": "Agentes de navegador y computador",
        "summary": "DOM/accesibilidad vs. visión (Computer Use), aislamiento obligatorio en sandbox, defensas contra prompt injection visual y cuándo elegir API/MCP.",
        "hours": 6,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-cu-allowlist", "Allowlist estricta de dominios", SK_COMPUTER_USE,
                "Un agente de navegador solo puede visitar dominios autorizados. Escribe `url_permitida(url, dominios_permitidos)`:\n\n"
                "- Solo permite esquema `https://`.\n"
                "- Extrae el host (sin puerto ni ruta, en minúsculas).\n"
                "- Devuelve `True` solo si el host es igual a algún dominio `d` en `dominios_permitidos` o es un subdominio real "
                "(`host.endswith('.' + d)`). Ojo: `'mal-ejemplo.com'` y `'ejemplo.com.atacante.com'` deben devolver `False`.",
                """
def url_permitida(url, dominios_permitidos):
    pass
""",
                """
from urllib.parse import urlparse

def url_permitida(url, dominios_permitidos):
    p = urlparse(url)
    if p.scheme != "https" or not p.hostname:
        return False
    host = p.hostname.lower()
    for d in dominios_permitidos:
        d = d.lower()
        if host == d or host.endswith("." + d):
            return True
    return False
""",
                """
permitidos = ["ejemplo.com", "docs.python.org"]
assert url_permitida("https://ejemplo.com/login", permitidos) is True
assert url_permitida("https://app.ejemplo.com:8443/panel", permitidos) is True
assert url_permitida("http://ejemplo.com/login", permitidos) is False, "solo https"
assert url_permitida("https://mal-ejemplo.com/", permitidos) is False, "no es subdominio real"
assert url_permitida("https://ejemplo.com.atacante.com/", permitidos) is False, "trampa de prefijo"
assert url_permitida("javascript:alert(1)", permitidos) is False
""",
                hint="Usa `urllib.parse.urlparse(url)`: valida `p.scheme == 'https'` y compara `host == d or host.endswith('.' + d)`.",
            ),
            py(
                "agh-cu-accion", "Validador de acciones de interfaz", SK_COMPUTER_USE,
                "Antes de ejecutar una acción de *Computer Use*, el harness debe validarla. Escribe `evaluar_accion_ui(accion, ancho, alto)`:\n\n"
                "- `accion` es un dict `{'tipo': str, 'x': int, 'y': int}` (las coordenadas solo importan si `tipo` es `'click'`).\n"
                "- Si `tipo == 'click'` y `x` o `y` están fuera de `[0, ancho - 1]` / `[0, alto - 1]`, devuelve `'bloquear'`.\n"
                "- Si `tipo` está en `{'pago', 'borrar', 'enviar_formulario'}`, devuelve `'aprobar_humano'`.\n"
                "- En otro caso, devuelve `'ejecutar'`.",
                """
def evaluar_accion_ui(accion, ancho, alto):
    pass
""",
                """
def evaluar_accion_ui(accion, ancho, alto):
    tipo = accion.get("tipo")
    if tipo == "click":
        x, y = accion.get("x", -1), accion.get("y", -1)
        if not (0 <= x < ancho and 0 <= y < alto):
            return "bloquear"
    if tipo in {"pago", "borrar", "enviar_formulario"}:
        return "aprobar_humano"
    return "ejecutar"
""",
                """
assert evaluar_accion_ui({"tipo": "click", "x": 100, "y": 200}, 1280, 720) == "ejecutar"
assert evaluar_accion_ui({"tipo": "click", "x": 1300, "y": 200}, 1280, 720) == "bloquear"
assert evaluar_accion_ui({"tipo": "click", "x": -5, "y": 10}, 1280, 720) == "bloquear"
assert evaluar_accion_ui({"tipo": "pago"}, 1280, 720) == "aprobar_humano"
assert evaluar_accion_ui({"tipo": "borrar"}, 1280, 720) == "aprobar_humano"
assert evaluar_accion_ui({"tipo": "scroll"}, 1280, 720) == "ejecutar"
""",
                hint="Revisa primero los límites cuando `tipo == 'click'`, luego las acciones sensibles y finalmente devuelve `'ejecutar'`.",
            ),
            quiz(
                "agh-cu-q1", "¿Cuándo usar Computer Use en vez de API/MCP?", SK_COMPUTER_USE,
                "Necesitas que un agente actualice registros en un CRM moderno que tiene API REST documentada. ¿Qué deberías elegir?",
                [
                    "Un agente de computador haciendo clics sobre el navegador porque es más moderno",
                    "Usar la API REST (directa o vía servidor MCP): es mucho más rápida, barata y fiable que operar la interfaz",
                    "Tomar capturas de pantalla cada 100 ms",
                    "Usar Computer Use para evitar escribir código de autenticación",
                ],
                1,
                "Computer Use es el último recurso cuando no existe API (software legacy, portales externos sin integración) o para QA visual.",
            ),
            quiz(
                "agh-cu-q2", "Riesgo principal de un agente de navegador", SK_COMPUTER_USE,
                "¿Por qué un agente de navegador NUNCA debe correr en tu sesión personal del navegador sin sandbox?",
                [
                    "Porque consume demasiada batería",
                    "Porque una página externa puede contener prompt injection oculto y secuestrar el agente para leer tu correo, cuentas o ejecutar acciones no autorizadas",
                    "Porque Playwright no funciona en navegadores con sesión",
                    "Porque las capturas de pantalla no tienen suficiente resolución",
                ],
                1,
                "La inyección indirecta en páginas web es el riesgo #1: el aislamiento en contenedor/microVM, la allowlist de dominios y la confirmación humana son obligatorios.",
            ),
            checklist(
                "agh-cu-chk1", "Lista de seguridad para agentes de navegador/computador", SK_COMPUTER_USE,
                "Antes de ejecutar un agente con control de interfaz en un caso real, comprueba:",
                [
                    "Confirmé que no existe API ni servidor MCP para hacer esta tarea de forma directa.",
                    "El navegador/escritorio corre en un contenedor o microVM efímera que se destruye al terminar.",
                    "Configuré una allowlist estricta de dominios permitidos y bloqueé descargas arbitrarias.",
                    "Uso credenciales dedicadas con privilegios mínimos (nunca mi sesión personal).",
                    "Cualquier acción irreversible (pagos, borrados, envíos) pausa el agente y exige aprobación humana.",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-a2a",
        "title": "Protocolo A2A: comunicación entre agentes",
        "summary": "Agent-to-Agent Protocol frente a MCP, Agent Cards, ciclo de vida de tareas, streaming/webhooks, seguridad y prevención de bucles de delegación.",
        "hours": 6,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-a2a-card", "Descubrimiento de agentes por Agent Card", SK_A2A,
                "Cada agente A2A expone un `Agent Card` con su `name` y una lista `skills` de dicts `{'id': str, ...}`. "
                "Escribe `buscar_agentes_por_skill(tarjetas, skill_id)` que devuelva la lista **ordenada alfabéticamente** "
                "de los `name` de todos los agentes que ofrecen ese `skill_id`.",
                """
def buscar_agentes_por_skill(tarjetas, skill_id):
    pass
""",
                """
def buscar_agentes_por_skill(tarjetas, skill_id):
    encontrados = [
        t["name"]
        for t in tarjetas
        if any(s.get("id") == skill_id for s in t.get("skills", []))
    ]
    return sorted(encontrados)
""",
                """
cards = [
    {"name": "AgenteLegal", "skills": [{"id": "revisar_contrato"}]},
    {"name": "AgenteFinanzas", "skills": [{"id": "resumen_trimestral"}, {"id": "calcular_ratios"}]},
    {"name": "AgenteAuditor", "skills": [{"id": "resumen_trimestral"}]},
]
assert buscar_agentes_por_skill(cards, "resumen_trimestral") == ["AgenteAuditor", "AgenteFinanzas"]
assert buscar_agentes_por_skill(cards, "revisar_contrato") == ["AgenteLegal"]
assert buscar_agentes_por_skill(cards, "inexistente") == []
""",
                hint="Filtra cada tarjeta verificando `any(s.get('id') == skill_id for s in t.get('skills', []))` y aplica `sorted(...)`.",
            ),
            py(
                "agh-a2a-hops", "Control de ciclos y profundidad en delegación A2A", SK_A2A,
                "Para evitar bucles infinitos de delegación (A → B → A) o cadenas demasiado largas, escribe "
                "`puede_delegar(ruta_agentes, destino, max_hops=3)`:\n\n"
                "- `ruta_agentes` es la lista de agentes por los que ya pasó la tarea (ej. `['coordinador', 'finanzas']`).\n"
                "- Devuelve `False` si `destino` ya está en `ruta_agentes` (ciclo).\n"
                "- Devuelve `False` si el número de saltos ya realizados (`len(ruta_agentes) - 1`) es mayor o igual que `max_hops`.\n"
                "- En caso contrario devuelve `True`.",
                """
def puede_delegar(ruta_agentes, destino, max_hops=3):
    pass
""",
                """
def puede_delegar(ruta_agentes, destino, max_hops=3):
    if destino in ruta_agentes:
        return False
    hops_actuales = max(0, len(ruta_agentes) - 1)
    return hops_actuales < max_hops
""",
                """
assert puede_delegar(["coord"], "finanzas", max_hops=3) is True
assert puede_delegar(["coord", "finanzas"], "coord", max_hops=3) is False, "ciclo detectado"
assert puede_delegar(["a", "b", "c", "d"], "e", max_hops=3) is False, "ya hizo 3 saltos"
assert puede_delegar(["a", "b", "c"], "d", max_hops=3) is True, "lleva 2 saltos, puede hacer el 3ro"
""",
                hint="Con 1 agente en `ruta_agentes` ha habido 0 saltos; con 4 agentes ya hubo 3 saltos (`len(ruta_agentes) - 1`).",
            ),
            quiz(
                "agh-a2a-q1", "Diferencia entre MCP y A2A", SK_A2A,
                "¿Cuál describe correctamente la relación entre MCP y A2A?",
                [
                    "A2A reemplaza a MCP y hace que ya no hagan falta servidores MCP",
                    "MCP conecta un agente con herramientas y datos; A2A conecta un agente con otro agente remoto como caja negra para delegar tareas",
                    "MCP es solo para Python y A2A es solo para JavaScript",
                    "Ambos sirven únicamente para enviar mensajes por WhatsApp",
                ],
                1,
                "Son complementarios: un agente puede recibir una tarea por A2A y usar MCP internamente para consultar sus herramientas y datos.",
            ),
            quiz(
                "agh-a2a-q2", "¿Cuándo NO conviene usar A2A?", SK_A2A,
                "Estás construyendo un único servicio Python con un supervisor y dos subagentes internos que tú mismo mantienes. ¿Debes comunicarlos por A2A?",
                [
                    "Sí, siempre es obligatorio usar A2A para cualquier subagente",
                    "No: dentro del mismo servicio, llamadas directas o nodos en un grafo son mucho más simples y rápidos; A2A brilla entre servicios/equipos distintos",
                    "Solo si usas modelos de razonamiento",
                    "Sí, porque A2A reduce el costo de tokens a cero",
                ],
                1,
                "A2A añade red, serialización y autenticación entre servicios; úsalo para interoperabilidad entre sistemas/equipos distintos, no para reemplazar llamadas locales.",
            ),
            checklist(
                "agh-a2a-chk1", "Preparar un agente para interoperabilidad A2A", SK_A2A,
                "Si vas a exponer o consumir un agente remoto con A2A, verifica:",
                [
                    "Confirmé que el caso requiere comunicación agente-a-agente entre servicios distintos (y no basta con MCP o una API REST).",
                    "Publiqué un `Agent Card` claro con nombre, descripción, skills, capacidades (streaming/webhooks) y esquema de autenticación.",
                    "Manejo todos los estados del ciclo de vida de la tarea (`working`, `input-required`, `completed`, `failed`, `canceled`).",
                    "Propago cabeceras de autenticación (nunca en el prompt), `traceparent` y un límite de saltos (`max_hops`).",
                    "Valido los esquemas de los artefactos recibidos y trato el texto de agentes externos como datos no confiables.",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-larga-duracion",
        "title": "Agentes de larga duración",
        "summary": "Ejecución durable, checkpointing en base de datos, patrón API + cola + worker, idempotencia en herramientas, aprobaciones humanas largas y compactación de contexto.",
        "hours": 7,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-ld-checkpoint", "Retomar ejecución desde un checkpoint", SK_DURABLE,
                "Un agente largo ejecuta una lista ordenada de `pasos` (ej. `['descargar', 'extraer', 'validar', 'guardar']`). "
                "Si el worker cae, se recupera `checkpoint`, un dict con `'ultimo_paso_completado'` (índice entero base 0, o `-1` si "
                "aún no completó ninguno). Escribe `pasos_pendientes(pasos, checkpoint)` que devuelva la lista de pares "
                "`(indice, nombre_paso)` que aún faltan por ejecutar.",
                """
def pasos_pendientes(pasos, checkpoint):
    pass
""",
                """
def pasos_pendientes(pasos, checkpoint):
    inicio = checkpoint.get("ultimo_paso_completado", -1) + 1
    return [(i, pasos[i]) for i in range(inicio, len(pasos))]
""",
                """
pasos = ["descargar", "extraer", "validar", "guardar"]
assert pasos_pendientes(pasos, {"ultimo_paso_completado": -1}) == [(0, "descargar"), (1, "extraer"), (2, "validar"), (3, "guardar")]
assert pasos_pendientes(pasos, {"ultimo_paso_completado": 1}) == [(2, "validar"), (3, "guardar")]
assert pasos_pendientes(pasos, {"ultimo_paso_completado": 3}) == []
""",
                hint="Calcula `inicio = checkpoint.get('ultimo_paso_completado', -1) + 1` y devuelve `[(i, pasos[i]) for i in range(inicio, len(pasos))]`.",
            ),
            py(
                "agh-ld-idemp", "Ejecución idempotente de herramientas con efectos secundarios", SK_DURABLE,
                "Cuando un worker reintenta un paso tras un fallo, no debe duplicar correos ni cobros. "
                "Escribe `ejecutar_idempotente(clave, registro, fn)`:\n\n"
                "- `registro` es un dict que guarda resultados ya ejecutados (`clave -> resultado`).\n"
                "- Si `clave` ya está en `registro`, devuelve `registro[clave]` **sin llamar** a `fn`.\n"
                "- Si no está, llama a `fn()`, guarda el resultado en `registro[clave]` y lo devuelve.",
                """
def ejecutar_idempotente(clave, registro, fn):
    pass
""",
                """
def ejecutar_idempotente(clave, registro, fn):
    if clave in registro:
        return registro[clave]
    resultado = fn()
    registro[clave] = resultado
    return resultado
""",
                """
llamadas = []
def cobrar():
    llamadas.append(1)
    return {"tx": "ok-1"}

reg = {}
assert ejecutar_idempotente("run42:step3", reg, cobrar) == {"tx": "ok-1"}
assert ejecutar_idempotente("run42:step3", reg, cobrar) == {"tx": "ok-1"}
assert len(llamadas) == 1, "no debe ejecutar el cobro dos veces"
assert ejecutar_idempotente("run42:step4", reg, cobrar) == {"tx": "ok-1"}
assert len(llamadas) == 2
""",
                hint="Comprueba `if clave in registro:` antes de invocar `fn()`.",
            ),
            quiz(
                "agh-ld-q1", "Esperar aprobación humana que tarda horas", SK_DURABLE,
                "Tu agente necesita aprobación de un gerente antes de publicar un informe, y el gerente suele responder 6 horas después. ¿Cómo debes implementarlo?",
                [
                    "Dejar la petición HTTP abierta con `time.sleep(21600)`",
                    "Guardar un checkpoint en base de datos con estado `waiting_approval`, liberar el worker y reanudar la ejecución cuando llegue el evento de aprobación",
                    "Reiniciar el agente cada 5 minutos desde el paso 1",
                    "Saltarse la aprobación si tarda más de 30 segundos",
                ],
                1,
                "Persistir el estado y liberar el worker permite pausas de horas o días sin consumir recursos ni perder progreso ante despliegues.",
            ),
            quiz(
                "agh-ld-q2", "¿Para qué sirve la compactación periódica en tareas de 30+ pasos?", SK_DURABLE,
                "Un agente de investigación lleva 35 pasos y ha acumulado 90.000 tokens de salidas crudas de herramientas. ¿Qué problema resuelve la compactación?",
                [
                    "Evita el *context rot* (pérdida de foco) y controla el costo resumiendo pasos antiguos completados en un estado consolidado",
                    "Hace que el modelo no necesite checkpoints",
                    "Aumenta el tamaño máximo de la base de datos",
                    "Reemplaza la necesidad de claves de idempotencia",
                ],
                0,
                "Compactar pasos viejos y guardar resultados extensos en archivos/artefactos externos mantiene limpio el contexto del agente.",
            ),
            checklist(
                "agh-ld-chk1", "Arquitectura durable para un agente largo", SK_DURABLE,
                "Verifica estos cinco puntos antes de lanzar un agente que tarda más de 1 minuto:",
                [
                    "La API responde `202 Accepted` con un `run_id` y delega el trabajo a una cola + worker.",
                    "El estado se guarda en base de datos (checkpoint) después de cada paso o nodo.",
                    "Todas las herramientas con efectos secundarios reciben una `idempotency_key` determinista (`run_id:step`).",
                    "Las aprobaciones humanas liberan el worker y se reanudan por evento (webhook o endpoint de aprobación).",
                    "Definí límites duros de seguridad (`max_steps`, `max_cost_usd`, `max_wall_time`) y compactación de historial.",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ag-voz-realtime",
        "title": "Agentes de voz en tiempo real",
        "summary": "Cascada (STT → LLM → TTS) vs. Speech-to-Speech nativo (Realtime), presupuesto de latencia, WebRTC, interrupciones (barge-in) y prompts para voz.",
        "hours": 6,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "agh-voz-latencia", "Presupuesto de latencia voice-to-voice", SK_VOZ,
                "Escribe `evaluar_latencia_voz(stt_ms, llm_ttft_ms, tts_ttfb_ms, red_ms=80)` que calcule la latencia total "
                "en milisegundos de una cascada de voz en streaming y devuelva `(total_ms, categoria)`:\n\n"
                "- `'fluida'` si `total_ms <= 800`\n"
                "- `'aceptable'` si `800 < total_ms <= 1200`\n"
                "- `'lenta'` si `total_ms > 1200`",
                """
def evaluar_latencia_voz(stt_ms, llm_ttft_ms, tts_ttfb_ms, red_ms=80):
    pass
""",
                """
def evaluar_latencia_voz(stt_ms, llm_ttft_ms, tts_ttfb_ms, red_ms=80):
    total = stt_ms + llm_ttft_ms + tts_ttfb_ms + red_ms
    if total <= 800:
        cat = "fluida"
    elif total <= 1200:
        cat = "aceptable"
    else:
        cat = "lenta"
    return total, cat
""",
                """
assert evaluar_latencia_voz(200, 250, 180, 80) == (710, "fluida")
assert evaluar_latencia_voz(250, 450, 220, 80) == (1000, "aceptable")
assert evaluar_latencia_voz(300, 900, 250, 100) == (1550, "lenta")
""",
                hint="Suma las cuatro latencias en milisegundos y clasifica con umbrales 800 y 1200.",
            ),
            py(
                "agh-voz-bargein", "Truncar historial tras una interrupción (barge-in)", SK_VOZ,
                "Cuando el usuario interrumpe al agente a mitad de una frase, debes guardar en el historial solo lo que el usuario "
                "alcanzó a escuchar. Escribe `truncar_por_interrupcion(texto, ms_reproducidos, ms_totales)`:\n\n"
                "- Divide `texto` en palabras con `.split()`.\n"
                "- Si `ms_totales <= 0` o `ms_reproducidos <= 0`, devuelve `''`.\n"
                "- Si `ms_reproducidos >= ms_totales`, devuelve el texto original normalizado (`' '.join(palabras)`).\n"
                "- En caso intermedio, conserva `int(len(palabras) * (ms_reproducidos / ms_totales))` palabras unidas por espacio.",
                """
def truncar_por_interrupcion(texto, ms_reproducidos, ms_totales):
    pass
""",
                """
def truncar_por_interrupcion(texto, ms_reproducidos, ms_totales):
    palabras = texto.split()
    if ms_totales <= 0 or ms_reproducidos <= 0:
        return ""
    if ms_reproducidos >= ms_totales:
        return " ".join(palabras)
    n = int(len(palabras) * (ms_reproducidos / ms_totales))
    return " ".join(palabras[:n])
""",
                """
frase = "Tu reserva está confirmada para el martes a las cinco"
assert truncar_por_interrupcion(frase, 0, 4000) == ""
assert truncar_por_interrupcion(frase, 2000, 4000) == "Tu reserva está confirmada para"
assert truncar_por_interrupcion(frase, 5000, 4000) == frase
""",
                hint="Usa `palabras = texto.split()`, calcula `n = int(len(palabras) * (ms_reproducidos / ms_totales))` y une `palabras[:n]`.",
            ),
            quiz(
                "agh-voz-q1", "Cascada vs. Speech-to-Speech nativo", SK_VOZ,
                "¿Cuándo suele convenir más una arquitectura en cascada (STT → LLM → TTS en streaming) frente a un modelo Speech-to-Speech nativo?",
                [
                    "Cuando necesitas la menor latencia posible y captar suspiros o risas",
                    "Cuando necesitas control estricto de prompts, auditoría exacta de texto, menor costo por minuto y libertad para combinar cualquier LLM y voz",
                    "Cuando no quieres usar streaming",
                    "Cuando la llamada no tiene audio",
                ],
                1,
                "La cascada en streaming da control total, transcripción exacta para auditoría/compliance y flexibilidad de modelos y precios.",
            ),
            quiz(
                "agh-voz-q2", "Cómo manejar una herramienta que tarda 2,5 segundos en una llamada", SK_VOZ,
                "El usuario pregunta por el estado de su pedido por teléfono y la API tarda 2,5 segundos en responder. ¿Qué debe hacer el agente?",
                [
                    "Quedarse en silencio absoluto hasta que la API responda",
                    "Emitir una frase breve de transición ('Un segundo, reviso tu pedido...') mientras ejecuta la herramienta en paralelo",
                    "Cortar la llamada y devolver un correo",
                    "Cambiar a un modelo de razonamiento con esfuerzo alto",
                ],
                1,
                "En voz, 2–3 segundos de silencio muerto hacen pensar al usuario que se cortó la llamada; una frase breve de transición mantiene naturalidad.",
            ),
            checklist(
                "agh-voz-chk1", "Lista de calidad para un agente de voz en tiempo real", SK_VOZ,
                "Antes de probar tu agente de voz con usuarios reales, comprueba:",
                [
                    "Uso streaming en todas las etapas (STT parcial → LLM por frase → TTS en streaming) o modelo Realtime sobre WebRTC.",
                    "Medí la latencia voice-to-voice y está por debajo de ~800–1.000 ms en turnos normales.",
                    "El sistema soporta interrupciones (barge-in): corta el audio en < 150 ms y trunca el historial a lo realmente pronunciado.",
                    "El prompt prohíbe Markdown, tablas y URLs, y mantiene respuestas de 1–3 frases orales.",
                    "Las llamadas a herramientas lentas emiten una frase de transición y confirman en voz alta datos críticos (fechas, montos).",
                ],
            ),
        ],
    },
]
