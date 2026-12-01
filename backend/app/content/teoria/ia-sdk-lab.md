# Laboratorio: tu primer proyecto con el SDK de un LLM

En *Cómo funcionan los LLMs por dentro* viste la forma de una llamada a la API. Aquí dejas de leer y la haces: vas a llamar a un modelo
**real** desde tu máquina, con tu propia clave, y a construir alrededor todo lo que un cliente espera de un trabajo profesional: manejo
de errores, control del gasto y una conversación que no se rompe.

Este laboratorio usa el **estándar OpenAI-compatible** (`openai` en Python con `base_url` configurable). El paquete `openai` es solo un
cliente HTTP open-source: **no te ata a OpenAI ni a Anthropic**. Con el mismo código puedes conectarte a **Google Gemini, Groq, OpenRouter,
DeepSeek u Ollama en local**, cambiando únicamente tres variables en tu archivo `.env`.

Cómo usar este capítulo:

- Es un **laboratorio**: cada sección es un paso con **qué hacer**, el **código**, **qué deberías ver** y los **errores frecuentes**.
  Hazlo en tu ordenador, en orden, y marca cada paso en la lista de verificación de la práctica.
- La plataforma no puede llamar a un modelo (los ejercicios corren en tu navegador, sin red). Por eso los ejercicios autocorregidos
  practican la **lógica que rodea** a la llamada (historial, costos, reintentos, streaming) con clientes simulados.
- **Lo que cambia con el tiempo no se memoriza, se consulta**: identificadores de modelos, precios, límites y parámetros nuevos. Cuando
  leas "confírmalo en la documentación oficial", hazlo: es un hábito del oficio.

---

## 1. Preparar el proyecto (multi-proveedor)

**Qué hacer.** Crea una carpeta, un entorno virtual e instala dos paquetes:

```powershell
mkdir sdk-lab; cd sdk-lab
python -m venv .venv
.venv\Scripts\Activate.ps1          # en macOS o Linux: source .venv/bin/activate
pip install openai python-dotenv
git init
```

Elige el proveedor que tengas disponible (todos tienen opción gratuita para practicar el laboratorio completo):

| Proveedor | `LLM_BASE_URL` | Ejemplo de `LLM_MODEL` | Nota |
|---|---|---|---|
| **Google Gemini (AI Studio)** | `https://generativelanguage.googleapis.com/v1beta/openai/` | `gemini-2.5-flash` | Capa gratuita sin tarjeta |
| **Groq** | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` | Muy rápido, capa gratuita |
| **OpenRouter** | `https://openrouter.ai/api/v1` | Cualquier modelo `:free` del catálogo | Un solo API key para decenas de modelos |
| **Ollama (local en tu PC)** | `http://localhost:11434/v1` | `llama3.2` (o `qwen2.5:7b`) | 100% gratis, sin internet (`LLM_API_KEY=ollama`) |

En la consola del proveedor elegido: crea una cuenta, **configura un límite de gasto mensual** si añadiste saldo y genera una clave de API.

Crea dos archivos. `.env` guarda tus tres variables (sin comillas ni espacios alrededor de `=`):

```env
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_API_KEY=tu_clave_aqui
LLM_MODEL=gemini-2.5-flash
```

Y `.gitignore` impide que git suba secretos o logs:

```
.env
.venv/
__pycache__/
*.jsonl
```

Crea `config.py`, que usarán todos los pasos. Así, si mañana cambias de Gemini a Groq o a Ollama, **no tocas ningún script**, solo `.env`:

```python
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAI

load_dotenv()                   # copia las variables de .env al entorno del proceso

BASE_URL = os.environ["LLM_BASE_URL"]
API_KEY = os.environ["LLM_API_KEY"]
MODELO = os.environ["LLM_MODEL"]


def crear_cliente(**kwargs):
    return OpenAI(api_key=API_KEY, base_url=BASE_URL, **kwargs)


def crear_cliente_async(**kwargs):
    return AsyncOpenAI(api_key=API_KEY, base_url=BASE_URL, **kwargs)
```

