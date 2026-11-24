# Python asíncrono: concurrencia para llamadas a LLM y APIs

Casi todo lo que vas a construir como AI Engineer pasa la mayor parte del tiempo **esperando**: a que un modelo de lenguaje termine de
responder, a que una API externa conteste, a que la base de datos devuelva filas. Mientras espera, tu programa no calcula nada; solo
está parado. El código **asíncrono** sirve para aprovechar esas esperas: mientras una llamada está en camino, el programa avanza con
otras.

En este capítulo vas a aprender:

- Por qué el código secuencial es lento cuando hay red de por medio, con números.
- Qué son una **corrutina**, `async def`, `await` y el **bucle de eventos**.
- A lanzar varias llamadas a la vez con `asyncio.gather` y a manejar los fallos de algunas.
- A poner **timeouts**, **limitar la concurrencia**, **reintentar** y entender la **cancelación**.
- Qué pasa si metes código bloqueante en una función `async`, y cuándo usar `async def` o `def` en FastAPI.
- La base del streaming de tokens: los **generadores asíncronos**.

No necesitas saber nada de concurrencia: se explica cada pieza desde cero.

---

## 1. El problema: esperar a la red

Una llamada a un LLM tarda segundos. Imagina que tu cliente te pide clasificar 10 reseñas y cada llamada al modelo tarda 2 segundos.
Con el código que ya sabes escribir, las llamadas van **una detrás de otra**:

```python
for reseña in reseñas:
    clasificar(reseña)        # 2 s cada una; el programa no hace nada mientras espera
```

Total: 10 × 2 = **20 segundos**. Pero fíjate en qué gasta el tiempo tu programa: no está calculando, está esperando a que el servidor
del proveedor responda. Si en lugar de esperar una respuesta antes de enviar la siguiente petición envías las 10 **de una vez** y
luego recoges las respuestas, el total es lo que tarde la más lenta: **unos 2 segundos**.

| Forma | Cómo trabaja | Tiempo con 10 llamadas de 2 s |
|---|---|---|
| Secuencial | Envía una, espera, envía la siguiente | 20 s |
| Concurrente | Envía todas y espera las respuestas juntas | 2 s aproximadamente |

A eso se le llama **concurrencia**: tener varias tareas en marcha a la vez, avanzando con una mientras las otras esperan. No es lo
mismo que **paralelismo** (varios procesadores calculando al mismo tiempo). Con `asyncio` hay **un solo hilo** que nunca hace dos
cosas en el mismo instante; lo que hace es no quedarse parado. Por eso sirve para tareas de **espera** (red, base de datos) y no
acelera las de **cálculo** (procesar una imagen, entrenar un modelo).

---

## 2. Corrutinas: `async def` y `await`

Una función definida con `async def` es una **función corrutina**. La diferencia con una función normal es que puede **pausarse** en
ciertos puntos y continuar más tarde desde donde se quedó.

```python
import asyncio

async def pedir_clima(ciudad):
    print("pido", ciudad)
    await asyncio.sleep(1)          # simula 1 segundo de espera de red
    print("llega", ciudad)
    return ciudad + ": 28 grados"
```

Dos palabras nuevas:

- **`async def`** declara que la función es una corrutina.
- **`await`** significa: "esto va a tardar; pausa esta función aquí y, cuando el resultado esté listo, continúa en la línea
  siguiente". Mientras está en pausa, el programa puede avanzar con otras tareas.

`asyncio.sleep(1)` es la versión asíncrona de `time.sleep(1)`: espera un segundo **sin bloquear** al resto. En este capítulo la usamos
para simular llamadas de red.

`await` solo se puede escribir **dentro de una función `async def`**. Entonces, ¿quién llama a la primera? En un script de tu
máquina, `asyncio.run`:

```python
async def main():
    texto = await pedir_clima("Caracas")
    print(texto)

asyncio.run(main())     # arranca el bucle de eventos, ejecuta main() y lo cierra
```

`asyncio.run(...)` se escribe **una sola vez**, en el punto de entrada del programa. En FastAPI no lo escribes nunca: el servidor ya
tiene su bucle en marcha. Tampoco en los ejercicios de esta plataforma: el navegador ya tiene un bucle funcionando y `asyncio.run`
falla; las pruebas llaman a tu función con `await` directamente.

### El error clásico: olvidar `await`

Llamar a una función corrutina **no la ejecuta**. Solo crea un **objeto corrutina**, que es como una receta sin cocinar:

```python
async def main():
    texto = pedir_clima("Caracas")      # falta await
    print(texto)
```

Esto imprime algo como `<coroutine object pedir_clima at 0x7f3a...>` y Python avisa con
`RuntimeWarning: coroutine 'pedir_clima' was never awaited`. Ni siquiera se imprimió `pido Caracas`: el cuerpo de la función no
llegó a empezar. Cuando veas `coroutine object` en un mensaje de error o en una respuesta JSON rara, la causa casi siempre es un
`await` que falta.

---|---|
| `pedir_clima("Caracas")` | Un objeto corrutina (todavía no se ha ejecutado nada) |
| `await pedir_clima("Caracas")` | El valor que devuelve: `"Caracas: 28 grados"` |

---

## 3. El bucle de eventos

¿Quién decide qué corrutina avanza en cada momento? El **bucle de eventos** (*event loop*). Piensa en un restaurante con **un solo
mesonero** y muchas mesas:

1. Toma el pedido de la mesa 1 y lo lleva a la cocina.
2. **No se queda parado frente a la cocina** esperando el plato. Va a la mesa 2 y toma su pedido.
3. Cuando la cocina avisa de que un plato está listo, lo lleva a su mesa y sigue con lo que esa mesa necesite.

El mesonero es el bucle de eventos; las mesas son las corrutinas; la cocina es la red. Cada `await` es el momento en que una mesa
dice "ya pedí, estoy esperando", y el mesonero queda libre para atender a otra. Un solo mesonero atiende veinte mesas porque casi
todo el tiempo de una mesa es espera.

La analogía también explica el mayor peligro: si en una mesa lo entretienen cinco minutos **sin soltarlo**, las demás mesas no
reciben nada. Eso es el código bloqueante, que verás en la sección 9.

Una consecuencia importante: una corrutina solo cede el turno **en un `await`**. Entre dos `await`, su código se ejecuta seguido, sin
interrupciones.

### Comprueba que entendiste

**Pregunta:** dentro de una función `async` escribes `datos = descargar(url)`, donde `descargar` está definida con `async def`.
Después haces `print(datos["total"])` y obtienes `TypeError: 'coroutine' object is not subscriptable`. ¿Qué pasó?

**Respuesta:** faltó `await`. `descargar(url)` no ejecutó la función: devolvió un objeto corrutina, y un objeto corrutina no es un
diccionario, así que no admite `["total"]`. Lo correcto es `datos = await descargar(url)`.

---

## 4. Varias llamadas a la vez con `asyncio.gather`

Poner un `await` detrás de otro sigue siendo secuencial:

```python
async def main():
    a = await pedir_clima("Caracas")      # 1 s
    b = await pedir_clima("Bogota")       # 1 s más: 2 s en total
```

Para lanzarlas a la vez se usa **`asyncio.gather`**: recibe varias corrutinas, las pone todas en marcha y espera a que terminen
todas.

```python
async def main():
    resultados = await asyncio.gather(
        pedir_clima("Caracas"),
        pedir_clima("Bogota"),
        pedir_clima("Lima"),
    )
    print(resultados)
```

Salida:

```
pido Caracas
pido Bogota
pido Lima
llega Caracas
llega Bogota
llega Lima
['Caracas: 28 grados', 'Bogota: 28 grados', 'Lima: 28 grados']
```

Síguelo a mano: la primera corrutina imprime `pido Caracas` y llega a su `await` (se pausa); el bucle pasa a la segunda, luego a
la tercera. Un segundo después las tres despiertan. Tiempo total: **1 segundo**, no 3.

Fíjate en que a `gather` se le pasan las corrutinas **sin `await`** (objetos corrutina); el `await` va delante de `gather`.

**El orden de los resultados** es el de los **argumentos**, no el de llegada. Aunque Lima respondiera primero, su resultado seguiría
en la tercera posición. Gracias a eso puedes emparejar cada resultado con su entrada.

### Con una lista: el asterisco

Normalmente no tienes tres llamadas escritas a mano, sino una lista. `gather` no recibe una lista: recibe las corrutinas como
argumentos separados. El asterisco `*` **desempaqueta** una lista en argumentos:

```python
ciudades = ["Caracas", "Bogota", "Lima"]
corrutinas = [pedir_clima(c) for c in ciudades]     # lista de objetos corrutina, aún sin ejecutar
resultados = await asyncio.gather(*corrutinas)       # igual que gather(corrutinas[0], corrutinas[1], corrutinas[2])
```

