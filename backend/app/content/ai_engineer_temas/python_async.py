"""Tema: Python asíncrono (va después de sys-apis y antes de ia-llm-fundamentos).

Los ejercicios se ejecutan en Pyodide: sin asyncio.run; las pruebas usan await en el nivel superior.
"""

from .._helpers import checklist, parsons, predict, py, quiz  # noqa: F401

SKILL = "Python: asíncrono"

TOPIC = {
    "slug": "python-async",
    "phase": "ai-engineer",
    "title": "Python asíncrono: concurrencia para llamadas a LLM y APIs",
    "summary": "Corrutinas, async/await y el bucle de eventos; asyncio.gather, errores parciales, timeouts, semáforos, "
               "reintentos, cancelación, código bloqueante, async en FastAPI y generadores asíncronos para streaming.",
    "hours": 6,
    "theory": "Ver backend/app/content/teoria/python-async.md.",
    "exercises": [
        py(
            "async-primera-corrutina",
            "Tu primera corrutina con await",
            SKILL,
            "`consultar_precio(producto)` ya está escrita: simula una llamada a una API y devuelve el precio de un producto. "
            "Completa la corrutina `precio_total(producto, cantidad)` para que **espere** el precio con `await` y devuelva "
            "el precio multiplicado por la cantidad. Ejemplo: `await precio_total(\"teclado\", 3)` devuelve `150`.",
            starter="""
import asyncio

PRECIOS = {"teclado": 50, "raton": 20, "monitor": 180}

async def consultar_precio(producto):
    # Simula una llamada a una API que tarda un poco. No la modifiques.
    await asyncio.sleep(0.01)
    return PRECIOS[producto]

async def precio_total(producto, cantidad):
    # tu código aquí
    pass
""",
            solution="""
import asyncio

PRECIOS = {"teclado": 50, "raton": 20, "monitor": 180}

async def consultar_precio(producto):
    # Simula una llamada a una API que tarda un poco. No la modifiques.
    await asyncio.sleep(0.01)
    return PRECIOS[producto]

async def precio_total(producto, cantidad):
    precio = await consultar_precio(producto)
    return precio * cantidad
""",
            tests="""
import inspect

assert inspect.iscoroutinefunction(precio_total), "precio_total debe estar definida con async def"
r = await precio_total("teclado", 3)
assert not inspect.iscoroutine(r), "Devolviste un objeto corrutina: falta await delante de consultar_precio(...)"
assert r == 150, f"precio_total('teclado', 3) debe devolver 150 y devolvio {r!r}"
r = await precio_total("raton", 1)
assert r == 20, f"precio_total('raton', 1) debe devolver 20 y devolvio {r!r}"
r = await precio_total("monitor", 2)
assert r == 360, f"precio_total('monitor', 2) debe devolver 360 y devolvio {r!r}"
""",
            hint="Dos líneas: guarda en una variable el resultado de `await consultar_precio(producto)` y devuelve esa "
                 "variable por `cantidad`. Sin `await` tendrías un objeto corrutina, no un número.",
        ),
        predict(
            "async-predict-turnos",
            "Un bucle de eventos en miniatura",
            SKILL,
            "Este programa **no usa asyncio**: imita con generadores normales lo que hace el bucle de eventos. Cada `yield` "
            "hace el papel de un `await` (la tarea se pausa y cede el turno) y el `while` es el bucle, que atiende a las "
            "tareas por turnos. Síguelo a mano y escribe exactamente lo que imprime.",
            code="""
def tarea(nombre, pasos):
    for i in range(1, pasos + 1):
        print(nombre, i)
        yield

cola = [tarea("A", 2), tarea("B", 3)]
while cola:
    actual = cola.pop(0)
    try:
        next(actual)
        cola.append(actual)
    except StopIteration:
        print("fin")
""",
            answer="""
A 1
B 1
A 2
B 2
fin
B 3
fin
""",
            explanation="El bucle saca la primera tarea de la cola, la deja avanzar hasta su siguiente `yield` y la vuelve a "
                        "poner al final. Por eso A y B se alternan: A 1, B 1, A 2, B 2. Cuando le toca otra vez a A, su `for` "
                        "ya terminó: `next` lanza `StopIteration`, se imprime `fin` y A no vuelve a la cola. B imprime `B 3`, "
                        "y en su turno siguiente también termina. Así reparte el turno el bucle de eventos entre corrutinas: "
                        "ninguna se ejecuta a la vez que otra; se van turnando en cada pausa.",
            hint="`cola.pop(0)` saca la primera tarea; `next(actual)` la ejecuta hasta el siguiente `yield`. Una tarea con 2 "
                 "pasos imprime dos veces y, en su tercer turno, lanza StopIteration.",
        ),
        py(
            "async-gather-resumenes",
            "Lanzar varias llamadas a la vez",
            SKILL,
            "`resumir(texto)` simula una llamada a un LLM (cuanto más largo es el texto, más tarda). Escribe la corrutina "
            "`resumir_todos(textos)` que lance **todas las llamadas a la vez** con `asyncio.gather` y devuelva la lista de "
            "resúmenes en el mismo orden que `textos`. Con una lista vacía devuelve `[]`. Las pruebas comprueban con un "
            "contador que las llamadas estuvieron en marcha al mismo tiempo: un `for` con `await` dentro no pasa.",
            starter="""
import asyncio

estado = {"activas": 0, "maximo": 0}

async def resumir(texto):
    # Simula una llamada a un LLM y cuenta cuantas hay en marcha a la vez. No la modifiques.
    estado["activas"] += 1
    estado["maximo"] = max(estado["maximo"], estado["activas"])
    await asyncio.sleep(0.005 * len(texto))
    estado["activas"] -= 1
    return "Resumen de " + texto

async def resumir_todos(textos):
    # tu código aquí
    pass
""",
            solution="""
import asyncio

estado = {"activas": 0, "maximo": 0}

async def resumir(texto):
    # Simula una llamada a un LLM y cuenta cuantas hay en marcha a la vez. No la modifiques.
    estado["activas"] += 1
    estado["maximo"] = max(estado["maximo"], estado["activas"])
    await asyncio.sleep(0.005 * len(texto))
    estado["activas"] -= 1
    return "Resumen de " + texto

async def resumir_todos(textos):
    corrutinas = [resumir(t) for t in textos]
    return await asyncio.gather(*corrutinas)
""",
            tests="""
estado["activas"] = 0
estado["maximo"] = 0
r = await resumir_todos(["informe anual", "acta", "correo"])
assert r is not None, "resumir_todos no devuelve nada: falta el return"
assert list(r) == ["Resumen de informe anual", "Resumen de acta", "Resumen de correo"], (
    f"Los resumenes deben ir en el mismo orden que los textos; se obtuvo {r!r}")
assert estado["maximo"] == 3, (
    f"Las 3 llamadas deben estar en marcha a la vez (usa asyncio.gather); el maximo simultaneo fue {estado['maximo']}")

r = await resumir_todos(["hola"])
assert list(r) == ["Resumen de hola"], f"Con un solo texto debe devolver una lista de un elemento; se obtuvo {r!r}"

r = await resumir_todos([])
assert list(r) == [], f"Con una lista vacia debe devolver []; se obtuvo {r!r}"
""",
            hint="Crea la lista de corrutinas con una comprensión, `[resumir(t) for t in textos]` (sin `await`), y pásala a "
                 "`asyncio.gather` desempaquetada con `*`. El `await` va delante de `asyncio.gather(...)`.",
        ),
        py(
            "async-errores-parciales",
            "Errores parciales en un lote",
            SKILL,
            "`consultar_stock(producto)` simula una API de inventario y lanza `ValueError` si el producto no existe. Escribe "
            "la corrutina `stock_de_varios(productos)` que consulte **todos a la vez** sin que un fallo tumbe el lote, y "
            "devuelva un diccionario con dos claves: `\"ok\"`, un diccionario `{producto: unidades}` con los que funcionaron, "
            "y `\"errores\"`, un diccionario `{producto: mensaje}` con el texto de la excepción (`str(excepcion)`) de los "
            "que fallaron.",
            starter="""
import asyncio

STOCK = {"teclado": 12, "raton": 0, "monitor": 5}
estado = {"activas": 0, "maximo": 0}

async def consultar_stock(producto):
    # Simula una API de inventario. No la modifiques.
    estado["activas"] += 1
    estado["maximo"] = max(estado["maximo"], estado["activas"])
    await asyncio.sleep(0.01)
    estado["activas"] -= 1
    if producto not in STOCK:
        raise ValueError("Producto desconocido: " + producto)
    return STOCK[producto]

async def stock_de_varios(productos):
    # tu código aquí
    pass
""",
            solution="""
import asyncio

STOCK = {"teclado": 12, "raton": 0, "monitor": 5}
estado = {"activas": 0, "maximo": 0}

async def consultar_stock(producto):
    # Simula una API de inventario. No la modifiques.
    estado["activas"] += 1
    estado["maximo"] = max(estado["maximo"], estado["activas"])
    await asyncio.sleep(0.01)
    estado["activas"] -= 1
    if producto not in STOCK:
        raise ValueError("Producto desconocido: " + producto)
    return STOCK[producto]

async def stock_de_varios(productos):
    resultados = await asyncio.gather(
        *[consultar_stock(p) for p in productos],
        return_exceptions=True,
    )
    ok, errores = {}, {}
    for producto, r in zip(productos, resultados):
        if isinstance(r, Exception):
            errores[producto] = str(r)
        else:
            ok[producto] = r
    return {"ok": ok, "errores": errores}
""",
            tests="""
estado["activas"] = 0
estado["maximo"] = 0
r = await stock_de_varios(["teclado", "silla", "raton", "mesa"])
assert isinstance(r, dict), f"Debe devolver un diccionario con las claves 'ok' y 'errores'; devolvio {r!r}"
assert r.get("ok") == {"teclado": 12, "raton": 0}, (
    f"'ok' debe ser {{'teclado': 12, 'raton': 0}} (un stock de 0 tambien es un resultado valido); se obtuvo {r.get('ok')!r}")
assert r.get("errores") == {"silla": "Producto desconocido: silla", "mesa": "Producto desconocido: mesa"}, (
    f"'errores' debe llevar el mensaje de cada excepcion por producto; se obtuvo {r.get('errores')!r}")
assert estado["maximo"] == 4, (
    f"Las 4 consultas deben lanzarse a la vez con asyncio.gather; el maximo simultaneo fue {estado['maximo']}")

r = await stock_de_varios(["monitor"])
assert r == {"ok": {"monitor": 5}, "errores": {}}, f"Sin fallos, 'errores' debe ser un diccionario vacio; se obtuvo {r!r}"
""",
            hint="Usa `asyncio.gather(..., return_exceptions=True)`: la lista que devuelve trae, en cada posición, el número "
                 "o el objeto excepción. Recórrela junto a `productos` con `zip` y separa con `isinstance(r, Exception)`. "
                 "No uses `if r:` para distinguirlos: un stock de 0 es un resultado válido.",
        ),
        py(
            "async-timeout-respuesta",
            "Un tiempo máximo para el modelo",
            SKILL,
            "`preguntar_modelo(pregunta)` simula un LLM que a veces tarda demasiado. Escribe la corrutina "
            "`responder(pregunta, limite)` que espere la respuesta como mucho `limite` segundos con `asyncio.wait_for`. "
            "Si llega a tiempo, devuelve la respuesta; si se agota el tiempo, devuelve exactamente el texto "
            "`\"El modelo tardo demasiado, intenta de nuevo\"`.",
            starter="""
import asyncio

estado = {"canceladas": 0}

async def preguntar_modelo(pregunta):
    # Simula un LLM: las preguntas que contienen "lenta" tardan mucho. No la modifiques.
    try:
        await asyncio.sleep(0.6 if "lenta" in pregunta else 0.01)
    except asyncio.CancelledError:
        estado["canceladas"] += 1
        raise
    return "Respuesta a: " + pregunta

async def responder(pregunta, limite):
    # tu código aquí
    pass
""",
            solution="""
import asyncio

estado = {"canceladas": 0}

async def preguntar_modelo(pregunta):
    # Simula un LLM: las preguntas que contienen "lenta" tardan mucho. No la modifiques.
    try:
        await asyncio.sleep(0.6 if "lenta" in pregunta else 0.01)
    except asyncio.CancelledError:
        estado["canceladas"] += 1
        raise
    return "Respuesta a: " + pregunta

async def responder(pregunta, limite):
    try:
        return await asyncio.wait_for(preguntar_modelo(pregunta), timeout=limite)
    except asyncio.TimeoutError:
        return "El modelo tardo demasiado, intenta de nuevo"
""",
            tests="""
estado["canceladas"] = 0
r = await responder("horario de la tienda", 0.2)
assert r == "Respuesta a: horario de la tienda", f"Si el modelo responde a tiempo, devuelve su respuesta; se obtuvo {r!r}"
assert estado["canceladas"] == 0, "Una llamada que termina a tiempo no debe cancelarse"

r = await responder("pregunta lenta", 0.1)
assert r == "El modelo tardo demasiado, intenta de nuevo", (
    f"Si se agota el tiempo, devuelve el mensaje alternativo exacto; se obtuvo {r!r}")
assert estado["canceladas"] == 1, (
    "Al agotarse el tiempo la llamada al modelo debe quedar cancelada (asyncio.wait_for lo hace por ti)")
""",
            hint="Envuelve la llamada: `await asyncio.wait_for(preguntar_modelo(pregunta), timeout=limite)` dentro de un "
                 "`try`, y captura `asyncio.TimeoutError` para devolver el mensaje alternativo.",
        ),
        py(
            "async-semaforo-limite",
            "Limitar las llamadas simultáneas",
            SKILL,
            "Tu proveedor solo admite unas pocas peticiones a la vez. Escribe la corrutina "
            "`procesar_con_limite(numeros, limite)` que llame a `llamar_api(n)` para cada número, con **como mucho** "
            "`limite` llamadas en marcha al mismo tiempo, y devuelva la lista de resultados en el mismo orden que `numeros`. "
            "Usa un `asyncio.Semaphore`. Las pruebas miden el máximo de llamadas simultáneas: debe ser exactamente `limite` "
            "(ni más, ni una por una).",
            starter="""
import asyncio

estado = {"activas": 0, "maximo": 0}

async def llamar_api(n):
    # Simula la API del proveedor y cuenta cuantas llamadas hay a la vez. No la modifiques.
    estado["activas"] += 1
    estado["maximo"] = max(estado["maximo"], estado["activas"])
    await asyncio.sleep(0.01)
    estado["activas"] -= 1
    return n * 2

async def procesar_con_limite(numeros, limite):
    # tu código aquí
    pass
""",
            solution="""
import asyncio

estado = {"activas": 0, "maximo": 0}

async def llamar_api(n):
    # Simula la API del proveedor y cuenta cuantas llamadas hay a la vez. No la modifiques.
    estado["activas"] += 1
    estado["maximo"] = max(estado["maximo"], estado["activas"])
    await asyncio.sleep(0.01)
    estado["activas"] -= 1
    return n * 2

async def procesar_con_limite(numeros, limite):
    semaforo = asyncio.Semaphore(limite)

    async def una(n):
        async with semaforo:
            return await llamar_api(n)

    return await asyncio.gather(*[una(n) for n in numeros])
""",
            tests="""
estado["activas"] = 0
estado["maximo"] = 0
r = await procesar_con_limite([1, 2, 3, 4, 5, 6, 7, 8], 3)
assert r is not None, "procesar_con_limite no devuelve nada: falta el return"
assert list(r) == [2, 4, 6, 8, 10, 12, 14, 16], f"Los resultados deben ir en el orden de entrada; se obtuvo {r!r}"
assert estado["maximo"] <= 3, f"Hubo {estado['maximo']} llamadas a la vez y el limite era 3: el semaforo no esta limitando"
assert estado["maximo"] == 3, (
    f"Solo hubo {estado['maximo']} llamada(s) a la vez: aprovecha el limite lanzandolas con asyncio.gather")

estado["activas"] = 0
estado["maximo"] = 0
r = await procesar_con_limite([5, 6, 7], 1)
assert list(r) == [10, 12, 14], f"Con limite 1 el resultado debe ser [10, 12, 14]; se obtuvo {r!r}"
assert estado["maximo"] == 1, f"Con limite 1 nunca debe haber mas de una llamada a la vez; hubo {estado['maximo']}"
""",
            hint="Crea **un solo** `asyncio.Semaphore(limite)` dentro de `procesar_con_limite`. Define dentro una corrutina "
                 "auxiliar que haga `async with semaforo:` y, dentro del bloque, `return await llamar_api(n)`. Luego lanza "
                 "la auxiliar para todos los números con `asyncio.gather(*[...])`.",
        ),
        py(
            "async-reintentos-backoff",
            "Reintentos con espera exponencial",
            SKILL,
            "Escribe la corrutina `con_reintentos(operacion, intentos=3, base=1, dormir=asyncio.sleep)`. `operacion` es una "
            "función corrutina sin argumentos: llámala con `await operacion()`. Si funciona, devuelve su resultado. Si lanza "
            "`ConnectionError` (un fallo temporal) y quedan intentos, espera con `await dormir(base * 2 ** n)`, donde `n` es "
            "el número de fallos anteriores (0, 1, 2...), y vuelve a intentarlo. Si falla el último intento, deja salir el "
            "`ConnectionError` **sin esperar antes**. Cualquier otra excepción no se reintenta: sale a la primera. "
            "El parámetro `dormir` existe para que las pruebas pasen una función falsa que apunta las esperas sin esperar "
            "de verdad.",
            starter="""
import asyncio

async def con_reintentos(operacion, intentos=3, base=1, dormir=asyncio.sleep):
    # tu código aquí
    pass
""",
            solution="""
import asyncio

async def con_reintentos(operacion, intentos=3, base=1, dormir=asyncio.sleep):
    for n in range(intentos):
        try:
            return await operacion()
        except ConnectionError:
            if n == intentos - 1:
                raise
            await dormir(base * 2 ** n)
""",
            tests="""
esperas = []
llamadas = {"n": 0}

async def dormir_falso(segundos):
    esperas.append(segundos)

async def falla_dos_veces():
    llamadas["n"] += 1
    if llamadas["n"] < 3:
        raise ConnectionError("fallo temporal")
    return "listo"

r = await con_reintentos(falla_dos_veces, intentos=3, base=1, dormir=dormir_falso)
assert r == "listo", f"Si un intento funciona, devuelve su resultado; se obtuvo {r!r}"
assert llamadas["n"] == 3, f"La operacion fallo 2 veces y funciono a la tercera: debio llamarse 3 veces, no {llamadas['n']}"
assert esperas == [1, 2], f"Las esperas deben ser base * 2 ** n -> [1, 2]; se obtuvo {esperas!r}"

esperas.clear()
llamadas["n"] = 0

async def siempre_falla():
    llamadas["n"] += 1
    raise ConnectionError("servidor caido")

try:
    await con_reintentos(siempre_falla, intentos=4, base=0.5, dormir=dormir_falso)
except ConnectionError:
    pass
else:
    raise AssertionError("Si fallan todos los intentos debe salir el ConnectionError, no devolver un valor")
assert llamadas["n"] == 4, f"Con intentos=4 la operacion debe llamarse 4 veces, no {llamadas['n']}"
assert esperas == [0.5, 1.0, 2.0], f"Tras el ultimo fallo no se espera: se esperaba [0.5, 1.0, 2.0] y se obtuvo {esperas!r}"

esperas.clear()
llamadas["n"] = 0

async def error_permanente():
    llamadas["n"] += 1
    raise ValueError("peticion mal formada")

try:
    await con_reintentos(error_permanente, intentos=3, base=1, dormir=dormir_falso)
except ValueError:
    pass
else:
    raise AssertionError("Un ValueError debe salir tal cual")
assert llamadas["n"] == 1, f"Un error que no es ConnectionError no se reintenta; la operacion se llamo {llamadas['n']} veces"
assert esperas == [], f"Sin reintentos no debe haber esperas; se obtuvo {esperas!r}"

async def funciona():
    return 42

r = await con_reintentos(funciona)
assert r == 42, f"Si funciona a la primera, devuelve el resultado sin mas; se obtuvo {r!r}"
""",
            hint="Un `for n in range(intentos)` con un `try` dentro: `return await operacion()`. En `except ConnectionError`, "
                 "si `n == intentos - 1` usa `raise` (era el último); si no, `await dormir(base * 2 ** n)`. No captures "
                 "`Exception`: así los demás errores salen solos.",
        ),
        quiz(
            "async-q-olvidar-await",
            "Qué pasa al olvidar await",
            SKILL,
            "Dentro de una corrutina escribes `respuesta = llamar_llm(prompt)`, donde `llamar_llm` está definida con "
            "`async def`, y olvidas el `await`. ¿Qué contiene `respuesta`?",
            [
                "El texto que devuelve el modelo, pero la llamada se hizo de forma bloqueante",
                "Un objeto corrutina: el cuerpo de `llamar_llm` ni siquiera ha empezado a ejecutarse",
                "`None`, porque las funciones `async` no devuelven valores sin `await`",
                "Nada: Python lanza `SyntaxError` antes de ejecutar el programa",
            ],
            1,
            "Llamar a una función `async def` no la ejecuta: solo crea un objeto corrutina. Para ejecutarla y obtener su "
            "resultado hay que esperarla con `await` (o pasarla a `asyncio.gather`). No es un error de sintaxis; Python solo "
            "avisa con `RuntimeWarning: coroutine ... was never awaited`, y el fallo aparece más tarde, cuando intentas usar "
            "`respuesta` como si fuera un texto.",
        ),
        quiz(
            "async-q-bloqueante-fastapi",
            "Código bloqueante en un endpoint async",
            SKILL,
            "Un endpoint de FastAPI está declarado con `async def` y dentro llama a un LLM con una librería **síncrona** "
            "(sin `await`) que tarda 8 segundos. Mientras esa petición está en curso, ¿qué les pasa a las peticiones de los "
            "demás usuarios?",
            [
                "Nada: FastAPI mueve automáticamente cada endpoint `async def` a un hilo distinto",
                "Reciben un error `429 Too Many Requests` hasta que termine la primera",
                "Se atienden con normalidad, porque `async def` hace asíncrono todo lo que hay dentro",
                "Quedan esperando: el bucle de eventos está retenido por la llamada bloqueante y no puede atender a nadie más",
            ],
            3,
            "Los endpoints `async def` se ejecutan en el bucle de eventos, que solo queda libre cuando la corrutina llega a "
            "un `await`. Una llamada síncrona de 8 segundos lo retiene todo ese tiempo y congela al resto de usuarios. "
            "`async def` no convierte en asíncrono el código que contiene. Soluciones: usar el cliente asíncrono con `await`, "
            "envolver la llamada en `asyncio.to_thread` o declarar el endpoint con `def` (FastAPI ejecuta esos en un hilo "
            "aparte).",
        ),
    ],
}