**Qué deberías ver.** `git status` muestra `.gitignore` y `config.py`, pero **no** `.env`.

**Errores frecuentes.**

- PowerShell se niega a activar el entorno: ejecuta `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` una vez.
- `ModuleNotFoundError: No module named 'openai'`: instalaste sin el entorno activado (el prompt debe empezar por `(.venv)`).
- `KeyError: 'LLM_API_KEY'`: `.env` está en otra carpeta o mal escrito.
- `.env` aparece en `git status`: revisa `.gitignore`. Si ya subiste una clave a un repositorio, **revócala** en la consola y crea otra:
  borrarla del historial no basta.

---

## 2. Primera llamada y anatomía de la respuesta

**Qué hacer.** Crea `paso2.py`:

```python
from config import MODELO, crear_cliente

client = crear_cliente()

respuesta = client.chat.completions.create(
    model=MODELO,
    max_tokens=300,
    messages=[{"role": "user", "content": "Explica qué es una API en dos frases."}],
)

print(respuesta)
```

Ejecútalo con `python paso2.py`. Imprimimos el objeto **entero** a propósito, para que lo veas por dentro.

**Qué deberías ver.** Un objeto `ChatCompletion` con varios campos. Localiza estos tres:

| Campo | Qué es | Para qué lo usas |
|---|---|---|
| `choices[0].message` | El mensaje generado (`content` y, si aplica, `tool_calls`) | El texto está en `respuesta.choices[0].message.content` |
| `choices[0].finish_reason` | Por qué dejó de generar | `"stop"` significa que terminó por sí mismo |
| `usage` | `prompt_tokens` y `completion_tokens` | Lo que consumes (y te cobran) en esta llamada |

Ahora cambia el `print` para mostrar solo `respuesta.choices[0].message.content` y una línea al final con `finish_reason`, `prompt_tokens`
y `completion_tokens`.

**Errores frecuentes.**

- `AuthenticationError` (401): clave inválida o sin cargar. Comprueba `.env` y que ejecutas desde la carpeta del proyecto.
- `NotFoundError` (404): `LLM_BASE_URL` o `LLM_MODEL` están mal escritos (verifica el nombre exacto del modelo en la doc del proveedor).
- Con Ollama local: `APIConnectionError` si el servicio de Ollama no está iniciado o no descargaste el modelo (`ollama pull llama3.2`).

### Comprueba que entendiste

**Pregunta:** ¿por qué `choices[0].message` puede traer `content=None` en una respuesta válida?

Respuesta: porque cuando el modelo decide pedir una **herramienta** (paso 6), devuelve la petición en `message.tool_calls` y a menudo deja
`message.content` vacío (`None`). Si tu código asume que `content` siempre es un `str`, fallará al añadir herramientas.

---

## 3. System prompt y conversación de varios turnos

Ya sabes que la API no tiene memoria. Ahora compruébalo tú.

**Qué hacer.** En `paso3.py`, haz **dos llamadas separadas**: en la primera envía "Me llamo" y tu nombre; en la segunda, con una lista
`messages` nueva, pregunta "¿Cómo me llamo?". Verás que no lo sabe. Después escribe el bucle de conversación:

```python
from config import MODELO, crear_cliente

client = crear_cliente()
SISTEMA = "Eres un tutor de Python paciente. Responde en español y en menos de 60 palabras."
historial = [{"role": "system", "content": SISTEMA}]

while True:
    entrada = input("tú> ").strip()
    if entrada == "salir":
        break
    if not entrada:
        continue
    historial.append({"role": "user", "content": entrada})
    respuesta = client.chat.completions.create(
        model=MODELO, max_tokens=300, messages=historial,
    )
    texto = respuesta.choices[0].message.content or ""
    historial.append({"role": "assistant", "content": texto})
    print("bot>", texto)
    if respuesta.usage:
        print("   [entrada:", respuesta.usage.prompt_tokens, "tokens]")
```