Por dentro, `gather` envuelve cada corrutina en una **tarea** (*task*): una corrutina que el bucle ya tiene en marcha. Puedes crear
una tú mismo con `asyncio.create_task(corrutina)` cuando quieras lanzar algo y esperarlo más tarde.

---

## 5. Errores parciales: `return_exceptions=True`

Con 10 llamadas, es normal que alguna falle. Por defecto, si una corrutina lanza una excepción, `await asyncio.gather(...)` **lanza
esa excepción** y pierdes los resultados de las que sí funcionaron (las demás siguen ejecutándose, pero ya nadie recoge lo que
devuelven).

Con `return_exceptions=True`, `gather` no lanza nada: devuelve una lista donde cada posición es **el resultado o el objeto
excepción** de esa llamada.

```python
async def pedir_clima_real(ciudad):
    await asyncio.sleep(0.5)
    if ciudad == "Atlantida":
        raise ValueError("ciudad desconocida")
    return ciudad + ": 28 grados"

async def main():
    ciudades = ["Caracas", "Atlantida", "Lima"]
    resultados = await asyncio.gather(
        *[pedir_clima_real(c) for c in ciudades],
        return_exceptions=True,
    )
    for ciudad, r in zip(ciudades, resultados):
        if isinstance(r, Exception):
            print(ciudad, "-> fallo:", r)
        else:
            print(ciudad, "->", r)
```

```
Caracas -> Caracas: 28 grados
Atlantida -> fallo: ciudad desconocida
Lima -> Lima: 28 grados
```

`zip` recorre las dos listas en paralelo (funciona porque el orden está garantizado) e `isinstance(r, Exception)` distingue los
fallos. Es el patrón que usarás al procesar lotes: guardas lo que salió bien, registras lo que falló y decides si lo reintentas.

---

## 6. Timeouts con `asyncio.wait_for`

Una llamada de red puede quedarse colgada indefinidamente. **Toda llamada externa necesita un tiempo máximo.**
`asyncio.wait_for(corrutina, timeout=segundos)` espera el resultado como mucho ese tiempo; si se agota, **cancela** la corrutina y
lanza `TimeoutError`:

```python
async def main():
    try:
        texto = await asyncio.wait_for(pedir_clima("Caracas"), timeout=0.5)
    except asyncio.TimeoutError:
        texto = "No hay datos del clima en este momento"
    print(texto)
```

Como `pedir_clima` tarda 1 segundo y el límite es 0,5, se imprime `pido Caracas` y luego el mensaje alternativo; `llega Caracas` no
aparece nunca, porque la corrutina fue cancelada a mitad de su espera. (`asyncio.TimeoutError` y `TimeoutError` son la misma
excepción desde Python 3.11.)

Un timeout no es solo protección técnica: es una decisión de producto. Un usuario de un chatbot no espera 60 segundos; es mejor
responderle a los 15 con un "inténtalo de nuevo" que dejarlo mirando una pantalla quieta.

---

## 7. Limitar la concurrencia con `asyncio.Semaphore`

Lanzar 500 llamadas a la vez con `gather` no es buena idea. Los proveedores de LLM imponen **límites de peticiones** (*rate limits*):
si los superas, responden `429 Too Many Requests`. Necesitas concurrencia, pero **con tope**.

Un **semáforo** es un contador de plazas libres, como un estacionamiento con 3 puestos: si hay puesto, entras; si no, esperas a que
alguien salga.

```python
async def traducir(texto, semaforo):
    async with semaforo:                 # ocupa una plaza (o espera a que haya una)
        await asyncio.sleep(1)           # la llamada real iría aquí
        return texto.upper()
                                         # al salir del bloque, la plaza queda libre

async def main():
    semaforo = asyncio.Semaphore(3)      # como mucho 3 dentro a la vez
    textos = ["uno", "dos", "tres", "cuatro", "cinco", "seis"]
    resultados = await asyncio.gather(*[traducir(t, semaforo) for t in textos])
```

`async with` es la versión asíncrona del `with` que ya conoces: entra, ejecuta el bloque y **garantiza la salida** aunque haya una
excepción. Aquí las 6 corrutinas arrancan, pero solo 3 pasan del `async with`; las otras esperan su turno. Tiempo total: 2 segundos
(dos tandas de 3) en lugar de 6 en secuencial.

Dos detalles: **todas las corrutinas deben compartir el mismo semáforo** (si creas uno nuevo dentro de `traducir`, cada llamada
tendría el suyo y no limitaría nada), y conviene crearlo dentro de una función `async`, no como variable global del módulo.

