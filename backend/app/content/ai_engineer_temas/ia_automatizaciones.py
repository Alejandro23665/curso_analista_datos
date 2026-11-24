"""Tema: automatizaciones e integraciones (webhooks, bots de mensajería y OAuth)."""

from .._helpers import checklist, parsons, predict, py, quiz

SKILL = "IA: automatizaciones e integraciones"

TOPIC = {
    "slug": "ia-automatizaciones",
    "phase": "ai-engineer",
    "title": "Automatizaciones e integraciones: webhooks, bots de mensajería y OAuth",
    "summary": "La parte técnica de lo que vendes: webhooks firmados e idempotentes, bots de Telegram y WhatsApp con estado por chat, "
               "OAuth 2.0 para entrar en las herramientas del cliente, cron y colas, n8n frente a código, y fiabilidad.",
    "hours": 10,
    "theory": "Ver backend/app/content/teoria/ia-automatizaciones.md.",
    "exercises": [
        py(
            "auto-firma-webhook",
            "Verificar la firma de un webhook",
            SKILL,
            "Un emisor firma cada entrega con HMAC-SHA256 y envía la firma en una cabecera con el formato `sha256=<hexadecimal>`. "
            "Escribe `firma_valida(secreto, cuerpo, cabecera)` que devuelva `True` solo si la firma es correcta.\n\n"
            "- `secreto` es un `str`; `cuerpo` son los `bytes` crudos que llegaron; `cabecera` es un `str` o `None`.\n"
            "- Si `cabecera` es `None`, está vacía o no empieza por `sha256=`, devuelve `False`.\n"
            "- Calcula el HMAC-SHA256 del cuerpo con el secreto, en hexadecimal, y compáralo con lo que viene después del prefijo "
            "usando `hmac.compare_digest` (no `==`).",
            starter="""
import hashlib
import hmac

PREFIJO = "sha256="

def firma_valida(secreto, cuerpo, cabecera):
    # 1. Rechaza si no hay cabecera o no trae el prefijo.
    # 2. Calcula la firma esperada (recuerda: hmac trabaja con bytes).
    # 3. Compara en tiempo constante.
    pass
""",
            solution="""
import hashlib
import hmac

PREFIJO = "sha256="

def firma_valida(secreto, cuerpo, cabecera):
    if not cabecera or not cabecera.startswith(PREFIJO):
        return False
    recibida = cabecera[len(PREFIJO):]
    esperada = hmac.new(secreto.encode(), cuerpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperada, recibida)
""",
            tests="""
CUERPO = b'{"id": "evt_1", "tipo": "pago", "monto": 50}'
HEX = "2ccb693fa97b68fe144529d7fa4e3c881435fdc1d1f9342898518d1d29f7e692"
FIRMA = "sha256=" + HEX

assert firma_valida("clave-de-prueba", CUERPO, FIRMA) is True, "Una firma correcta debe devolver True"
assert firma_valida("otra-clave", CUERPO, FIRMA) is False, "Con otro secreto la firma no debe coincidir"
assert firma_valida("clave-de-prueba", CUERPO + b" ", FIRMA) is False, "Si el cuerpo cambia (aunque sea un espacio), la firma no vale"
assert firma_valida("clave-de-prueba", CUERPO, None) is False, "Sin cabecera se rechaza"
assert firma_valida("clave-de-prueba", CUERPO, "") is False, "Con la cabecera vacia se rechaza"
assert firma_valida("clave-de-prueba", CUERPO, HEX) is False, "Sin el prefijo sha256= se rechaza"
assert firma_valida("clave-de-prueba", CUERPO, "sha256=") is False, "Un prefijo sin firma se rechaza"
assert firma_valida("clave-de-prueba", CUERPO, "sha256=" + HEX[:-1] + "0") is False, "Una firma con un caracter distinto se rechaza"
""",
            hint="`hmac.new(clave_en_bytes, cuerpo, hashlib.sha256).hexdigest()` da la firma en hexadecimal. Convierte el secreto con "
                 "`.encode()` y quita el prefijo con un corte: `cabecera[len(PREFIJO):]`.",
        ),
        py(
            "auto-eventos-idempotentes",
            "Procesar eventos sin duplicar",
            SKILL,
            "Un proveedor de pagos te envía eventos y, como reintenta, algunos llegan repetidos. Escribe "
            "`procesar_lote(eventos, procesados)`.\n\n"
            "- `eventos` es una lista de diccionarios como `{\"id\": \"evt_1\", \"cliente\": \"ana\", \"monto\": 50}`.\n"
            "- `procesados` es un `set` con los ids ya procesados en llamadas anteriores (hace el papel de la tabla de la base de "
            "datos). Tu función debe **añadirle** los ids nuevos.\n"
            "- Un evento cuyo id ya está en `procesados` se ignora, también si se repite dentro del mismo lote.\n"
            "- Devuelve un diccionario con la suma de `monto` por cliente, contando solo los eventos nuevos.",
            starter="""
def procesar_lote(eventos, procesados):
    sumas = {}
    for evento in eventos:
        # Si ya lo procesaste, saltalo. Si no, marcalo como procesado y suma su monto.
        pass
    return None
""",
            solution="""
def procesar_lote(eventos, procesados):
    sumas = {}
    for evento in eventos:
        if evento["id"] in procesados:
            continue
        procesados.add(evento["id"])
        cliente = evento["cliente"]
        sumas[cliente] = sumas.get(cliente, 0) + evento["monto"]
    return sumas
""",
            tests="""
vistos = set()
lote1 = [
    {"id": "evt_1", "cliente": "ana", "monto": 50},
    {"id": "evt_2", "cliente": "luis", "monto": 20},
    {"id": "evt_1", "cliente": "ana", "monto": 50},
    {"id": "evt_3", "cliente": "ana", "monto": 5},
]
assert procesar_lote(lote1, vistos) == {"ana": 55, "luis": 20}, "evt_1 llega dos veces en el lote: solo debe sumarse una"
assert vistos == {"evt_1", "evt_2", "evt_3"}, "Debes anadir a `procesados` los ids nuevos"

lote2 = [
    {"id": "evt_2", "cliente": "luis", "monto": 20},
    {"id": "evt_4", "cliente": "luis", "monto": 7},
]
assert procesar_lote(lote2, vistos) == {"luis": 7}, "evt_2 ya se proceso en el lote anterior: es un reintento"
assert "evt_4" in vistos, "evt_4 debe quedar marcado como procesado"
assert procesar_lote(lote2, vistos) == {}, "Repetir el lote completo no debe sumar nada"
assert procesar_lote([], set()) == {}, "Un lote vacio devuelve un diccionario vacio"
""",
            hint="Comprueba `evento[\"id\"] in procesados` antes de hacer nada y usa `continue` para saltarlo. Para acumular: "
                 "`sumas[cliente] = sumas.get(cliente, 0) + monto`.",
        ),
        py(
            "auto-enrutar-mensaje",
            "Enrutar un mensaje según su clasificación",
            SKILL,
            "Un LLM clasificó un mensaje entrante y devolvió un diccionario como `{\"categoria\": \"ventas\", \"confianza\": 0.91}`. "
            "Escribe `enrutar(clasificacion, umbral=0.7)` que devuelva el destino como texto. Aplica las reglas **en este orden**:\n\n"
            "1. Si la categoría es `\"queja\"`, devuelve `\"humano\"`, sea cual sea la confianza.\n"
            "2. Si la confianza es menor que `umbral` (o falta), devuelve `\"humano\"`.\n"
            "3. `\"faq\"` va a `\"bot\"`, `\"ventas\"` a `\"ventas\"` y `\"soporte\"` a `\"soporte\"`.\n"
            "4. Cualquier otra categoría (o si falta) va a `\"humano\"`.",
            starter="""
DESTINOS = {"faq": "bot", "ventas": "ventas", "soporte": "soporte"}

def enrutar(clasificacion, umbral=0.7):
    categoria = clasificacion.get("categoria")
    confianza = clasificacion.get("confianza", 0)
    # tu codigo aqui
    return "bot"
""",
            solution="""
DESTINOS = {"faq": "bot", "ventas": "ventas", "soporte": "soporte"}

def enrutar(clasificacion, umbral=0.7):
    categoria = clasificacion.get("categoria")
    confianza = clasificacion.get("confianza", 0)
    if categoria == "queja":
        return "humano"
    if confianza < umbral:
        return "humano"
    return DESTINOS.get(categoria, "humano")
""",
            tests="""
assert enrutar({"categoria": "faq", "confianza": 0.95}) == "bot", "Una pregunta frecuente con confianza alta la responde el bot"
assert enrutar({"categoria": "ventas", "confianza": 0.8}) == "ventas"
assert enrutar({"categoria": "soporte", "confianza": 0.7}) == "soporte", "Una confianza igual al umbral es suficiente"
assert enrutar({"categoria": "faq", "confianza": 0.69}) == "humano", "Por debajo del umbral se escala a una persona"
assert enrutar({"categoria": "queja", "confianza": 0.99}) == "humano", "Las quejas van siempre a una persona"
assert enrutar({"categoria": "poesia", "confianza": 0.99}) == "humano", "Una categoria desconocida va a una persona"
assert enrutar({"categoria": "faq"}) == "humano", "Si falta la confianza, se escala"
assert enrutar({"confianza": 0.9}) == "humano", "Si falta la categoria, se escala"
assert enrutar({"categoria": "faq", "confianza": 0.8}, umbral=0.9) == "humano", "Debes respetar el umbral que llega como parametro"
assert enrutar({"categoria": "ventas", "confianza": 0.5}, umbral=0.4) == "ventas"
""",
            hint="Escribe primero los casos que escalan (queja, confianza baja) con `return \"humano\"` y deja para el final "
                 "`DESTINOS.get(categoria, \"humano\")`, que cubre las categorías desconocidas.",
        ),
        py(
            "auto-token-refresco",
            "¿Hay que refrescar el token de acceso?",
            SKILL,
            "Guardas los tokens de OAuth de un cliente en un diccionario como "
            "`{\"access_token\": \"...\", \"obtenido_en\": 1000, \"expires_in\": 3600}`: `obtenido_en` es el instante (en segundos) en "
            "que lo recibiste y `expires_in` los segundos que dura. Escribe `necesita_refresco(token, ahora, margen=60)`.\n\n"
            "- Devuelve `True` si `token` es `None` o no tiene `access_token`.\n"
            "- Devuelve `True` si `ahora` ya alcanzó el vencimiento **menos el margen** (se refresca un poco antes para que no "
            "caduque a mitad de una petición).\n"
            "- En cualquier otro caso devuelve `False`.\n\n"
            "`ahora` llega como parámetro (segundos): no uses la hora real.",
            starter="""
def necesita_refresco(token, ahora, margen=60):
    # tu codigo aqui
    return False
""",
            solution="""
def necesita_refresco(token, ahora, margen=60):
    if token is None or not token.get("access_token"):
        return True
    vence_en = token["obtenido_en"] + token["expires_in"]
    return ahora >= vence_en - margen
""",
            tests="""
token = {"access_token": "valor-de-prueba", "obtenido_en": 1000, "expires_in": 3600}   # vence en 4600

assert necesita_refresco(token, 1000) is False, "Recien obtenido no hay que refrescarlo"
assert necesita_refresco(token, 4539) is False, "Falta mas de un minuto para el vencimiento"
assert necesita_refresco(token, 4540) is True, "Al entrar en el margen de 60 s ya hay que refrescar"
assert necesita_refresco(token, 4600) is True, "En el instante del vencimiento hay que refrescar"
assert necesita_refresco(token, 9999) is True, "Un token vencido hay que refrescarlo"
assert necesita_refresco(token, 4539, margen=300) is True, "Debes respetar el margen que llega como parametro"
assert necesita_refresco(token, 4599, margen=0) is False, "Con margen 0 solo se refresca al vencer"
assert necesita_refresco(None, 1000) is True, "Sin token hay que pedir uno"
assert necesita_refresco({"obtenido_en": 1000, "expires_in": 3600}, 1000) is True, "Sin access_token hay que pedir uno"
""",
            hint="El vencimiento es `obtenido_en + expires_in`. Comprueba `token is None` antes de leer sus claves y compara "
                 "`ahora >= vencimiento - margen`.",
        ),
        py(
            "auto-memoria-chat",
            "Memoria por chat con historial limitado",
            SKILL,
            "Escribe `registrar_mensaje(memoria, chat_id, rol, texto, max_mensajes=4)` para guardar el historial de un bot.\n\n"
            "- `memoria` es un diccionario `{chat_id: [mensajes]}` (hace el papel de la base de datos). Si el chat no existe, créalo.\n"
            "- Añade al historial de ese chat el mensaje `{\"role\": rol, \"content\": texto}`.\n"
            "- Conserva en `memoria` solo los últimos `max_mensajes` de ese chat.\n"
            "- Devuelve el historial de ese chat (lo que le pasarías al LLM). Los demás chats no deben cambiar.",
            starter="""
def registrar_mensaje(memoria, chat_id, rol, texto, max_mensajes=4):
    # tu codigo aqui
    return []
""",
            solution="""
def registrar_mensaje(memoria, chat_id, rol, texto, max_mensajes=4):
    historial = memoria.get(chat_id, [])
    historial.append({"role": rol, "content": texto})
    historial = historial[-max_mensajes:]
    memoria[chat_id] = historial
    return historial
""",
            tests="""
memoria = {}
h = registrar_mensaje(memoria, 111, "user", "Hola")
assert h == [{"role": "user", "content": "Hola"}], "El primer mensaje crea el historial del chat"
registrar_mensaje(memoria, 111, "assistant", "Hola, en que te ayudo?")
registrar_mensaje(memoria, 222, "user", "Tienen frenos para moto?")
assert len(memoria[111]) == 2, "El chat 111 debe tener sus dos mensajes"
assert memoria[222] == [{"role": "user", "content": "Tienen frenos para moto?"}], "Cada chat tiene su propio historial"

registrar_mensaje(memoria, 111, "user", "Quiero una cita")
registrar_mensaje(memoria, 111, "assistant", "Para que dia?")
h = registrar_mensaje(memoria, 111, "user", "El lunes")
assert len(h) == 4, "Solo se conservan los ultimos max_mensajes (4 por defecto)"
assert h[0]["content"] == "Hola, en que te ayudo?", "Se descartan los mensajes mas antiguos, no los nuevos"
assert h[-1] == {"role": "user", "content": "El lunes"}, "El ultimo mensaje del historial es el que acabas de registrar"
assert len(memoria[111]) == 4, "El recorte tambien debe quedar guardado en `memoria`"
assert len(memoria[222]) == 1, "Registrar en un chat no debe tocar los demas"

h = registrar_mensaje(memoria, 222, "assistant", "Si, para que modelo?", max_mensajes=1)
assert h == [{"role": "assistant", "content": "Si, para que modelo?"}], "Debes respetar max_mensajes cuando llega como parametro"
""",
            hint="`memoria.get(chat_id, [])` te da el historial o una lista vacía. Un corte con índice negativo, `lista[-n:]`, devuelve "
                 "los últimos `n` elementos. No olvides guardar el resultado en `memoria[chat_id]`.",
        ),
        predict(
            "auto-espera-exponencial",
            "Reintentos con espera exponencial",
            SKILL,
            "Esta función calcula cuántos segundos esperar antes de cada reintento de una llamada que falló. Sigue el código a mano "
            "y escribe exactamente lo que imprime.",
            code="""
def espera(intento, base=2, tope=30):
    return min(tope, base * 2 ** intento)

for intento in range(5):
    print(intento, espera(intento))
""",
            answer="""
0 2
1 4
2 8
3 16
4 30
""",
            explanation="`**` se evalúa antes que `*`: la espera es `2 * 2 ** intento`, es decir 2, 4, 8, 16 y 32. `min(tope, ...)` "
                        "recorta el último valor a 30: el tope evita que la pausa crezca sin límite. En un sistema real se añade además "
                        "un poco de aleatoriedad y un máximo de intentos.",
            hint="`2 ** intento` es una potencia: 1, 2, 4, 8, 16. Multiplica por la base y aplica el tope con `min`.",
        ),
        quiz(
            "auto-q-responder-rapido",
            "El webhook que tarda en responder",
            SKILL,
            "Tu endpoint de webhook llama al LLM y envía la respuesta al usuario antes de devolver `200`. En horas de mucho uso, algunos "
            "usuarios reciben la misma respuesta dos veces. ¿Cuál es la corrección adecuada?",
            [
                "Devolver `500` cuando el LLM tarde, para que el emisor sepa que debe esperar",
                "Responder `2xx` en cuanto verificas y guardas el evento, procesarlo en segundo plano y deduplicar por el id del evento",
                "Subir el tiempo de espera de tu servidor para que nunca corte la petición",
                "Cambiar de webhook a consulta periódica cada segundo",
            ],
            1,
            "El emisor espera pocos segundos; si no recibe un `2xx` a tiempo, reintenta la entrega aunque la primera siga en curso. "
            "Responder de inmediato evita la mayoría de los reintentos, y deduplicar por id hace inofensivos los que lleguen igualmente. "
            "Devolver `500` provoca más reintentos, el tiempo de espera lo decide el emisor (no tu servidor) y la consulta cada segundo "
            "desperdicia peticiones sin resolver los duplicados.",
        ),
        quiz(
            "auto-q-oauth",
            "Conectar la hoja de cálculo del cliente",
            SKILL,
            "Tu automatización solo tiene que añadir filas a una hoja de cálculo de un cliente. ¿Cuál es la forma correcta de obtener y "
            "guardar el acceso?",
            [
                "Pedirle su usuario y contraseña por un canal cifrado y guardarlos en una variable de entorno",
                "Hacer el flujo de OAuth pidiendo todos los alcances disponibles, por si el proyecto crece",
                "Hacer el flujo de OAuth y guardar el token de acceso en `localStorage` para no depender de la base de datos",
                "Hacer el flujo de OAuth pidiendo solo el alcance necesario y guardar los tokens en la base de datos del backend, con "
                "el de refresco cifrado",
            ],
            3,
            "OAuth da un permiso limitado y revocable sin conocer la contraseña. Los alcances deben ser los mínimos: reducen el daño "
            "si algo se filtra y la desconfianza en la pantalla de consentimiento. Los tokens son secretos del backend: nunca van al "
            "navegador, y el de refresco, que vive mucho, se guarda cifrado.",
        ),
        checklist(
            "auto-bot-telegram",
            "Mini-práctica: bot de Telegram con LLM detrás de un webhook",
            SKILL,
            "Construye el bot de la sección 12 y marca cada punto solo cuando lo hayas comprobado tú mismo. Es un proyecto para tu "
            "portafolio: guarda el enlace al bot y al repositorio.",
            [
                "El token del bot y la clave del LLM están en variables de entorno; `.env` está en `.gitignore` y existe un `.env.example` sin valores.",
                "El endpoint del webhook rechaza con 401 una petición sin el token secreto correcto (lo probé con `curl`).",
                "El endpoint responde 200 antes de llamar al LLM (lo comprobé midiendo el tiempo de respuesta en los logs).",
                "Reenviar a mano la misma actualización dos veces produce una sola respuesta del bot (deduplicación por id en una tabla).",
                "El historial se guarda en PostgreSQL por chat: tras reiniciar el servidor, el bot recuerda el mensaje anterior.",
                "Dos chats distintos no comparten historial (lo probé desde dos cuentas o con un amigo).",
                "Al escribir \"quiero hablar con una persona\", el bot avisa a mi chat de administrador y deja de responder en esa conversación.",
                "Hay un límite de mensajes por chat y día, y al superarlo el bot contesta con un mensaje fijo sin llamar al LLM.",
                "Cada ejecución queda registrada con la fecha, el chat, el resultado o el error y los tokens usados.",
                "El bot está desplegado con HTTPS, el webhook apunta a la URL de producción y responde desde mi teléfono con el portátil apagado.",
                "El repositorio incluye un documento de flujo de una página: disparador, pasos, acción, qué no hace el bot y cuándo escala.",
            ],
        ),
    ],
}