Las dos líneas con `historial.append` son toda la "memoria" del chat: guardas lo que dijo el usuario **y** lo que respondió el modelo,
y lo reenvías completo cada vez.

**Qué deberías ver.** El asistente recuerda tu nombre, respeta el tono del mensaje `system`, y `prompt_tokens` **sube en cada turno**
aunque escribas mensajes cortos: estás enviando otra vez todo lo anterior.

**Errores frecuentes.**

- Enviar un mensaje vacío (pulsar Enter sin escribir): algunos proveedores responden 400. Por eso validamos `if not entrada: continue`.
- Olvidar guardar la respuesta del asistente: el modelo solo ve tus preguntas y pierde el hilo.
- Al recortar historiales largos, borrar el primer mensaje `system`: conserva siempre `historial[0]` y recorta solo los turnos posteriores.

---

## 4. Parámetros: max_tokens y temperatura

**Qué hacer.** Dos experimentos sobre `paso2.py`.

**Experimento A.** Pide "Escribe un cuento de 300 palabras" con `max_tokens=40`. Verás el texto cortado a mitad de frase y
`finish_reason == "length"`. Dos lecciones: `max_tokens` es un **tope que corta**, no una instrucción que el modelo "intenta cumplir"
(la longitud se pide en el prompt), y tu código debe **mirar `finish_reason`** para no entregar como buena una respuesta truncada.

**Experimento B.** Añade `temperature=0.1` y luego `temperature=1.2` a la misma pregunta ("Inventa un nombre para una cafetería en Caracas")
y ejecútala 3 veces con cada valor. Compara cuánto varían las respuestas. (Nota: algunos modelos de razonamiento ignoran o rechazan
`temperature` con error 400; si te ocurre, lee el mensaje completo: es un ejemplo real de error que **no** se arregla reintentando.)

### Comprueba que entendiste

**Pregunta:** un cliente se queja de que su asistente a veces responde con frases a medias. ¿Qué revisas primero?

Respuesta: el `finish_reason` de esas respuestas. Si vale `"length"`, el tope `max_tokens` es demasiado bajo para lo que se le pide al
modelo: hay que subirlo o pedir respuestas más cortas en el system prompt, y registrar los casos truncados para detectarlos.

---

## 5. Streaming en la terminal

**Qué hacer.** En `paso5.py`, activa `stream=True` y pide el uso al final con `stream_options`:

```python
from config import MODELO, crear_cliente

client = crear_cliente()

stream = client.chat.completions.create(
    model=MODELO,
    max_tokens=600,
    messages=[{"role": "user", "content": "Explica qué es un entorno virtual de Python."}],
    stream=True,
    stream_options={"include_usage": True},
)

motivo = None
uso = None
for chunk in stream:
    if chunk.choices:
        delta = chunk.choices[0].delta
        if delta.content:
            print(delta.content, end="", flush=True)
        if chunk.choices[0].finish_reason:
            motivo = chunk.choices[0].finish_reason
    if chunk.usage:
        uso = chunk.usage

print()
print("finish_reason:", motivo, "| salida:", uso.completion_tokens if uso else "n/d")
```

**Qué deberías ver.** El texto aparece poco a poco. El tiempo total es parecido al modo normal; lo que cambia es que el usuario empieza
a leer casi de inmediato.

Por debajo, el servidor envía una secuencia de **eventos** (Server-Sent Events / chunks): fragmentos de texto, el motivo de parada y el
conteo de tokens al final. En la práctica ensamblarás una respuesta a partir de eventos simulados.

**Errores frecuentes.**

- No aparece nada hasta el final: falta `flush=True` (la terminal acumula el texto hasta ver un salto de línea).
- Cada fragmento en una línea distinta: falta `end=""`.
- Algún proveedor no admite `stream_options`: quita ese parámetro si devuelve 400 y prueba el streaming básico.

---

## 6. Una herramienta sencilla

La teoría completa de tool calling (validación, permisos, cuándo no usar un agente) llega en *Agentes, tool calling y MCP*. Aquí solo
vas a ver el mecanismo funcionar una vez, con una herramienta inofensiva.