### Comprueba que entendiste

**Pregunta:** lanzas con `gather` 9 llamadas que tardan 2 segundos cada una, protegidas por un `Semaphore(3)`. ¿Cuánto tarda el total,
aproximadamente? ¿Y en qué orden quedan los resultados?

**Respuesta:** unos 6 segundos: solo 3 llamadas están dentro a la vez, así que son tres tandas de 2 segundos (en secuencial serían 18 y
sin límite, 2). Los resultados quedan en el orden en que pasaste las corrutinas a `gather`, sin importar cuál terminó primero.

---

## 8. Reintentos con espera exponencial

Muchos errores de red son **temporales**: un `429`, un `503`, un timeout. Lo razonable es reintentar, pero no de inmediato: si el
servidor está saturado, insistir al instante lo empeora. La **espera exponencial** (*exponential backoff*) duplica la pausa en cada
intento: 1 s, 2 s, 4 s...

```python
import random

async def clima_con_reintentos(ciudad, intentos=4):
    for intento in range(intentos):                  # intento vale 0, 1, 2, 3
        try:
            return await asyncio.wait_for(pedir_clima(ciudad), timeout=5)
        except asyncio.TimeoutError:
            if intento == intentos - 1:              # era el último: no hay más oportunidades
                raise
            espera = 2 ** intento + random.random()  # 1, 2, 4 s... más una fracción al azar
            await asyncio.sleep(espera)
```

Línea a línea: si la llamada funciona, `return` sale de la función y del bucle. Si falla y quedan intentos, se calcula la espera
(`2 ** 0 = 1`, `2 ** 1 = 2`, `2 ** 2 = 4`) y se duerme con `await asyncio.sleep`, que **no bloquea** a las demás tareas. Si falla el
último intento, `raise` sin nada más vuelve a lanzar la misma excepción para que la vea quien llamó.

La fracción aleatoria (*jitter*) evita que muchos clientes que fallaron a la vez reintenten todos en el mismo instante. Y solo se
reintentan los errores **temporales**: un `400` por una petición mal formada fallará igual las cuatro veces, y un `401` por una clave
inválida también.

---

## 9. Cancelación

**Cancelar** una tarea es pedirle que se detenga. La tarea se entera porque, en el `await` donde estaba pausada, se lanza la
excepción **`asyncio.CancelledError`**. Ya viste un caso: `wait_for` cancela la corrutina cuando se agota el tiempo. A mano se hace
con `tarea.cancel()`:

```python
async def trabajo_largo():
    try:
        print("empiezo")
        await asyncio.sleep(10)
        print("termino")                       # no llega a imprimirse
    except asyncio.CancelledError:
        print("me cancelaron: limpio y salgo")
        raise                                  # siempre se vuelve a lanzar

async def main():
    tarea = asyncio.create_task(trabajo_largo())
    await asyncio.sleep(0.1)                   # le da tiempo a empezar
    tarea.cancel()
    try:
        await tarea
    except asyncio.CancelledError:
        print("la tarea quedó cancelada")
```

Imprime `empiezo`, `me cancelaron: limpio y salgo` y `la tarea quedó cancelada`.

Lo que debes recordar:

- `CancelledError` **no hereda de `Exception`** (hereda de `BaseException`), así que un `except Exception:` no la atrapa. Es a
  propósito: tu manejo de errores general no debe tragarse una cancelación.
- Si la capturas para limpiar (cerrar una conexión, guardar un registro), **vuelve a lanzarla** con `raise`. Si la silencias, la tarea
  sigue viva y quien la canceló cree que se detuvo. Para limpiar suele bastar un `try: ... finally: ...`.

**¿Por qué te importa?** Piensa en tu chatbot con streaming: el usuario hace una pregunta y cierra la pestaña a mitad de la
respuesta. El servidor detecta la desconexión y cancela la tarea que estaba generando esa respuesta. Si tu código respeta la
cancelación, la llamada al modelo se corta y **dejas de pagar tokens** que nadie va a leer.

---

## 10. Código bloqueante dentro de `async`

Este es el error más dañino y el más difícil de ver. Recuerda al mesonero: solo queda libre en un `await`. Si dentro de una
corrutina llamas a algo que tarda y **no es asíncrono**, el bucle entero se detiene:

```python
import time

async def mala(nombre):
    time.sleep(1)               # bloquea: el bucle no puede atender a nadie más
    return nombre

async def buena(nombre):
    await asyncio.sleep(1)      # cede el turno mientras espera
    return nombre
```

