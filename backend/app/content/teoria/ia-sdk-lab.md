# Laboratorio: tu primer proyecto con el SDK de un LLM

En *Cómo funcionan los LLMs por dentro* viste la forma de una llamada a la API. Aquí dejas de leer y la haces: vas a llamar a un modelo
**real** desde tu máquina, con tu propia clave, y a construir alrededor todo lo que un cliente espera de un trabajo profesional: manejo
de errores, control del gasto y una conversación que no se rompe.

Cómo usar este capítulo:

- Es un **laboratorio**: cada sección es un paso con **qué hacer**, el **código**, **qué deberías ver** y los **errores frecuentes**.
  Hazlo en tu ordenador, en orden, y marca cada paso en la lista de verificación de la práctica.
- La plataforma no puede llamar a un modelo (los ejercicios corren en tu navegador, sin red). Por eso los ejercicios autocorregidos
  practican la **lógica que rodea** a la llamada (historial, costos, reintentos, streaming) con clientes simulados.
- **Lo que cambia con el tiempo no se memoriza, se consulta**: identificadores de modelos, precios, límites y parámetros nuevos. Cuando
  leas "confírmalo en la documentación oficial", hazlo: es un hábito del oficio.

---

## 1. Preparar el proyecto

**Qué hacer.** Crea una carpeta, un entorno virtual e instala dos paquetes:

```powershell
mkdir sdk-lab; cd sdk-lab
python -m venv .venv
.venv\Scripts\Activate.ps1          # en macOS o Linux: source .venv/bin/activate
pip install anthropic python-dotenv
git init
```

En la consola web del proveedor: crea una cuenta, añade un saldo pequeño, **configura un límite de gasto mensual** (búscalo en los
ajustes de facturación o de límites) y crea una clave de API. La clave se muestra una sola vez.

Crea dos archivos. `.env` guarda la clave en una sola línea, con la forma `ANTHROPIC_API_KEY=` seguida de tu clave, sin comillas ni
espacios. `.gitignore` impide que git la suba:

```
.env
.venv/
__pycache__/
```

Y un archivo `config.py` que usarán todos los pasos:

```python
from dotenv import load_dotenv

load_dotenv()                   # copia las variables de .env al entorno del proceso

MODELO = "claude-opus-5-5"      # el identificador que usa este curso
```

Los identificadores de modelo cambian con cada generación. Abre la lista de modelos en la documentación oficial, copia el identificador
exacto y, para practicar, elige el más barato de la línea Haiku: aquí no necesitas el más capaz.

**Qué deberías ver.** `git status` muestra `.gitignore` y `config.py`, pero **no** `.env`.

**Errores frecuentes.**

- PowerShell se niega a activar el entorno: ejecuta `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` una vez.
- `ModuleNotFoundError: No module named 'anthropic'`: instalaste sin el entorno activado (el prompt debe empezar por `(.venv)`).
- `.env` aparece en `git status`: el `.gitignore` está mal escrito o en otra carpeta. Si ya subiste una clave a un repositorio,
  **revócala** en la consola y crea otra: borrarla del historial no basta.

---

## 2. Primera llamada y anatomía de la respuesta

**Qué hacer.** Crea `paso2.py`:

```python
import anthropic
from config import MODELO

client = anthropic.Anthropic()      # lee ANTHROPIC_API_KEY del entorno

respuesta = client.messages.create(
    model=MODELO,
    max_tokens=300,
    messages=[{"role": "user", "content": "Explica qué es una API en dos frases."}],
)

print(respuesta)
```

Ejecútalo con `python paso2.py`. Esta vez imprimimos el objeto **entero** a propósito, para que lo veas por dentro.

**Qué deberías ver.** Un objeto con muchos campos. Localiza estos tres:

| Campo | Qué es | Para qué lo usas |
|---|---|---|
| `content` | Lista de bloques; aquí, uno solo con `type="text"` | El texto está en `respuesta.content[0].text` |
| `stop_reason` | Por qué dejó de generar | `"end_turn"` significa que terminó por sí mismo |
| `usage` | `input_tokens` y `output_tokens` | Lo que te van a cobrar por esta llamada |

Ahora cambia el `print` por un bucle que recorra `respuesta.content` y muestre solo el texto de los bloques de tipo `"text"` (como en el
capítulo anterior), y añade al final una línea con `stop_reason` y los dos contadores de `usage`.

**Errores frecuentes.**