**Qué hacer.** En `paso6.py`:

```python
from datetime import datetime
from config import MODELO, crear_cliente

client = crear_cliente()

HERRAMIENTAS = [{
    "type": "function",
    "function": {
        "name": "hora_actual",
        "description": "Devuelve la fecha y la hora actuales del ordenador del usuario. "
                       "Úsala cuando pregunten la hora, la fecha o el día de la semana.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}]


def hora_actual():
    return datetime.now().strftime("%A %d/%m/%Y %H:%M")


mensajes = [{"role": "user", "content": "¿Qué hora es? ¿Falta mucho para medianoche?"}]

for _ in range(5):                                  # límite de vueltas
    respuesta = client.chat.completions.create(
        model=MODELO, max_tokens=500, tools=HERRAMIENTAS, messages=mensajes,
    )
    eleccion = respuesta.choices[0]
    print("finish_reason:", eleccion.finish_reason)
    if eleccion.finish_reason != "tool_calls":
        print(eleccion.message.content)
        break
    mensajes.append(eleccion.message)               # guardamos la petición del modelo
    for llamada in eleccion.message.tool_calls:
        if llamada.function.name == "hora_actual":
            mensajes.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": hora_actual(),
            })
```

**Qué deberías ver.** Dos vueltas: la primera con `finish_reason: tool_calls` (el modelo **pide** la herramienta; no la ejecuta) y la
segunda con `stop` y una respuesta que usa la hora real de tu máquina, un dato que el modelo no podía conocer. Hubo **dos llamadas** y la
segunda reenvió todo: por eso el bucle lleva un límite.

**Errores frecuentes.**

- Error 400 que menciona `tool_call_id` o `role: tool`: no añadiste al historial `eleccion.message` (el mensaje del asistente con la
  petición) o el `tool_call_id` no coincide con `llamada.id`.
- El modelo responde "no puedo saber la hora" sin pedir la herramienta: la descripción es vaga o el modelo elegido no soporta tool calling
  (en Gemini Flash, Groq Llama 3.3 y Qwen 2.5 funciona muy bien).

---

## 7. Errores reales, reintentos y espera exponencial

La regla que ordena todo: **solo se reintenta lo que puede salir bien la próxima vez**.

| Situación | Excepción del SDK | ¿Reintentar? |
|---|---|---|
| Clave inválida o ausente (401) | `AuthenticationError` | No: arregla la clave |
| Sin permiso (403), modelo inexistente (404) | `PermissionDeniedError`, `NotFoundError` | No |
| Petición mal formada (400) | `BadRequestError` | No: arregla el código |
| Demasiadas peticiones (429) | `RateLimitError` | Sí, esperando |
| Error o sobrecarga del servidor (5xx) | `APIStatusError` con `status_code >= 500` | Sí, esperando |
| Sin conexión o tiempo agotado | `APIConnectionError`, `APITimeoutError` | Sí, esperando |

**Espera exponencial** (*exponential backoff*): la espera se duplica en cada intento (1 s, 2 s, 4 s, 8 s...), con un tope y un número
máximo de intentos. Si reintentas de inmediato y sin pausa, empeoras la saturación que causó el error. Se suele añadir un poco de azar
(*jitter*) para que muchos clientes no reintenten todos en el mismo instante.

El SDK **ya hace esto por ti**: el cliente reintenta automáticamente los errores temporales (429, 5xx, red/timeout) y admite dos ajustes:

```python
client = crear_cliente(max_retries=4, timeout=30.0)    # timeout en segundos
```

Cuando los reintentos se agotan, la excepción llega a tu código, y ahí decides tú:

```python
import openai

try:
    respuesta = client.chat.completions.create(model=MODELO, max_tokens=300, messages=historial)
except openai.AuthenticationError:
    print("La clave de API no es válida. Revisa tu archivo .env.")
    raise
except openai.RateLimitError:
    print("Hay demasiadas peticiones ahora mismo. Inténtalo en un minuto.")
except openai.APIConnectionError:
    print("No hay conexión con el proveedor.")
except openai.APIStatusError as error:
    print("Error de la API:", error.status_code)
```

