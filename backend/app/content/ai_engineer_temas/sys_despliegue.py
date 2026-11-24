"""Tema: despliegue en la nube para aplicaciones de IA (módulo Producción)."""

from .._helpers import checklist, parsons, predict, py, quiz  # noqa: F401

SKILL = "Sistemas: despliegue en la nube"

TOPIC = {
    "slug": "sys-despliegue",
    "phase": "producto",
    "title": "Despliegue en la nube para aplicaciones de IA",
    "summary": "Elegir entre serverless, contenedores gestionados, VPS y gran nube; contenedores de producción, secretos, base de datos "
               "gestionada, API + cola + worker, HTTPS, entornos, costos mensuales y entrega al cliente.",
    "hours": 8,
    "theory": "Ver backend/app/content/teoria/sys-despliegue.md.",
    "exercises": [
        py(
            "desp-validar-config",
            "Validar la configuración al arrancar",
            SKILL,
            "Un proceso de producción debe negarse a arrancar si su configuración está mal. Escribe `validar_config(env)`, que recibe un "
            "**diccionario** con las variables de entorno (nombre -> texto) y devuelve la **lista de nombres** de las variables con "
            "problemas, en este orden fijo: `DATABASE_URL`, `LLM_API_KEY`, `APP_ENV`, `PORT`. Si todo está bien, devuelve `[]`.\n\n"
            "Reglas:\n"
            "- `DATABASE_URL`: obligatoria; debe empezar por `postgresql`.\n"
            "- `LLM_API_KEY`: obligatoria; no puede estar vacía ni contener solo espacios.\n"
            "- `APP_ENV`: obligatoria; debe ser `local`, `staging` o `produccion`.\n"
            "- `PORT`: **opcional**; si está, debe ser un número entero entre 1 y 65535 escrito solo con dígitos.\n\n"
            "No leas `os.environ`: usa solo el diccionario que recibes.",
            starter="""
def validar_config(env):
    problemas = []
    # Revisa cada variable en el orden indicado y anade su nombre si falta o es invalida
    return problemas
""",
            solution="""
def validar_config(env):
    problemas = []

    if not env.get("DATABASE_URL", "").startswith("postgresql"):
        problemas.append("DATABASE_URL")

    if not env.get("LLM_API_KEY", "").strip():
        problemas.append("LLM_API_KEY")

    if env.get("APP_ENV") not in ("local", "staging", "produccion"):
        problemas.append("APP_ENV")

    if "PORT" in env:
        puerto = env["PORT"]
        if not puerto.isdigit() or not (1 <= int(puerto) <= 65535):
            problemas.append("PORT")

    return problemas
""",
            tests="""
buena = {"DATABASE_URL": "postgresql://u:c@host/db", "LLM_API_KEY": "clave-de-prueba", "APP_ENV": "produccion"}
assert validar_config(buena) == [], "Una configuracion completa y valida no tiene problemas"
assert validar_config(dict(buena, PORT="8000")) == [], "PORT=8000 es valido"
assert validar_config({}) == ["DATABASE_URL", "LLM_API_KEY", "APP_ENV"], "Con un diccionario vacio faltan las tres obligatorias (PORT es opcional)"
assert validar_config(dict(buena, DATABASE_URL="mysql://u:c@host/db")) == ["DATABASE_URL"], "DATABASE_URL debe empezar por postgresql"
assert validar_config(dict(buena, LLM_API_KEY="   ")) == ["LLM_API_KEY"], "Una clave con solo espacios cuenta como vacia"
assert validar_config(dict(buena, APP_ENV="prod")) == ["APP_ENV"], "APP_ENV solo admite local, staging o produccion"
assert validar_config(dict(buena, PORT="abc")) == ["PORT"], "PORT debe tener solo digitos"
assert validar_config(dict(buena, PORT="0")) == ["PORT"], "PORT debe estar entre 1 y 65535"
assert validar_config(dict(buena, PORT="70000")) == ["PORT"], "PORT debe estar entre 1 y 65535"
assert validar_config({"APP_ENV": "local", "PORT": "-5"}) == ["DATABASE_URL", "LLM_API_KEY", "PORT"], "Los nombres deben salir en el orden fijo"
assert buena == {"DATABASE_URL": "postgresql://u:c@host/db", "LLM_API_KEY": "clave-de-prueba", "APP_ENV": "produccion"}, "No modifiques el diccionario recibido"
""",
            hint="env.get(nombre, \"\") devuelve un texto vacio si la variable no existe, y asi puedes usar .startswith() y .strip() sin "
                 "errores. Para PORT, comprueba primero 'PORT' in env y luego .isdigit() antes de convertir con int().",
        ),
        py(
            "desp-costo-mensual",
            "Costo mensual de un sistema de IA",
            SKILL,
            "Escribe `costo_mensual(peticiones, tokens_entrada, tokens_salida, precio_entrada, precio_salida, costo_fijo)`.\n\n"
            "- `peticiones`: peticiones al mes.\n"
            "- `tokens_entrada` y `tokens_salida`: tokens **por petición** (promedio).\n"
            "- `precio_entrada` y `precio_salida`: precio por **millón** de tokens.\n"
            "- `costo_fijo`: alojamiento más base de datos al mes.\n\n"
            "Devuelve un diccionario con tres claves: `llm` (costo de los tokens del mes), `total` (`llm` + `costo_fijo`), ambos "
            "redondeados a 2 decimales, y `por_peticion` (`total` entre `peticiones`, redondeado a 4 decimales; `0.0` si no hay "
            "peticiones). Las tarifas son parámetros: en la vida real las consultas en la documentación del proveedor.",
            starter="""
def costo_mensual(peticiones, tokens_entrada, tokens_salida, precio_entrada, precio_salida, costo_fijo):
    llm = 0.0
    # Calcula el costo de los tokens (los precios son por millon), el total y el costo por peticion
    return {"llm": llm, "total": 0.0, "por_peticion": 0.0}
""",
            solution="""
def costo_mensual(peticiones, tokens_entrada, tokens_salida, precio_entrada, precio_salida, costo_fijo):
    costo_entrada = peticiones * tokens_entrada / 1_000_000 * precio_entrada
    costo_salida = peticiones * tokens_salida / 1_000_000 * precio_salida
    llm = costo_entrada + costo_salida
    total = llm + costo_fijo
    por_peticion = total / peticiones if peticiones > 0 else 0.0
    return {"llm": round(llm, 2), "total": round(total, 2), "por_peticion": round(por_peticion, 4)}
""",
            tests="""
r = costo_mensual(10000, 2000, 400, 0.5, 2.0, 20)
assert set(r) == {"llm", "total", "por_peticion"}, "El diccionario debe tener las claves llm, total y por_peticion"
assert r["llm"] == 18.0, "10000 x 2000 = 20 M de entrada a 0.5 son 10; 10000 x 400 = 4 M de salida a 2.0 son 8; llm = 18.0"
assert r["total"] == 38.0, "total = llm + costo_fijo = 18 + 20"
assert r["por_peticion"] == 0.0038, "por_peticion = 38 / 10000"

r = costo_mensual(0, 2000, 400, 0.5, 2.0, 20)
assert r == {"llm": 0.0, "total": 20.0, "por_peticion": 0.0}, "Sin peticiones solo queda el costo fijo y por_peticion es 0.0 (sin dividir entre cero)"

r = costo_mensual(1234, 3210, 456, 0.3, 1.25, 7.5)
assert r["llm"] == 1.89, "Redondea llm a 2 decimales"
assert r["total"] == 9.39, "Redondea total a 2 decimales"
assert r["por_peticion"] == 0.0076, "Redondea por_peticion a 4 decimales"

alto = costo_mensual(30000, 2000, 400, 0.5, 2.0, 20)
assert alto["llm"] == 54.0 and alto["total"] == 74.0, "Si el uso se triplica, el costo del LLM se triplica pero el fijo no"
""",
            hint="Tokens del mes = peticiones * tokens por peticion. Como el precio es por millon, divide entre 1_000_000 antes de "
                 "multiplicar por el precio. Redondea solo al final, con round(valor, 2), y protege la division con un if.",
        ),
        py(
            "desp-tarea-estados",
            "Máquina de estados de una tarea en cola",
            SKILL,
            "Una tarea de la cola es un diccionario como `{\"estado\": \"pendiente\", \"intentos\": 0}`. Escribe "
            "`aplicar(tarea, evento, max_intentos=3)`, que devuelve un diccionario **nuevo** con la tarea actualizada (sin modificar el "
            "original).\n\n"
            "Transiciones permitidas:\n"
            "- `pendiente` + `\"tomar\"` -> `en_curso`, y `intentos` sube en 1 (el worker empieza a trabajar).\n"
            "- `en_curso` + `\"exito\"` -> `completada`.\n"
            "- `en_curso` + `\"fallo\"` -> vuelve a `pendiente` si `intentos < max_intentos` (se reintentará); si ya no quedan "
            "intentos, pasa a `fallida`.\n\n"
            "Cualquier otra combinación (por ejemplo, `\"exito\"` sobre una tarea `pendiente`, o cualquier evento sobre una tarea "
            "`completada` o `fallida`) lanza `ValueError`.",
            starter="""
def aplicar(tarea, evento, max_intentos=3):
    nueva = dict(tarea)   # copia: no modifiques el original
    # Cambia nueva["estado"] (y nueva["intentos"]) segun el estado actual y el evento
    return nueva
""",
            solution="""
def aplicar(tarea, evento, max_intentos=3):
    nueva = dict(tarea)
    estado = tarea["estado"]

    if estado == "pendiente" and evento == "tomar":
        nueva["estado"] = "en_curso"
        nueva["intentos"] = tarea["intentos"] + 1
    elif estado == "en_curso" and evento == "exito":
        nueva["estado"] = "completada"
    elif estado == "en_curso" and evento == "fallo":
        if tarea["intentos"] < max_intentos:
            nueva["estado"] = "pendiente"
        else:
            nueva["estado"] = "fallida"
    else:
        raise ValueError(f"Transicion no permitida: {estado} + {evento}")

    return nueva
""",
            tests="""
def lanza_error(tarea, evento):
    try:
        aplicar(tarea, evento)
    except ValueError:
        return True
    return False

t0 = {"estado": "pendiente", "intentos": 0}
t1 = aplicar(t0, "tomar")
assert t1 == {"estado": "en_curso", "intentos": 1}, "tomar: pendiente -> en_curso y suma un intento"
assert t0 == {"estado": "pendiente", "intentos": 0}, "No modifiques la tarea original: devuelve un diccionario nuevo"
assert aplicar(t1, "exito") == {"estado": "completada", "intentos": 1}, "exito: en_curso -> completada"
assert aplicar(t1, "fallo") == {"estado": "pendiente", "intentos": 1}, "fallo con intentos disponibles: vuelve a pendiente"

t = t0
for _ in range(2):
    t = aplicar(aplicar(t, "tomar"), "fallo")
assert t == {"estado": "pendiente", "intentos": 2}, "Tras dos fallos (max 3) la tarea sigue pendiente con 2 intentos"
t = aplicar(aplicar(t, "tomar"), "fallo")
assert t == {"estado": "fallida", "intentos": 3}, "Al fallar el tercer intento (max_intentos=3) la tarea queda fallida"

assert aplicar({"estado": "en_curso", "intentos": 1}, "fallo", max_intentos=1)["estado"] == "fallida", "Con max_intentos=1, el primer fallo ya es definitivo"
assert aplicar({"estado": "en_curso", "intentos": 3}, "fallo", max_intentos=5)["estado"] == "pendiente", "Respeta el parametro max_intentos"

extra = aplicar({"estado": "pendiente", "intentos": 0, "id": 7}, "tomar")
assert extra.get("id") == 7, "Conserva las demas claves de la tarea"

assert lanza_error(t0, "exito"), "exito sobre una tarea pendiente debe lanzar ValueError"
assert lanza_error(t1, "tomar"), "tomar una tarea que ya esta en_curso debe lanzar ValueError"
assert lanza_error({"estado": "completada", "intentos": 1}, "fallo"), "Una tarea completada no admite mas eventos"
assert lanza_error({"estado": "fallida", "intentos": 3}, "tomar"), "Una tarea fallida no admite mas eventos"
assert lanza_error(t0, "borrar"), "Un evento desconocido debe lanzar ValueError"
""",
            hint="Encadena if / elif comparando a la vez el estado y el evento (estado == \"pendiente\" and evento == \"tomar\"). "
                 "El else final, que recoge todo lo no permitido, hace raise ValueError(...). El intento se cuenta al tomar la tarea, "
                 "no al fallar.",
        ),
        parsons(
            "desp-ord-worker",
            "Ordena: el bucle de un worker",
            SKILL,
            "Ordena las líneas de este worker en miniatura. Las tareas empiezan todas como `pendiente`; el worker las saca de la cola "
            "de una en una, **marca la tarea `en_curso` antes de hacer el trabajo**, calcula el resultado y guarda el estado final. "
            "Debe imprimir `{'doc-1': 'completada', 'doc-2': 'completada', '': 'fallida'}`.",
            [
                "from collections import deque",
                "cola = deque([\"doc-1\", \"doc-2\", \"\"])",
                "estados = {tarea: \"pendiente\" for tarea in cola}",
                "while cola:",
                "    tarea = cola.popleft()",
                "    estados[tarea] = \"en_curso\"",
                "    resultado = len(tarea)",
                "    estados[tarea] = \"completada\" if resultado else \"fallida\"",
                "print(estados)",
            ],
            "Primero se importa y se crea la cola; el diccionario de estados se construye a partir de ella. Dentro del bucle, el worker "
            "saca la tarea, la marca `en_curso` antes de trabajar (para que quien consulte el estado lo vea), hace el trabajo y guarda "
            "el estado final. El `print` va fuera del bucle, cuando la cola quedó vacía. La tarea vacía tiene longitud 0, que cuenta "
            "como falso, y por eso termina `fallida`.",
            hint="`while cola:` se repite mientras queden tareas. Lo que usa la variable `tarea` va después de `popleft()`.",
        ),
        quiz(
            "desp-q-tipo",
            "Elegir dónde desplegar",
            SKILL,
            "Un despacho de abogados te encarga un asistente: los usuarios suben contratos largos, un agente los analiza durante varios "
            "minutos y el chat responde en streaming. No tienen equipo técnico ni cuentas en ninguna nube, y tú no quieres administrar "
            "servidores. ¿Qué despliegue encaja mejor para el backend?",
            [
                "Solo funciones serverless: son lo más barato y no hay nada que mantener",
                "Un clúster de Kubernetes en una gran nube, para estar preparados si el despacho crece",
                "Una plataforma de contenedores gestionada con dos servicios (API y worker) y una base de datos gestionada",
                "Tu ordenador encendido las 24 horas con un túnel hacia internet",
            ],
            2,
            "Los análisis de minutos y el streaming largo piden procesos de larga duración y un worker, lo que descarta depender solo de "
            "funciones serverless. Una PaaS de contenedores da eso sin administrar servidores. Kubernetes añade una complejidad que este "
            "cliente no necesita ni puede mantener, y un ordenador personal no es un entorno de producción.",
        ),
        quiz(
            "desp-q-secretos",
            "Una clave filtrada",
            SKILL,
            "Descubres que la clave de API del LLM de producción de un cliente quedó escrita en un log al que tiene acceso un servicio "
            "externo. ¿Qué haces primero?",
            [
                "Revocar la clave en el proveedor, crear una nueva, actualizarla en el gestor de secretos y desplegar",
                "Borrar la línea del log y esperar a ver si aparece un gasto extraño",
                "Hacer un commit que quite la clave del código y desplegar",
                "Cambiar a un modelo más barato para limitar el daño",
            ],
            0,
            "Una clave expuesta deja de ser secreta para siempre: lo único que protege es revocarla y sustituirla. Borrar el log no "
            "elimina las copias que ya existen. Después toca revisar el uso en el panel del proveedor, corregir el código que la "
            "registró y avisar al cliente con hechos.",
        ),
        quiz(
            "desp-q-serverless",
            "Serverless frente a proceso largo",
            SKILL,
            "Tu endpoint de ingesta corre en una función serverless. Recibe un PDF, responde enseguida con \"recibido\" y deja el cálculo "
            "de los embeddings en una tarea en segundo plano dentro de la misma función. En producción, muchos documentos nunca terminan "
            "de procesarse. ¿Cuál es la causa más probable?",
            [
                "PostgreSQL no admite escrituras desde funciones serverless",
                "La plataforma puede detener la función al enviar la respuesta o al alcanzar su tiempo máximo, y el trabajo que quedaba "
                "en memoria se pierde",
                "Los embeddings solo pueden calcularse con una GPU propia",
                "El streaming está desactivado en el proxy",
            ],
            1,
            "Una función serverless existe para atender una petición: no garantiza seguir viva después de responder y tiene un límite de "
            "duración. El trabajo largo debe ir a una cola, con su estado en la base de datos, y procesarlo un worker de larga duración "
            "(o un servicio de tareas en segundo plano que la plataforma ofrezca expresamente para eso).",
        ),
        checklist(
            "desp-practica",
            "Mini-práctica: backend con worker desplegado",
            SKILL,
            "Completa la mini-práctica de la sección 13: un backend FastAPI en contenedor, con base de datos gestionada, comprobación de "
            "salud y un worker. Marca cada entregable solo cuando puedas demostrarlo.",
            [
                "El repositorio tiene un Dockerfile con versiones fijadas en requirements.txt y `USER` sin privilegios: "
                "`docker run <imagen> whoami` no imprime `root`.",
                "`docker compose up -d --build` levanta `api`, `worker` y `db` en local, y `docker compose ps` los muestra en marcha.",
                "Si arrancas la API sin `DATABASE_URL`, el proceso termina con un mensaje que nombra la variable que falta.",
                "`GET /health` en la URL pública devuelve 200; con la base de datos inaccesible devuelve 503 (lo probaste en local "
                "deteniendo el servicio `db`).",
                "`POST /tareas` responde 202 con un id, y `GET /tareas/{id}` pasa de `pendiente` a `en_curso` y a `completada`.",
                "Una tarea que falla siempre termina en `fallida` tras 3 intentos, y el número de intentos se ve al consultarla.",
                "Al detener el worker con `docker compose stop worker` durante una tarea, esta no se pierde: vuelve a procesarse al "
                "arrancarlo de nuevo.",
                "La API y el worker corren en la nube como dos servicios de la misma imagen, conectados a una base PostgreSQL gestionada.",
                "Los secretos están solo en el panel de la plataforma: el repositorio contiene `.env.example` y ningún valor real.",
                "Un push a `main` dispara las pruebas y el despliegue, y desplegaste una versión anterior al menos una vez para "
                "practicar el rollback.",
                "El README incluye la tabla de costo mensual (con las tarifas consultadas ese día y su fecha), los límites del plan "
                "usado y los pasos de despliegue y de rollback.",
            ],
        ),
    ],
}
