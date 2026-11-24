"""Tema: Laboratorio con el SDK de un LLM (primer proyecto con llamadas reales)."""

from .._helpers import checklist, parsons, predict, py, quiz  # noqa: F401

SKILL = "IA: SDK y llamadas a modelos"

TOPIC = {
    "slug": "ia-sdk-lab",
    "phase": "ai-engineer",
    "title": "Laboratorio: tu primer proyecto con el SDK de un LLM",
    "summary": "Laboratorio guiado en tu máquina: clave y entorno, primera llamada, historial, streaming, una herramienta, "
               "errores y reintentos, registro de costos, prompt caching, lotes y cliente asíncrono. Cierra con un asistente de terminal.",
    "hours": 8,
    "theory": "Ver backend/app/content/teoria/ia-sdk-lab.md.",
    "exercises": [
        checklist(
            "sdk-lab-pasos",
            "Laboratorio paso a paso",
            SKILL,
            "Haz el laboratorio de la teoría **en tu ordenador**, en orden, y marca cada paso cuando lo hayas visto funcionar "
            "con tus propios ojos. No marques nada que solo hayas leído.",
            [
                "Paso 1: tengo la carpeta del proyecto con el entorno virtual activado, `anthropic` y `python-dotenv` instalados, "
                "y `git status` NO muestra el archivo `.env`.",
                "Paso 1: configuré un límite de gasto en la consola del proveedor y copié el identificador del modelo desde la documentación oficial.",
                "Paso 2: hice mi primera llamada, imprimí el objeto completo y localicé `content`, `stop_reason` y `usage`.",
                "Paso 3: comprobé con dos llamadas separadas que el modelo no recuerda, y con el bucle de chat vi crecer los tokens de entrada turno a turno.",
                "Paso 4: provoqué una respuesta cortada con un `max_tokens` bajo y vi `stop_reason == \"max_tokens\"`; probé `temperature` y anoté qué pasó con mi modelo.",
                "Paso 5: vi la respuesta aparecer poco a poco con streaming y obtuve el uso de tokens con `get_final_message()`.",
                "Paso 6: vi las dos vueltas del bucle de la herramienta (`tool_use` y luego `end_turn`) y la respuesta usó la hora real de mi máquina.",
                "Paso 7: provoqué un error de autenticación, un timeout y un modelo inexistente, y leí el mensaje de cada uno.",
                "Paso 8: mi chat escribe una línea por llamada en `llamadas.jsonl` con tokens y costo, usando precios copiados de la página oficial.",
                "Paso 9: ejecuté dos veces una llamada con un prefijo largo en caché y vi `cache_read_input_tokens` mayor que cero en la segunda.",
                "Paso 11: clasifiqué varios textos a la vez con el cliente asíncrono y un semáforo, y medí que tarda menos que una a una.",
            ],
        ),
        py(
            "sdk-preparar-mensajes",
            "Preparar el historial de una conversación",
            SKILL,
            "El modelo no recuerda nada: en cada turno le envías la conversación. Escribe `preparar_mensajes(historial, nuevo, max_mensajes)` "
            "que devuelva la lista de mensajes que se enviará a la API.\n\n"
            "- `historial` es una lista de diccionarios `{'role': 'user' | 'assistant', 'content': texto}`. **No la modifiques**: devuelve una lista nueva.\n"
            "- Añade al final el mensaje del usuario con `nuevo` sin espacios sobrantes (`strip`). Si `nuevo` queda vacío, lanza `ValueError` "
            "(la API rechaza mensajes vacíos).\n"
            "- Para no enviar conversaciones enormes, conserva solo los **últimos** `max_mensajes` mensajes.\n"
            "- Tras recortar, la conversación debe empezar por un mensaje `user`: si el primero es del `assistant`, quítalo.",
            starter="""
def preparar_mensajes(historial, nuevo, max_mensajes):
    # 1) limpia y valida `nuevo`
    # 2) crea una lista NUEVA con el historial y el mensaje nuevo
    # 3) recorta a los ultimos max_mensajes
    # 4) asegura que el primero sea del usuario
    pass
""",
            solution="""
def preparar_mensajes(historial, nuevo, max_mensajes):
    texto = nuevo.strip()
    if texto == "":
        raise ValueError("El mensaje no puede estar vacio")
    mensajes = historial + [{"role": "user", "content": texto}]
    mensajes = mensajes[-max_mensajes:]
    if mensajes[0]["role"] == "assistant":
        mensajes = mensajes[1:]
    return mensajes
""",
            tests="""
h = [
    {"role": "user", "content": "Me llamo Ana."},
    {"role": "assistant", "content": "Hola, Ana."},
]
r = preparar_mensajes(h, "  Como me llamo?  ", 10)
assert r == h + [{"role": "user", "content": "Como me llamo?"}], "Debe devolver el historial mas el mensaje nuevo, sin espacios sobrantes"
assert len(h) == 2, "No modifiques la lista historial: crea una lista nueva"
assert r is not h, "Debe devolver una lista nueva"

assert preparar_mensajes([], "Hola", 4) == [{"role": "user", "content": "Hola"}], "Con historial vacio solo va el mensaje nuevo"

largo = [
    {"role": "user", "content": "u1"},
    {"role": "assistant", "content": "a1"},
    {"role": "user", "content": "u2"},
    {"role": "assistant", "content": "a2"},
]
r = preparar_mensajes(largo, "u3", 3)
assert [m["content"] for m in r] == ["u2", "a2", "u3"], "Con max_mensajes=3 deben quedar los 3 ultimos"

r = preparar_mensajes(largo, "u3", 4)
assert [m["content"] for m in r] == ["u2", "a2", "u3"], "Si tras recortar el primero es del assistant, hay que quitarlo"
assert r[0]["role"] == "user", "La conversacion debe empezar por un mensaje del usuario"

for vacio in ["", "    "]:
    try:
        preparar_mensajes(h, vacio, 10)
    except ValueError:
        pass
    else:
        raise AssertionError("Un mensaje vacio o solo con espacios debe lanzar ValueError")
assert len(h) == 2, "Aunque el mensaje sea invalido, el historial no debe cambiar"
""",
            hint="`historial + [mensaje]` crea una lista nueva (append modificaría la original). `lista[-n:]` da los últimos n elementos.",
        ),
        py(
            "sdk-costo-llamadas",
            "Costo de una sesión con caché",
            SKILL,
            "Escribe `costo_sesion(llamadas, tarifas)` que devuelva el costo total en USD, **redondeado a 6 decimales**.\n\n"
            "- `llamadas` es una lista de diccionarios con los tokens de cada llamada. Las claves posibles son `'entrada'`, `'salida'`, "
            "`'cache_escritura'` y `'cache_lectura'`; **si una clave falta, cuenta como 0**.\n"
            "- `tarifas` es un diccionario con esas mismas cuatro claves y el precio en USD **por millón de tokens** de cada tipo.\n"
            "- Costo de una llamada: la suma, para cada tipo, de `tokens × tarifa / 1 000 000`.\n\n"
            "Las tarifas de las pruebas son inventadas para hacer cuentas, no precios reales.",
            starter="""
def costo_sesion(llamadas, tarifas):
    total = 0.0
    # recorre las llamadas y, dentro, los cuatro tipos de token
    return total
""",
            solution="""
def costo_sesion(llamadas, tarifas):
    total = 0.0
    for llamada in llamadas:
        for tipo in ("entrada", "salida", "cache_escritura", "cache_lectura"):
            tokens = llamada.get(tipo, 0)
            total += tokens * tarifas[tipo] / 1_000_000
    return round(total, 6)
""",
            tests="""
tarifas = {"entrada": 3.0, "salida": 15.0, "cache_escritura": 4.0, "cache_lectura": 0.5}

assert costo_sesion([], tarifas) == 0, "Sin llamadas el costo es 0"

una = [{"entrada": 2000, "salida": 500}]
assert costo_sesion(una, tarifas) == 0.0135, "2000 de entrada y 500 de salida deben costar 0.0135 (si falta una clave de cache, cuenta 0)"

sesion = [
    {"entrada": 200, "salida": 100, "cache_escritura": 10000},
    {"entrada": 200, "salida": 100, "cache_lectura": 10000},
    {"entrada": 200, "salida": 100, "cache_lectura": 10000},
]
# llamada 1: 0.0006 + 0.0015 + 0.04 = 0.0421 ; llamadas 2 y 3: 0.0006 + 0.0015 + 0.005 = 0.0071 cada una
assert costo_sesion(sesion, tarifas) == 0.0563, "Revisa que sumas los cuatro tipos de token, cada uno con su tarifa"

otras = {"entrada": 1.0, "salida": 5.0, "cache_escritura": 2.0, "cache_lectura": 0.1}
assert costo_sesion(una, otras) == 0.0045, "Usa las tarifas recibidas como parametro, no valores fijos"

assert costo_sesion([{"entrada": 1, "salida": 1}], otras) == 0.000006, "El resultado debe redondearse a 6 decimales"
""",
            hint="`llamada.get('cache_lectura', 0)` devuelve 0 cuando la clave no existe. Redondea una sola vez, al final, con round(total, 6).",
        ),
        py(
            "sdk-espera-reintento",
            "¿Se reintenta? ¿Con cuánta espera?",
            SKILL,
            "Escribe `espera_reintento(status, intento, base=1.0, tope=30.0)` que decida qué hacer tras un fallo.\n\n"
            "- `status` es el código HTTP del error, o `None` si no hubo respuesta (fallo de red o tiempo agotado).\n"
            "- `intento` es el número del intento que acaba de fallar (1 para el primero).\n"
            "- Si el error **no** se reintenta, devuelve `None`. Se reintentan solo: `None` (red o timeout), `429` y los `5xx` (de 500 a 599).\n"
            "- Si se reintenta, devuelve los segundos de espera exponencial: `base` tras el intento 1, el doble tras el 2, el doble otra vez "
            "tras el 3..., sin superar nunca `tope`.",
            starter="""
def espera_reintento(status, intento, base=1.0, tope=30.0):
    # 1) decide si el error es reintentable
    # 2) calcula base * 2 ** (intento - 1) y limitalo con el tope
    pass
""",
            solution="""
def espera_reintento(status, intento, base=1.0, tope=30.0):
    reintentable = status is None or status == 429 or 500 <= status <= 599
    if not reintentable:
        return None
    espera = base * 2 ** (intento - 1)
    return min(espera, tope)
""",
            tests="""
for codigo in (400, 401, 403, 404):
    assert espera_reintento(codigo, 1) is None, "Un error %d no se reintenta: debe devolver None" % codigo

assert espera_reintento(429, 1) == 1.0, "Tras el primer fallo con 429 se espera `base` (1 segundo)"
assert espera_reintento(429, 2) == 2.0, "Tras el segundo fallo la espera se duplica"
assert espera_reintento(429, 4) == 8.0, "Tras el cuarto fallo: 1 * 2 ** 3 = 8"
assert espera_reintento(500, 1) == 1.0, "Los errores 5xx se reintentan"
assert espera_reintento(503, 3) == 4.0, "Los errores 5xx se reintentan con espera exponencial"
assert espera_reintento(599, 1) == 1.0, "599 tambien es un 5xx"
assert espera_reintento(None, 2) == 2.0, "status None (red o timeout) se reintenta"
assert espera_reintento(429, 10) == 30.0, "La espera nunca supera el tope"
assert espera_reintento(503, 3, base=0.5) == 2.0, "Usa el parametro base: 0.5 * 2 ** 2 = 2"
assert espera_reintento(503, 5, base=1.0, tope=5.0) == 5.0, "Usa el parametro tope"
assert espera_reintento(200, 1) is None, "Solo se reintentan None, 429 y 5xx"
""",
            hint="Comprueba `status is None` antes de comparar con números (None >= 500 da error). `min(espera, tope)` aplica el tope.",
        ),
        py(
            "sdk-bucle-reintentos",
            "Bucle de reintentos contra un cliente que falla",
            SKILL,
            "Escribe `llamar_con_reintentos(llamar, max_intentos, esperar, base=1.0)`.\n\n"
            "- `llamar` es una función sin argumentos que hace la petición: devuelve la respuesta o lanza `ErrorAPI` (ya definida; su atributo "
            "`status` es el código HTTP, o `None` si falló la red).\n"
            "- Si la llamada va bien, devuelve su resultado.\n"
            "- Si falla con un error **reintentable** (`status` `None`, `429` o `5xx`) y quedan intentos, llama a `esperar(segundos)` con la espera "
            "exponencial (`base`, `2*base`, `4*base`...) y vuelve a intentarlo.\n"
            "- Si el error **no** es reintentable, déjalo salir de inmediato (sin esperar ni reintentar).\n"
            "- Como máximo se hacen `max_intentos` llamadas. Si la última también falla, deja salir ese error, **sin esperar después**.\n\n"
            "`esperar` se recibe como parámetro (en el programa real sería `time.sleep`) para poder probar la función sin esperar de verdad: "
            "no uses `time.sleep` directamente.",
            starter="""
class ErrorAPI(Exception):
    def __init__(self, status):
        super().__init__("error de la API: %s" % status)
        self.status = status


def llamar_con_reintentos(llamar, max_intentos, esperar, base=1.0):
    # for intento in range(1, max_intentos + 1):
    #     try: ... return
    #     except ErrorAPI as error: decidir si se relanza (raise) o se espera
    pass
""",
            solution="""
class ErrorAPI(Exception):
    def __init__(self, status):
        super().__init__("error de la API: %s" % status)
        self.status = status


def llamar_con_reintentos(llamar, max_intentos, esperar, base=1.0):
    for intento in range(1, max_intentos + 1):
        try:
            return llamar()
        except ErrorAPI as error:
            s = error.status
            reintentable = s is None or s == 429 or 500 <= s <= 599
            if not reintentable or intento == max_intentos:
                raise
            esperar(base * 2 ** (intento - 1))
""",
            tests="""
class ClienteFalso:
    # Falla con los codigos de `fallos`, en orden, y despues responde bien.
    def __init__(self, fallos):
        self.fallos = list(fallos)
        self.llamadas = 0

    def llamar(self):
        self.llamadas += 1
        if self.fallos:
            raise ErrorAPI(self.fallos.pop(0))
        return "respuesta del modelo"


def probar(fallos, max_intentos, base=1.0):
    cliente = ClienteFalso(fallos)
    esperas = []
    error = None
    resultado = None
    try:
        resultado = llamar_con_reintentos(cliente.llamar, max_intentos, esperas.append, base)
    except ErrorAPI as e:
        error = e
    return resultado, error, cliente.llamadas, esperas


r, e, n, esperas = probar([], 3)
assert r == "respuesta del modelo" and e is None, "Si la llamada va bien, devuelve su resultado"
assert n == 1 and esperas == [], "Si va bien a la primera: una sola llamada y ninguna espera"

r, e, n, esperas = probar([429, 503], 5)
assert r == "respuesta del modelo", "Tras dos fallos temporales debe acabar devolviendo la respuesta"
assert n == 3, "Dos fallos y un exito son 3 llamadas, no %d" % n
assert esperas == [1.0, 2.0], "Las esperas deben ser exponenciales [1.0, 2.0], no %r" % esperas

r, e, n, esperas = probar([None, None, None], 5, base=0.5)
assert r == "respuesta del modelo" and esperas == [0.5, 1.0, 2.0], "status None se reintenta y la espera usa `base`"

r, e, n, esperas = probar([401, 429], 5)
assert e is not None and e.status == 401, "Un 401 debe salir como ErrorAPI, sin reintentar"
assert n == 1 and esperas == [], "Un error no reintentable no espera ni vuelve a llamar"

r, e, n, esperas = probar([429, 400], 5)
assert e is not None and e.status == 400 and n == 2, "Si tras un reintento llega un 400, hay que parar ahi"

r, e, n, esperas = probar([503, 503, 503, 503], 3)
assert e is not None and e.status == 503, "Agotados los intentos, debe salir el ultimo error"
assert n == 3, "Con max_intentos=3 se hacen exactamente 3 llamadas, no %d" % n
assert esperas == [1.0, 2.0], "No se espera despues del ultimo intento fallido: %r" % esperas
""",
            hint="Dentro del `except`, un `raise` sin nada relanza el mismo error. Relanza si no es reintentable o si `intento == max_intentos`; "
                 "si no, llama a `esperar(base * 2 ** (intento - 1))` y deja que el `for` dé otra vuelta.",
        ),
        py(
            "sdk-ensamblar-stream",
            "Ensamblar una respuesta en streaming",
            SKILL,
            "Con streaming, la respuesta llega como una secuencia de eventos. Escribe `ensamblar(eventos)` que reciba una lista de eventos "
            "**simulados** (diccionarios, simplificados respecto a los reales) y devuelva "
            "`{'texto': ..., 'stop_reason': ..., 'tokens_salida': ...}`.\n\n"
            "- Los eventos con `'type': 'content_block_delta'` llevan un `'delta'`. Si `delta['type']` es `'text_delta'`, su `delta['text']` es "
            "un fragmento: únelos todos en orden. Los deltas de otro tipo se ignoran.\n"
            "- El evento con `'type': 'message_delta'` trae `delta['stop_reason']` y `usage['output_tokens']`.\n"
            "- Cualquier otro tipo de evento (`'message_start'`, `'ping'`, `'message_stop'`...) se ignora.\n"
            "- Si la conexión se cortó y nunca llegó `message_delta`, devuelve `stop_reason` `None` y `tokens_salida` `0` con el texto recibido.",
            starter="""
def ensamblar(eventos):
    texto = ""
    stop_reason = None
    tokens_salida = 0
    for evento in eventos:
        pass  # mira evento["type"] y actualiza las tres variables
    return {"texto": texto}
""",
            solution="""
def ensamblar(eventos):
    texto = ""
    stop_reason = None
    tokens_salida = 0
    for evento in eventos:
        if evento["type"] == "content_block_delta":
            delta = evento["delta"]
            if delta["type"] == "text_delta":
                texto += delta["text"]
        elif evento["type"] == "message_delta":
            stop_reason = evento["delta"]["stop_reason"]
            tokens_salida = evento["usage"]["output_tokens"]
    return {"texto": texto, "stop_reason": stop_reason, "tokens_salida": tokens_salida}
""",
            tests="""
def trozo(t):
    return {"type": "content_block_delta", "delta": {"type": "text_delta", "text": t}}

eventos = [
    {"type": "message_start"},
    {"type": "content_block_start"},
    trozo("Una API "),
    {"type": "ping"},
    trozo("es un "),
    trozo("contrato."),
    {"type": "content_block_stop"},
    {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 9}},
    {"type": "message_stop"},
]
r = ensamblar(eventos)
assert r["texto"] == "Una API es un contrato.", "Une los fragmentos de texto en orden; obtuviste %r" % r["texto"]
assert r.get("stop_reason") == "end_turn", "stop_reason sale del evento message_delta"
assert r.get("tokens_salida") == 9, "tokens_salida sale de usage['output_tokens'] del evento message_delta"

con_herramienta = [
    {"type": "message_start"},
    trozo("Voy a consultarlo."),
    {"type": "content_block_delta", "delta": {"type": "input_json_delta", "partial_json": "{}"}},
    {"type": "message_delta", "delta": {"stop_reason": "tool_use"}, "usage": {"output_tokens": 21}},
]
r = ensamblar(con_herramienta)
assert r == {"texto": "Voy a consultarlo.", "stop_reason": "tool_use", "tokens_salida": 21}, "Los deltas que no son text_delta se ignoran"

cortado = [{"type": "message_start"}, trozo("Hola, "), trozo("esto se cor")]
r = ensamblar(cortado)
assert r == {"texto": "Hola, esto se cor", "stop_reason": None, "tokens_salida": 0}, "Sin message_delta: stop_reason None y tokens_salida 0"

assert ensamblar([]) == {"texto": "", "stop_reason": None, "tokens_salida": 0}, "Sin eventos: texto vacio, None y 0"
""",
            hint="Usa if/elif sobre `evento['type']`. Para el texto, comprueba además `evento['delta']['type'] == 'text_delta'` antes de sumar "
                 "`evento['delta']['text']`. No olvides devolver las tres claves.",
        ),
        quiz(
            "sdk-q-cache",
            "Comprobar que la caché funciona",
            SKILL,
            "Marcaste con `cache_control` un system prompt de varias páginas que empieza por `Fecha y hora actual: ...` (con segundos) y sigue con "
            "el manual de la tienda. Tras diez llamadas seguidas, `cache_creation_input_tokens` es alto en todas y `cache_read_input_tokens` "
            "vale 0 en todas. ¿Qué está pasando?",
            [
                "Todo va bien: la caché empieza a leerse a partir de la llamada número veinte",
                "El prompt es demasiado corto para guardarse en caché",
                "El prefijo cambia en cada llamada por la hora, así que siempre se escribe una caché nueva y nunca se lee: estás pagando de más",
                "La caché solo funciona con streaming",
            ],
            2,
            "La caché exige un prefijo idéntico. La hora al principio lo cambia en cada petición: cada llamada escribe (más caro que la entrada "
            "normal) y ninguna lee. Si fuera demasiado corto, los dos contadores valdrían 0. Lo variable debe ir después de la parte marcada, "
            "y el ahorro se confirma viendo `cache_read_input_tokens` mayor que cero.",
        ),
        quiz(
            "sdk-q-lotes",
            "Elegir la forma de llamar",
            SKILL,
            "Un cliente quiere etiquetar por tema sus 40 000 tickets de soporte antiguos para un informe que presentará la semana que viene. "
            "Quiere gastar lo mínimo. ¿Qué le propones?",
            [
                "La API de lotes: el trabajo es masivo, cada ticket es independiente y nadie espera la respuesta al momento, así que se aprovecha el menor precio",
                "Un chat con streaming, para ver cada etiqueta mientras se genera",
                "El cliente asíncrono sin semáforo, lanzando las 40 000 peticiones a la vez",
                "Un bucle síncrono con `temperature` alta para que las etiquetas sean variadas",
            ],
            0,
            "Mucho volumen, peticiones independientes y sin urgencia es el caso típico del procesamiento por lotes, que cuesta menos a cambio de "
            "esperar. El streaming sirve cuando una persona lee la respuesta; 40 000 peticiones simultáneas chocan con los límites de la cuenta "
            "(errores 429); y para clasificar se buscan resultados estables, no variados.",
        ),
        checklist(
            "sdk-mini-proyecto",
            "Mini-proyecto: asistente de terminal",
            SKILL,
            "Construye `asistente.py` (sección 12 de la teoría) y marca cada entregable solo cuando lo hayas **comprobado** como se indica.",
            [
                "Historial: le digo mi nombre, hago otras dos preguntas y después me lo sabe decir.",
                "Streaming: la respuesta aparece poco a poco en la terminal, no de golpe al final.",
                "Herramienta: hago una pregunta que la necesita y el asistente responde con el dato real que devolvió mi función; el bucle tiene un límite de vueltas.",
                "Errores definitivos: con una clave inválida en `.env`, el programa muestra un mensaje claro en español y ninguna traza de Python.",
                "Errores temporales: desconecto la red, envío un mensaje y veo que reintenta con esperas crecientes antes de avisar; al reconectar puedo seguir "
                "conversando sin reiniciar (el historial no quedó con dos mensajes `user` seguidos).",
                "Registro: cada llamada añade una línea a un archivo JSON Lines con modelo, tokens de entrada y salida, motivo de parada y costo.",
                "Resumen: al escribir `salir` se imprimen el número de llamadas, los tokens totales de entrada y de salida y el costo estimado, "
                "y coinciden con la suma de las líneas del registro.",
                "Repositorio: está en GitHub con un README que explica cómo instalarlo y ejecutarlo; `.env` y el archivo de registro no aparecen en el repositorio "
                "y busqué mi clave en el historial de git sin encontrarla.",
            ],
        ),
    ],
}