- `AuthenticationError` (estado 401): la clave no se cargó. Comprueba que `.env` está en la carpeta desde la que ejecutas y que
  `config` se importa **antes** de crear el cliente.
- Un error que menciona el saldo o los créditos: falta añadir saldo en la consola.
- `NotFoundError` (404): el identificador del modelo está mal escrito o ya fue retirado.

### Comprueba que entendiste

**Pregunta:** ¿por qué `content` es una lista y no directamente un texto?

Respuesta: porque una respuesta puede traer varios bloques de tipos distintos: texto, peticiones de herramienta, razonamiento. Si
asumes que siempre es un único bloque de texto, tu programa fallará el día que el modelo pida una herramienta (paso 6).

---

## 3. System prompt y conversación de varios turnos

Ya sabes que la API no tiene memoria. Ahora compruébalo tú.

**Qué hacer.** En `paso3.py`, haz **dos llamadas separadas**: en la primera envía "Me llamo" y tu nombre; en la segunda, con una lista
`messages` nueva, pregunta "¿Cómo me llamo?". Verás que no lo sabe. Después escribe el bucle de conversación:

```python
import anthropic
from config import MODELO

client = anthropic.Anthropic()
SISTEMA = "Eres un tutor de Python paciente. Responde en español y en menos de 60 palabras."
historial = []

while True:
    entrada = input("tú> ").strip()
    if entrada == "salir":
        break
    historial.append({"role": "user", "content": entrada})
    respuesta = client.messages.create(
        model=MODELO, max_tokens=300, system=SISTEMA, messages=historial,
    )
    texto = "".join(b.text for b in respuesta.content if b.type == "text")
    historial.append({"role": "assistant", "content": texto})
    print("bot>", texto)
    print("   [entrada:", respuesta.usage.input_tokens, "tokens]")
```

Las dos líneas con `historial.append` son toda la "memoria" del chatbot: guardas lo que dijo el usuario **y** lo que respondió el modelo,
y lo reenvías completo cada vez.

**Qué deberías ver.** El bot recuerda tu nombre, respeta el tono del `system`, y el número de tokens de entrada **sube en cada turno**
aunque escribas mensajes cortos: estás pagando otra vez todo lo anterior.

**Errores frecuentes.**

- Error 400 por el formato de los mensajes: la conversación debe empezar con un mensaje `user`, y un `content` vacío (pulsar Enter sin
  escribir) también se rechaza. Valida la entrada antes de añadirla.
- Poner el system prompt como un mensaje con `"role": "system"` dentro de `messages`: en esta API va en el parámetro `system`.
- Olvidar guardar la respuesta del asistente: el modelo solo ve tus preguntas y pierde el hilo.

---

## 4. Parámetros: max_tokens y temperatura

**Qué hacer.** Dos experimentos sobre `paso2.py`.

**Experimento A.** Pide "Escribe un cuento de 300 palabras" con `max_tokens=40`. Verás el texto cortado a mitad de frase y
`stop_reason == "max_tokens"`. Dos lecciones: `max_tokens` es un **tope que corta**, no una instrucción que el modelo "intenta cumplir"
(la longitud se pide en el prompt), y tu código debe **mirar `stop_reason`** para no entregar como buena una respuesta truncada.

**Experimento B.** Añade `temperature=0.2` a la llamada y ejecútala. Según el modelo que uses, pasará una de dos cosas:

- La acepta. Entonces repite la misma pregunta varias veces con un valor bajo y con uno alto y compara cuánto varían las respuestas.
- La rechaza con un error 400 (`BadRequestError`). Como viste en el capítulo anterior, los modelos más recientes de Claude ya no admiten
  los parámetros de muestreo. Lee el mensaje de error completo: dice exactamente qué parámetro sobra.

La segunda salida te presenta, además, un error **que no se arregla reintentando** (paso 7).

### Comprueba que entendiste

**Pregunta:** un cliente se queja de que su bot a veces responde con frases a medias. ¿Qué revisas primero?

Respuesta: el `stop_reason` de esas respuestas. Si vale `"max_tokens"`, el tope es demasiado bajo para lo que se le pide al modelo: hay
que subirlo o pedir respuestas más cortas en el system prompt, y registrar los casos truncados para detectarlos.

---

## 5. Streaming en la terminal

**Qué hacer.** En `paso5.py`, sustituye `create` por `stream`:

```python
with client.messages.stream(
    model=MODELO,
    max_tokens=600,
    messages=[{"role": "user", "content": "Explica qué es un entorno virtual de Python."}],
) as stream:
    for fragmento in stream.text_stream:
        print(fragmento, end="", flush=True)
    final = stream.get_final_message()

print()
print(final.stop_reason, final.usage.output_tokens)
```

`text_stream` entrega los trozos de texto según llegan. `get_final_message()` devuelve, al terminar, el mismo objeto que te habría dado
`create`: con su `content`, su `stop_reason` y su `usage`. Así no pierdes los contadores por usar streaming.

**Qué deberías ver.** El texto aparece poco a poco. El tiempo total es parecido al de `create`; lo que cambia es que el usuario empieza
a leer casi de inmediato.

Por debajo, el servidor envía una secuencia de **eventos**: el inicio del mensaje, fragmentos de texto, el motivo de parada con el uso
final y el cierre. `text_stream` filtra esa secuencia y te da solo el texto. Si quieres ver los eventos crudos, recorre `stream`
directamente (`for evento in stream:`) e imprime `evento.type`. En la práctica ensamblarás una respuesta a partir de eventos simulados.

**Errores frecuentes.**

- No aparece nada hasta el final: falta `flush=True` (la terminal acumula el texto hasta ver un salto de línea).
- Cada fragmento en una línea distinta: falta `end=""`.

---

## 6. Una herramienta sencilla

La teoría completa de tool calling (validación, permisos, cuándo no usar un agente) llega en *Agentes, tool calling y MCP*. Aquí solo
vas a ver el mecanismo funcionar una vez, con una herramienta inofensiva.

**Qué hacer.** En `paso6.py` (con los mismos `import` y el mismo `client` de los pasos anteriores):

```python
from datetime import datetime

HERRAMIENTAS = [{
    "name": "hora_actual",
    "description": "Devuelve la fecha y la hora actuales del ordenador del usuario. "
                   "Úsala cuando pregunten la hora, la fecha o el día de la semana.",
    "input_schema": {"type": "object", "properties": {}, "required": []},
}]

def hora_actual():
    return datetime.now().strftime("%A %d/%m/%Y %H:%M")

mensajes = [{"role": "user", "content": "¿Qué hora es? ¿Falta mucho para medianoche?"}]

for _ in range(5):                                  # límite de vueltas
    respuesta = client.messages.create(
        model=MODELO, max_tokens=500, tools=HERRAMIENTAS, messages=mensajes,
    )
    print("stop_reason:", respuesta.stop_reason)
    if respuesta.stop_reason != "tool_use":
        break
    mensajes.append({"role": "assistant", "content": respuesta.content})
    resultados = []
    for bloque in respuesta.content:
        if bloque.type == "tool_use":
            resultados.append({
                "type": "tool_result",
                "tool_use_id": bloque.id,
                "content": hora_actual(),
            })
    mensajes.append({"role": "user", "content": resultados})

print("".join(b.text for b in respuesta.content if b.type == "text"))
```

**Qué deberías ver.** Dos vueltas: la primera con `stop_reason: tool_use` (el modelo **pide** la herramienta; no la ejecuta) y la segunda
con `end_turn` y una respuesta que usa la hora real de tu máquina, un dato que el modelo no podía conocer. Hubo **dos llamadas** y la segunda reenvió todo: por eso el bucle lleva un límite.

**Errores frecuentes.**

- Error 400 que menciona `tool_use` o `tool_result`: no añadiste al historial el mensaje del asistente con su petición, o el
  `tool_use_id` no coincide. Cada petición necesita su resultado en el mensaje siguiente.
- El modelo responde "no puedo saber la hora" sin pedir la herramienta: la descripción es vaga. La descripción es un prompt.

---

## 7. Errores reales, reintentos y espera exponencial

La regla que ordena todo: **solo se reintenta lo que puede salir bien la próxima vez**.

| Situación | Excepción del SDK | ¿Reintentar? |
|---|---|---|
| Clave inválida o ausente (401) | `AuthenticationError` | No: arregla la clave |
| Sin permiso (403), modelo inexistente (404) | Subclases de `APIStatusError` | No |
| Petición mal formada (400) | `BadRequestError` | No: arregla el código |
| Demasiadas peticiones (429) | `RateLimitError` | Sí, esperando |
| Error o sobrecarga del servidor (5xx) | `APIStatusError` con `status_code >= 500` | Sí, esperando |
| Sin conexión o tiempo agotado | `APIConnectionError`, `APITimeoutError` | Sí, esperando |