`await asyncio.gather(buena("a"), buena("b"), buena("c"))` tarda 1 segundo. Con `mala`, tarda **3**: aunque uses `gather`, cada
`time.sleep` retiene el bucle y se ejecutan en fila. No hay error ni aviso; solo lentitud.

Son bloqueantes: `time.sleep`, la librería `requests`, los drivers de base de datos síncronos, leer archivos grandes y cualquier
cálculo largo. La pista para reconocerlos: tardan y **no llevan `await`**.

Si no existe versión asíncrona de lo que necesitas, **`asyncio.to_thread`** ejecuta una función normal en otro hilo y te deja
esperarla con `await` sin bloquear el bucle:

```python
def generar_pdf(datos):          # función normal y lenta
    ...

async def main():
    pdf = await asyncio.to_thread(generar_pdf, datos)    # la función y sus argumentos, separados por coma
```

(Pruébalo en tu máquina: en los ejercicios del navegador no hay hilos.)

### `async def` o `def` en FastAPI

FastAPI acepta las dos formas en un endpoint y las trata distinto:

| Endpoint | Dónde se ejecuta | Úsalo cuando |
|---|---|---|
| `async def` | En el bucle de eventos | Dentro todo lo lento lleva `await` (cliente HTTP asíncrono, SDK asíncrono de un LLM) |
| `def` | En un hilo aparte, de un grupo de hilos | Dentro usas librerías bloqueantes (`requests`, un driver síncrono) |

```python
@app.post("/resumen")
async def resumen(peticion: Peticion):
    texto = await llamar_llm(peticion.texto)     # mientras espera, el servidor atiende otras peticiones
    return {"resumen": texto}
```

La combinación que rompe un servidor es **`async def` con código bloqueante dentro**: una sola petición lenta congela a **todos** los
usuarios, porque comparten el mismo bucle. Si dudas, usa `def`: es menos eficiente, pero no bloquea a nadie.

---

## 11. `async for` y generadores asíncronos: la base del streaming

En *Python profesional* viste los generadores: funciones con `yield` que entregan valores de uno en uno. Un **generador asíncrono** es
lo mismo, pero puede hacer `await` entre un valor y el siguiente. Se define con `async def` más `yield`, y se recorre con
**`async for`**:

```python
async def tokens_falsos(texto):
    for palabra in texto.split():
        await asyncio.sleep(0.2)        # simula la espera hasta el siguiente fragmento del modelo
        yield palabra

async def main():
    async for token in tokens_falsos("Hola, soy tu asistente"):
        print(token, end=" ", flush=True)
```

Las palabras aparecen una a una, cada 0,2 segundos, en lugar de todas al final. Así funciona el **streaming de tokens**: el SDK del
proveedor te da un generador asíncrono de fragmentos, tú los recorres con `async for` y reenvías cada uno al navegador en cuanto
llega. Mientras esperas el siguiente fragmento, el servidor atiende a otros usuarios. El formato para enviarlos (SSE) y cómo leerlos
desde React lo estudiarás en *Interfaces para apps con IA*; aquí quédate con la idea: `async for` es un `for` que sabe esperar.

Un fallo habitual es recorrerlo con un `for` normal: obtienes `TypeError: 'async_generator' object is not iterable`.

---

## 12. Un cliente HTTP asíncrono: `httpx`

Para hacer peticiones HTTP reales sin bloquear necesitas un cliente asíncrono. El más usado es **httpx** (`pip install httpx`). Este
ejemplo es para ejecutarlo en tu máquina, con la API del capítulo anterior arrancada en el puerto 8000:

```python
import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(timeout=10) as cliente:
        respuestas = await asyncio.gather(
            cliente.get("http://localhost:8000/salud"),
            cliente.get("http://localhost:8000/salud"),
            cliente.get("http://localhost:8000/salud"),
        )
    for r in respuestas:
        r.raise_for_status()             # lanza una excepción si el código es 4xx o 5xx
        print(r.status_code, r.json())

asyncio.run(main())
```

- `async with httpx.AsyncClient(...) as cliente` abre el cliente y lo cierra al terminar. Se crea **uno** y se reutiliza para todas
  las peticiones, no uno por petición.
- `cliente.get(...)` y `cliente.post(url, json={...})` son corrutinas: llevan `await` o se pasan a `gather`.
- `timeout=10` es el tiempo máximo por petición, en segundos.