El orden importa: Python entra en el **primer** `except` que encaje, así que las excepciones específicas van antes que la general
`APIStatusError`.

**Qué hacer.** Provoca tres errores y lee cada mensaje completo: (1) cambia `LLM_API_KEY` por un texto cualquiera en `.env` (si usas un
proveedor remoto); (2) crea el cliente con `timeout=0.01`; (3) usa un `LLM_MODEL` inventado. Después restaura todo.

**Qué deberías ver.** Tres excepciones distintas. Con el timeout diminuto notarás que el programa tarda más de lo esperado en fallar: el
SDK reintentó antes de rendirse. Pon `max_retries=0` y compáralo.

### Comprueba que entendiste

**Pregunta:** tu bucle reintenta cualquier excepción cinco veces. ¿Qué pasa si la clave de API está revocada?

Respuesta: haces cinco peticiones inútiles, esperando entre ellas, antes de mostrar el error. El usuario espera para nada y el
diagnóstico se retrasa. Un 401 no se arregla solo: debe fallar a la primera con un mensaje claro.

---

## 8. Registrar tokens y costo de cada llamada

Lo que no se mide no se controla. Tu proyecto debe dejar, por cada llamada, una línea en un archivo de log.

**Qué hacer.** Crea `registro.py` con una tabla de precios **de ejemplo** (sustitúyela por los precios reales del proveedor que elijas, o
`0.0` si usas capa gratuita/Ollama) y una función que escriba una línea JSON por llamada (formato JSON Lines):

```python
import json
from datetime import datetime

# Precios DE EJEMPLO en USD por millón de tokens. Sustitúyelos por los reales de tu modelo.
PRECIO_ENTRADA = 0.30
PRECIO_SALIDA = 2.50


def registrar(respuesta, ruta="llamadas.jsonl"):
    uso = respuesta.usage
    entrada = uso.prompt_tokens if uso else 0
    salida = uso.completion_tokens if uso else 0
    costo = (entrada * PRECIO_ENTRADA + salida * PRECIO_SALIDA) / 1_000_000
    fila = {
        "momento": datetime.now().isoformat(timespec="seconds"),
        "modelo": respuesta.model,
        "entrada": entrada,
        "salida": salida,
        "parada": respuesta.choices[0].finish_reason,
        "costo_usd": round(costo, 6),
    }
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(fila) + "\n")
    return costo
```

Llama a `registrar(respuesta)` después de cada llamada del chat del paso 3.

**Qué deberías ver.** Un archivo `llamadas.jsonl` que crece una línea por turno, con `entrada` cada vez mayor. Ya lo excluimos en
`.gitignore` (`*.jsonl`): los logs no se suben.

**Errores frecuentes.** Registrar solo las llamadas que salen bien (las que fallan también interesan: anota el tipo de error) y guardar
en el log el texto completo de las conversaciones de los usuarios sin haberlo pensado: son datos personales.

---

## 9. Prompt caching

**Qué es.** Si muchas llamadas empiezan con el **mismo prefijo largo** (un system prompt extenso, un manual, un catálogo), el proveedor
puede guardar ese prefijo ya procesado y, en las llamadas siguientes, cobrarte su lectura a un precio muy inferior al de la entrada
normal (habitualmente entre un 50% y un 90% más barato).

**Cuándo ahorra.** Cuando el prefijo es largo (muchos proveedores exigen un mínimo de 1 024 o 2 048 tokens), **idéntico carácter por
carácter** y se reutiliza varias veces antes de que la caché caduque. No ahorra si el prefijo es corto, si cambia en cada llamada o si
solo lo usas una vez.

**Cómo funciona en distintos proveedores:**

- **Automático por prefijo** (Gemini implícito, DeepSeek, Groq en modelos soportados, OpenAI): basta con poner el texto fijo largo al
  principio de `messages` (en `system` o en el primer bloque) y dejar todo lo variable al final.