**Espera exponencial** (*exponential backoff*): la espera se duplica en cada intento (1 s, 2 s, 4 s, 8 s...), con un tope y un número
máximo de intentos. Si reintentas de inmediato y sin pausa, empeoras la saturación que causó el error. Se suele añadir un poco de azar
(*jitter*) para que muchos clientes no reintenten todos en el mismo instante.

El SDK **ya hace esto por ti**: el cliente reintenta automáticamente los errores temporales unas pocas veces y admite dos ajustes:

```python
client = anthropic.Anthropic(max_retries=4, timeout=30.0)    # timeout en segundos
```

Los valores por defecto y qué errores exactos reintenta están en la documentación del SDK: confírmalos allí. Cuando los reintentos se
agotan, la excepción llega a tu código, y ahí decides tú:

```python
try:
    respuesta = client.messages.create(model=MODELO, max_tokens=300, messages=historial)
except anthropic.AuthenticationError:
    print("La clave de API no es válida. Revisa tu archivo .env.")
    raise
except anthropic.RateLimitError:
    print("Hay demasiadas peticiones ahora mismo. Inténtalo en un minuto.")
except anthropic.APIConnectionError:
    print("No hay conexión con el servicio.")
except anthropic.APIStatusError as error:
    print("Error de la API:", error.status_code)
```

El orden importa: Python entra en el **primer** `except` que encaje, así que las excepciones específicas van antes que la general
`APIStatusError`.

**Qué hacer.** Provoca tres errores y lee cada mensaje completo: (1) cambia la clave por un texto cualquiera en `.env`; (2) crea el
cliente con `timeout=0.01`; (3) usa un nombre de modelo inventado. Después restaura todo.

**Qué deberías ver.** Tres excepciones distintas. Con el timeout diminuto notarás que el programa tarda más de lo esperado en fallar: el
SDK reintentó antes de rendirse. Pon `max_retries=0` y compáralo.

### Comprueba que entendiste

**Pregunta:** tu bucle reintenta cualquier excepción cinco veces. ¿Qué pasa si la clave de API está revocada?

Respuesta: haces cinco peticiones inútiles, esperando entre ellas, antes de mostrar el error. El usuario espera para nada y el
diagnóstico se retrasa. Un 401 no se arregla solo: debe fallar a la primera con un mensaje claro.

---

## 8. Registrar tokens y costo de cada llamada

Lo que no se mide no se controla. Tu proyecto debe dejar, por cada llamada, una línea en un archivo de log.

**Qué hacer.** Crea `registro.py` con una tabla de precios **inventada para hacer cuentas** y una función que escriba una línea JSON por
llamada (formato JSON Lines):

```python
import json
from datetime import datetime

# Precios DE EJEMPLO en USD por millón de tokens. Sustitúyelos por los reales de tu modelo.
PRECIO_ENTRADA = 3.0
PRECIO_SALIDA = 15.0

def registrar(respuesta, ruta="llamadas.jsonl"):
    uso = respuesta.usage
    costo = (uso.input_tokens * PRECIO_ENTRADA + uso.output_tokens * PRECIO_SALIDA) / 1_000_000
    fila = {
        "momento": datetime.now().isoformat(timespec="seconds"),
        "modelo": respuesta.model,
        "entrada": uso.input_tokens,
        "salida": uso.output_tokens,
        "parada": respuesta.stop_reason,
        "costo_usd": round(costo, 6),
    }
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(fila) + "\n")
    return costo
```

Llama a `registrar(respuesta)` después de cada llamada del chat del paso 3. Los precios reales están en la página de precios del
proveedor: cópialos de allí.

**Qué deberías ver.** Un archivo `llamadas.jsonl` que crece una línea por turno, con `entrada` cada vez mayor. Añádelo al `.gitignore`:
los logs no se suben.

**Errores frecuentes.** Registrar solo las llamadas que salen bien (las que fallan también interesan: anota el tipo de error) y guardar
en el log el texto completo de las conversaciones de los usuarios sin haberlo pensado: son datos personales.

---

## 9. Prompt caching

**Qué es.** Si muchas llamadas empiezan con el **mismo prefijo largo** (un system prompt extenso, un manual, un catálogo), el proveedor
puede guardar ese prefijo ya procesado y, en las llamadas siguientes, cobrarte su lectura a un precio muy inferior al de la entrada
normal. La primera llamada, la que **escribe** la caché, cuesta algo más de lo normal.