Los SDK oficiales de los proveedores de LLM traen también un cliente asíncrono con esta misma forma de uso.

---

## 13. Errores típicos

| Síntoma | Causa | Solución |
|---|---|---|
| Aparece `<coroutine object ...>` o `RuntimeWarning: coroutine ... was never awaited` | Falta `await` | Añade `await` delante de la llamada |
| Usas `gather` y tarda igual que en secuencial | Hay código bloqueante (`time.sleep`, `requests`) dentro | Usa la versión asíncrona o `asyncio.to_thread` |
| `RuntimeError: asyncio.run() cannot be called from a running event loop` | Llamas a `asyncio.run` donde ya hay un bucle (FastAPI, un notebook, esta plataforma) | Usa `await` directamente |
| Errores `429` al procesar un lote | Demasiadas llamadas simultáneas | `asyncio.Semaphore` compartido |
| Una tarea cancelada sigue ejecutándose | Capturas `CancelledError` y no la relanzas | `raise` después de limpiar |
| La API entera se congela cuando una petición es lenta | Endpoint `async def` con código bloqueante | Cámbialo a `def` o usa librerías asíncronas |

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Concurrencia | Aprovechar las esperas: 10 llamadas de 2 s pasan de 20 s a unos 2 s. Un solo hilo; no acelera cálculos |
| `async def` | Define una corrutina; llamarla sin `await` solo crea un objeto corrutina |
| `await` | Pausa la corrutina hasta tener el resultado y cede el turno al bucle |
| `asyncio.gather` | Lanza varias a la vez; resultados en el orden de los argumentos; `*lista` para desempaquetar |
| `return_exceptions=True` | Cada posición trae el resultado o la excepción; se separan con `isinstance` |
| `asyncio.wait_for` | Tiempo máximo; al agotarse cancela y lanza `TimeoutError` |
| `asyncio.Semaphore` | Tope de llamadas simultáneas con `async with`; uno compartido |
| Cancelación | `CancelledError` aparece en el `await`; no es `Exception`; limpiar y relanzar |
| Bloqueante | `time.sleep` y `requests` congelan el bucle; `asyncio.sleep`, cliente asíncrono o `asyncio.to_thread` |
| FastAPI | `async def` si todo lleva `await`; `def` si hay librerías bloqueantes |

Para consultar: la documentación oficial de `asyncio` está en https://docs.python.org/3/library/asyncio.html

## Autoevaluación final

1. ¿Por qué 10 llamadas de 2 segundos pueden tardar 2 segundos en total y no 20?
2. ¿Qué devuelve llamar a una función `async def` sin `await`?
3. ¿En qué momento puede el bucle de eventos pasar de una corrutina a otra?
4. Pasas a `gather` tres corrutinas que tardan 3, 1 y 2 segundos. ¿En qué orden vienen los resultados y cuánto tarda?
5. ¿Qué cambia con `return_exceptions=True`?
6. ¿Qué hace `asyncio.wait_for` cuando se agota el tiempo?
7. ¿Para qué sirve un `asyncio.Semaphore(5)` al llamar a un proveedor de LLM?
8. En un reintento con espera exponencial, ¿cuánto se espera tras el primer, el segundo y el tercer fallo (sin la parte aleatoria)?
9. ¿Por qué no debes silenciar `CancelledError`?
10. Tienes un endpoint `async def` que usa `requests.get(...)`. ¿Qué problema hay y cómo lo arreglas?

**Respuestas:** 1) Porque el tiempo se va en esperar al servidor, no en calcular: si envías todas a la vez, las esperas se solapan
y el total es lo que tarde la más lenta. 2) Un objeto corrutina; el cuerpo de la función no se ejecuta. 3) Solo cuando la corrutina
llega a un `await`. 4) En el orden de los argumentos (la de 3, la de 1, la de 2); tarda unos 3 segundos. 5) `gather` no lanza la
excepción: la devuelve en la posición de la llamada que falló, y conservas los demás resultados. 6) Cancela la corrutina y lanza
`TimeoutError`. 7) Para que no haya más de 5 llamadas simultáneas y no superar el límite de peticiones (errores `429`). 8) 1, 2 y 4
segundos. 9) Porque la tarea seguiría ejecutándose (y gastando) aunque quien la canceló cree que se detuvo; se limpia y se relanza.
10) `requests` es bloqueante y congela el bucle para todos los usuarios; se arregla usando `httpx.AsyncClient` con `await`,
envolviendo la llamada en `asyncio.to_thread` o declarando el endpoint con `def`.