- **Explícito** (Anthropic, OpenRouter hacia Claude, Context Caching de Gemini): marcas explícitamente el bloque estable.

**Qué hacer.** Envía **dos veces seguidas** una llamada con un `system` largo de verdad (varias páginas de texto fijo) y una pregunta
corta en `user`, e imprime `respuesta.usage`:

```python
for intento in (1, 2):
    respuesta = client.chat.completions.create(
        model=MODELO,
        max_tokens=200,
        messages=[
            {"role": "system", "content": MANUAL_LARGO},    # texto fijo largo (> 2000 tokens)
            {"role": "user", "content": "¿Cuál es la política de devoluciones?"},
        ],
    )
    print(f"Intento {intento}:", respuesta.usage)
```

**Qué deberías ver.** En proveedores con caché habilitada, en la segunda llamada verás `cached_tokens > 0` dentro de
`usage.prompt_tokens_details` (o `cache_read_input_tokens > 0` en APIs que usan ese nombre). Esa es la comprobación universal: **si los
tokens leídos de caché valen 0, no hay ahorro**, diga lo que diga tu código.

**Errores frecuentes.**

- El contador de caché vale 0 en ambas llamadas: el texto no alcanza el mínimo de tokens o el proveedor/modelo en capa gratuita no expone
  caché en ese endpoint.
- Nunca se lee de caché aunque el texto es largo: pusiste algo variable al principio (como la fecha con segundos o el ID del usuario).
  Lo variable va **siempre después** del bloque estable.

---

## 10. Procesamiento por lotes

No todo es un chat. Clasificar 5 000 reseñas o resumir 800 documentos no necesita respuesta inmediata. Para eso existe la **API de
lotes** (*Batch API*, disponible en Gemini, Groq, OpenAI, Anthropic, Together, etc.): envías muchas peticiones juntas en un archivo JSONL,
cada una con un identificador tuyo; el proveedor las procesa en segundo plano; consultas el estado del lote hasta que termina y descargas
los resultados, que emparejas con tus datos por ese identificador. A cambio de esperar, el precio suele reducirse a la mitad.

| Conviene | No conviene |
|---|---|
| Trabajo masivo que puede esperar horas | Un usuario esperando la respuesta |
| Procesos nocturnos, evaluaciones, migraciones | Pasos que dependen del resultado anterior (un agente) |

No vas a ejecutar un lote en este laboratorio: basta con que sepas **reconocer cuándo proponerlo**.

---

## 11. Cliente asíncrono: varias peticiones a la vez

Cuando el resultado sí se necesita pronto pero hay muchas entradas **independientes** (veinte correos por clasificar), lanzas las
llamadas en paralelo con lo que aprendiste en *Python asíncrono*. `AsyncOpenAI` trae exactamente los mismos métodos, pero con `await`:

```python
import asyncio
from config import MODELO, crear_cliente_async

client = crear_cliente_async()
limite = asyncio.Semaphore(3)                # como mucho 3 peticiones en vuelo


async def clasificar(texto):
    async with limite:
        respuesta = await client.chat.completions.create(
            model=MODELO,
            max_tokens=10,
            messages=[
                {"role": "system", "content": "Clasifica el mensaje. Responde solo: queja, consulta o elogio."},
                {"role": "user", "content": texto},
            ],
        )
    return (respuesta.choices[0].message.content or "").strip()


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

- Quitar el semáforo y lanzar 200 peticiones a la vez: recibirás errores 429 (sobre todo en capas gratuitas de Gemini o Groq).
- Olvidar `await` delante de `client.chat.completions.create`: obtienes una corrutina sin ejecutar, no una respuesta.

### Comprueba que entendiste

**Pregunta:** tienes 10 000 descripciones de productos por traducir para la semana que viene y 15 mensajes de soporte por clasificar
ahora mismo. ¿Qué técnica usas en cada caso?

Respuesta: lotes (*Batch API*) para las descripciones (volumen grande, sin prisa, más barato) y cliente asíncrono con semáforo para los
mensajes (pocos, independientes y urgentes).

---

## 12. Mini-proyecto: un asistente de terminal multi-proveedor

Junta las piezas en un solo programa, `asistente.py`. Requisitos:

1. **Multi-proveedor por `.env`:** funciona con Gemini, Groq, OpenRouter u Ollama sin cambiar una sola línea de código.
2. **Conversación con historial** y un system prompt que tú elijas (un tutor, un asistente técnico o de una tienda inventada).
3. **Streaming**: la respuesta aparece mientras se genera.
4. **Una herramienta** útil para tu asistente (la hora, una calculadora, buscar en un diccionario de productos), con su bucle y un
   límite de vueltas.
5. **Errores controlados**: ningún fallo de la API muestra una traza al usuario. Los temporales se reintentan con espera exponencial; los
   definitivos dan un mensaje claro. Si una llamada falla, el historial no queda con dos mensajes `user` seguidos.
6. **Registro** de cada llamada en un archivo JSON Lines con tokens y costo.
7. **Resumen al salir**: al escribir `salir`, imprime el número de llamadas, los tokens de entrada y de salida y el costo total estimado.

Consejos: construye por capas y prueba cada una antes de pasar a la siguiente (primero el chat del paso 3, luego el registro, luego el
streaming, al final la herramienta). Súbelo a GitHub con un README que explique cómo configurar `.env` para cualquier proveedor (sin subir
tu clave): es tu primera pieza de portafolio de IA.

---

## Resumen del capítulo

| Tema | Lo esencial |
|---|---|
| Proyecto | Entorno virtual, `openai` + `python-dotenv`, `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` en `.env`, `.env` en `.gitignore` |
| Respuesta | Revisa siempre `choices[0].message`, `choices[0].finish_reason` y `usage` |
| Conversación | El modelo no recuerda: guardas los dos roles y reenvías todo; `prompt_tokens` crece en cada turno |
| `max_tokens` | Es un tope que corta, no una instrucción; `finish_reason == "length"` avisa del corte |
| Streaming | `stream=True` + `stream_options={"include_usage": True}` para no perder el uso |
| Herramientas | El modelo pide (`finish_reason == "tool_calls"`), tu código ejecuta y devuelve `role: "tool"`; bucle con límite |
| Errores | Se reintentan 429, 5xx, red y timeout con espera exponencial; nunca 400, 401, 403 ni 404 |
| Costo | Una línea de log por llamada en JSONL con tokens y costo |
| Caché | Prefijo largo, idéntico y reutilizado; se comprueba con `cached_tokens` / `cache_read_input_tokens` |
| Lotes | Mucho volumen sin prisa, a menor precio |
| Asíncrono | `AsyncOpenAI` con `gather` y un semáforo para respetar los límites |

## Autoevaluación final

1. ¿Por qué conviene configurar `LLM_BASE_URL`, `LLM_API_KEY` y `LLM_MODEL` en `.env` en vez de escribirlos en el código?
2. ¿Qué tres campos de la respuesta revisas siempre y para qué sirve cada uno?
3. En un chat, ¿por qué el quinto turno cuesta más que el primero aunque el mensaje sea igual de corto?
4. Clasifica como reintentable o no: 401, 429, 400, 503, timeout.
5. Activaste el prompt caching. ¿Cómo demuestras que está funcionando?
6. ¿Para qué sirve el semáforo en la versión asíncrona?

**Respuestas:** 1) Para no subir secretos a GitHub y poder cambiar de proveedor (Gemini, Groq, OpenRouter, Ollama) sin tocar el código.
2) `choices[0].message` (texto o peticiones de herramientas), `choices[0].finish_reason` (si terminó sola, se cortó o pide herramienta) y
`usage` (los tokens que se consumen). 3) Porque se reenvía todo el historial como tokens de entrada. 4) No, sí, no, sí, sí. 5) Mirando que
`cached_tokens` (o `cache_read_input_tokens`) sea mayor que cero a partir de la segunda llamada. 6) Para limitar cuántas peticiones están
en curso a la vez y no superar los límites del proveedor.