**Cuándo ahorra.** Cuando el prefijo es largo, idéntico carácter por carácter y se reutiliza varias veces antes de que la caché caduque.
No ahorra si el prefijo es corto (hay un tamaño mínimo), si cambia en cada llamada o si solo lo usas una vez. El tamaño mínimo, la
duración y los precios exactos dependen del modelo: están en la documentación.

**Qué hacer.** Marca dónde termina la parte estable. El `system` pasa de ser un texto a ser una lista de bloques:

```python
respuesta = client.messages.create(
    model=MODELO,
    max_tokens=300,
    system=[{
        "type": "text",
        "text": MANUAL_LARGO,                        # varias páginas de texto fijo
        "cache_control": {"type": "ephemeral"},
    }],
    messages=[{"role": "user", "content": "¿Cuál es la política de devoluciones?"}],
)
print(respuesta.usage)
```

Ejecútalo **dos veces seguidas** con un texto largo de verdad (pega varias páginas de cualquier documento).

**Qué deberías ver.** En `usage` hay dos contadores más. En la primera ejecución, `cache_creation_input_tokens` es mayor que cero (se
escribió). En la segunda, `cache_read_input_tokens` es mayor que cero (se leyó) e `input_tokens` es pequeño: solo cuenta lo que no vino
de la caché. Esa es la comprobación: **si `cache_read_input_tokens` vale 0, no hay ahorro**, diga lo que diga tu código.

**Errores frecuentes.**

- Los dos contadores valen 0: el texto no alcanza el mínimo.
- Siempre se escribe y nunca se lee: algo cambia dentro del prefijo en cada llamada (una fecha, un identificador, el nombre del usuario).
  Lo variable va **después** de la parte marcada.

Amplía `registrar` para guardar también estos dos contadores, cada uno con su precio.

---

## 10. Procesamiento por lotes

No todo es un chat. Clasificar 5 000 reseñas o resumir 800 documentos no necesita respuesta inmediata. Para eso existe la **API de
lotes** (*Message Batches*): envías muchas peticiones juntas, cada una con un identificador tuyo; el proveedor las procesa en segundo
plano; consultas el estado del lote hasta que termina y descargas los resultados, que emparejas con tus datos por ese identificador. A
cambio de esperar, el precio es menor.

| Conviene | No conviene |
|---|---|
| Trabajo masivo que puede esperar horas | Un usuario esperando la respuesta |
| Procesos nocturnos, evaluaciones, migraciones | Pasos que dependen del resultado anterior (un agente) |

No vas a ejecutar un lote en este laboratorio: basta con que sepas **reconocer cuándo proponerlo**. El descuento, el plazo máximo y los
nombres exactos de los métodos están en la guía de lotes de la documentación.

---

## 11. Cliente asíncrono: varias peticiones a la vez

Cuando el resultado sí se necesita pronto pero hay muchas entradas **independientes** (veinte correos por clasificar), lanzas las
llamadas en paralelo con lo que aprendiste en *Python asíncrono*. El SDK trae un cliente asíncrono con los mismos métodos, que se usan
con `await`:

```python
import asyncio
import anthropic
from config import MODELO

client = anthropic.AsyncAnthropic()
limite = asyncio.Semaphore(3)                # como mucho 3 peticiones en vuelo

async def clasificar(texto):
    async with limite:
        respuesta = await client.messages.create(
            model=MODELO,
            max_tokens=10,
            system="Clasifica el mensaje. Responde solo: queja, consulta o elogio.",
            messages=[{"role": "user", "content": texto}],
        )
    return respuesta.content[0].text.strip()

async def main():
    textos = ["Mi pedido llegó roto", "¿Hacen envíos a Mérida?", "Excelente atención", "No me responden"]
    etiquetas = await asyncio.gather(*(clasificar(t) for t in textos))
    for texto, etiqueta in zip(textos, etiquetas):
        print(etiqueta, "<-", texto)

asyncio.run(main())
```

**Qué deberías ver.** Las etiquetas en el mismo orden que los textos (`gather` conserva el orden) y un tiempo total claramente menor que
la suma de las llamadas una a una. Mídelo con `time.perf_counter()` en las dos versiones.

**Errores frecuentes.**

- Quitar el semáforo y lanzar 200 peticiones a la vez: recibirás errores 429. Tu cuenta tiene límites de peticiones y de tokens por
  minuto; míralos en la consola.
- Olvidar `await` delante de `client.messages.create`: obtienes una corrutina sin ejecutar, no una respuesta.

### Comprueba que entendiste

**Pregunta:** tienes 10 000 descripciones de productos por traducir para la semana que viene y 15 mensajes de soporte por clasificar
ahora mismo. ¿Qué técnica usas en cada caso?

Respuesta: lotes para las descripciones (volumen grande, sin prisa, más barato) y cliente asíncrono con semáforo para los mensajes
(pocos, independientes y urgentes).

---

## 12. Mini-proyecto: un asistente de terminal

Junta las piezas en un solo programa, `asistente.py`. Requisitos:

1. **Conversación con historial** y un system prompt que tú elijas (un tutor, un asistente de una tienda inventada).
2. **Streaming**: la respuesta aparece mientras se genera.
3. **Una herramienta** útil para tu asistente (la hora, una calculadora, buscar en un diccionario de productos), con su bucle y un
   límite de vueltas.
4. **Errores controlados**: ningún fallo de la API muestra una traza al usuario. Los temporales se reintentan con espera exponencial; los
   definitivos dan un mensaje claro. Si una llamada falla, el historial no queda con dos mensajes `user` seguidos.
5. **Registro** de cada llamada en un archivo JSON Lines con tokens y costo.
6. **Resumen al salir**: al escribir `salir`, imprime el número de llamadas, los tokens de entrada y de salida y el costo total estimado.

Consejos: construye por capas y prueba cada una antes de pasar a la siguiente (primero el chat del paso 3, luego el registro, luego el
streaming, al final la herramienta). Para combinar streaming y herramientas, usa `get_final_message()` al acabar cada stream y revisa su
`stop_reason` igual que en el paso 6. Súbelo a GitHub con un README y sin la clave: es tu primera pieza de portafolio de IA.

---

## Resumen del capítulo

| Tema | Lo esencial |
|---|---|
| Proyecto | Entorno virtual, clave en `.env`, `.env` en `.gitignore`, tope de gasto en la consola |
| Respuesta | `content` es una lista de bloques; mira siempre `stop_reason` y `usage` |
| Conversación | El modelo no recuerda: guardas los dos roles y reenvías todo; la entrada crece en cada turno |
| `max_tokens` | Es un tope que corta, no una instrucción; `stop_reason == "max_tokens"` avisa del corte |
| Streaming | `text_stream` para mostrar; `get_final_message()` para no perder el uso |
| Herramientas | El modelo pide, tu código ejecuta y devuelve un `tool_result`; bucle con límite |
| Errores | Se reintentan 429, 5xx, red y timeout con espera exponencial; nunca 400, 401, 403 ni 404 |
| Costo | Una línea de log por llamada con tokens y costo; precios tomados de la página oficial |
| Caché | Prefijo largo, idéntico y reutilizado; se comprueba con `cache_read_input_tokens` |
| Lotes | Mucho volumen sin prisa, a menor precio |
| Asíncrono | `AsyncAnthropic` con `gather` y un semáforo para respetar los límites |

## Autoevaluación final

1. ¿Dónde vive tu clave de API y qué dos cosas impiden que acabe en GitHub o que alguien gaste sin control?
2. ¿Qué tres campos de la respuesta revisas siempre y para qué sirve cada uno?
3. En un chat, ¿por qué el quinto turno cuesta más que el primero aunque el mensaje sea igual de corto?
4. Clasifica como reintentable o no: 401, 429, 400, 503, timeout.
5. Activaste el prompt caching. ¿Cómo demuestras que está funcionando?
6. ¿Para qué sirve el semáforo en la versión asíncrona?

**Respuestas:** 1) En un archivo `.env` que se carga como variable de entorno; la protegen el `.gitignore` y el límite de gasto de la
consola. 2) `content` (los bloques de la respuesta), `stop_reason` (si terminó sola, se cortó o pide una herramienta) y `usage` (los
tokens que se cobran). 3) Porque se reenvía todo el historial como tokens de entrada. 4) No, sí, no, sí, sí. 5) Mirando que
`cache_read_input_tokens` sea mayor que cero a partir de la segunda llamada. 6) Para limitar cuántas peticiones están en curso a la vez
y no superar los límites de la cuenta.
