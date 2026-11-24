# Prompt Engineering sistemático y Structured Outputs

En un chat personal, un prompt es una conversación improvisada. En un sistema de producción, un **prompt es código**: recibe entradas variables, forma parte de un flujo determinista y debe devolver datos que el resto de tu aplicación pueda parsear, validar y guardar sin romperse. La diferencia entre una demo y un producto casi nunca está en el modelo, sino en cómo se le pide lo que se le pide.

Este capítulo enseña a diseñar prompts reproducibles, exigir **salidas estructuradas** con JSON Schema y Pydantic, corregir errores de formato automáticamente, decidir cuándo conviene un **modelo de razonamiento**, enrutar peticiones entre modelos según dificultad y costo, y versionar los prompts como el código que son.

---

## 1. Anatomía de un prompt de producción

Un prompt robusto separa claramente **roles**, **reglas**, **datos de entrada** y **formato de salida**. Mezclar todo en un solo párrafo provoca ambigüedad y abre la puerta a *prompt injection* (que el texto del usuario se interprete como una orden tuya).

```text
[SYSTEM]  Rol, objetivo exacto, reglas de negocio, qué hacer si falta información y esquema de salida.
[FEW-SHOT] 2–4 ejemplos cortos (entrada → salida esperada), incluyendo un caso borde o rechazo.
[USER]    Solo los datos del usuario, envueltos en delimitadores explícitos (<documento>...</documento>).
```

Las cinco piezas que de verdad mueven la aguja:

1. **El papel y el objetivo.** Di quién es el modelo y qué debe lograr, en una frase concreta: "Eres un asistente que extrae datos de facturas para contabilidad; tu única salida es el JSON del esquema". Un papel vago ("eres un asistente útil") no cambia nada; un objetivo medible sí.
2. **Delimitadores explícitos.** Envuelve cualquier texto que no controlas (mensajes de usuarios, PDFs, páginas web) en etiquetas XML (`<ticket>...</ticket>`) o bloques triples. Así el modelo distingue qué es una instrucción tuya y qué es un dato. Es también tu primera defensa contra instrucciones escondidas dentro del contenido.
3. **Ejemplos (*few-shot*) dirigidos.** Muestra 2–4 pares entrada/salida **reales**, no inventados, incluyendo un caso ambiguo y, si aplica, uno de rechazo ("no hay datos suficientes"). Los ejemplos enseñan el criterio mejor que cualquier adjetivo: si quieres un tono, un formato o una decisión difícil, enséñala.
4. **Pedir el razonamiento antes de la respuesta** cuando la tarea lo justifique. Obligar al modelo a escribir primero la evidencia ("qué campos vi y dónde") y **después** la etiqueta final mejora la precisión, porque no decide en el aire. En un JSON, eso suele ser un campo `razonamiento` o `motivo` antes del veredicto.
5. **Decir qué hacer si falta información.** Siempre. Un campo obligatorio sin salida de escape empuja al modelo a inventar un valor plausible cuando el dato no está en el texto. Instruye explícitamente una salida de escape (`null`, `"insuficiente"`, `"estado": "rechazado"`) y una regla de cuándo usarla.

| Técnica | Qué hace | Cuándo usarla |
|---|---|---|
| **Delimitadores explícitos** | Envuelve texto no confiable en etiquetas o bloques triples. | Siempre que insertes texto de usuarios, PDFs o webs. |
| **Few-shot dirigido** | Muestra 2–4 pares entrada/salida reales, incluyendo casos ambiguos. | Clasificación, extracción, tono específico o formatos estrictos. |
| **Descomposición (chaining)** | Divide una tarea compleja en 2–3 llamadas pequeñas con salidas intermedias verificables. | Cuando un solo prompt intenta analizar, clasificar y redactar a la vez y falla. |
| **Salida de escape explícita** | Instruye qué devolver cuando no hay datos suficientes. | Siempre, para evitar que el modelo invente campos obligatorios. |
| **Temperatura baja (0–0.2)** | Reduce la aleatoriedad en la elección del siguiente token. | Extracción, clasificación, routing, JSON y código. |

> **Regla práctica:** si un prompt pasa de una página llena de parches ("NO hagas X", "NUNCA olvides Y"), suele ser señal de que debes **dividir la tarea en dos pasos** o usar **salidas estructuradas** en lugar de seguir añadiendo adjetivos.

---

## 2. Errores típicos de prompts: antes y después

Casi todos los prompts que fallan lo hacen por uno de estos cuatro motivos. Verlos con un "antes y después" es la forma más rápida de reconocerlos en tu propio código.

**1. Instrucción vaga.** El modelo no adivina lo que no dijiste.

```text
ANTES:  Resume esto.
DESPUÉS: Resume el documento en 3 viñetas de una frase. Cada viñeta cubre una decisión tomada.
         No incluyas opiniones. Si el documento no tiene decisiones, responde "sin decisiones".
```

**2. Ejemplo que sesga.** Un ejemplo mal elegido enseña el sesgo que querías evitar.

```text
ANTES:  Clasifica como URGENTE o NORMAL.
        Ejemplo: "el servidor se cayó" -> URGENTE
DESPUÉS: Clasifica como URGENTE o NORMAL. Considera URGENTE solo si hay pérdida de datos,
         caída de servicio o riesgo legal; lo demás es NORMAL.
        Ejemplos: "el servidor se cayó" -> URGENTE
                  "¿cómo cambio mi contraseña?" -> NORMAL
```

El primer ejemplo, solo, hace que todo lo relacionado con el servidor parezca urgente. El segundo define el criterio y lo ancla con un contraejemplo.

**3. Pedir un formato que el modelo no puede cumplir.** Si pides algo contradictorio o imposible, el modelo improvisa.

```text
ANTES:  Devuelve un JSON con todos los datos y un párrafo de explicación dentro del mismo JSON,
        sin usar texto fuera del JSON.
DESPUÉS: Devuelve SOLO este objeto JSON: {"campos": {...}, "motivo": "..."}. El campo "motivo"
         es texto libre de una frase. No escribas nada fuera del objeto.
```

**4. Mezclar varias tareas en un prompt.** Extraer, clasificar y redactar a la vez aumenta los fallos y hace imposible saber cuál falló. Sepáralas en llamadas encadenadas: primero extrae a JSON, luego clasifica sobre ese JSON, luego redacta. Cada paso se puede validar por separado.

---

## 3. Salidas estructuradas (*Structured Outputs*) a fondo

Pedir "responde solo en JSON, sin markdown" funciona el 90 % de las veces... y el otro 10 % tu servidor explota con `json.JSONDecodeError` porque el modelo escribió `Aquí tienes el JSON: ```json ...`.

En producción existen dos mecanismos complementarios:

1. **Decodificación restringida (*Constrained Decoding* / Structured Outputs nativos):** la API del modelo recibe un **JSON Schema** y, en cada token generado, enmascara los tokens que violarían la gramática del esquema. Garantiza **sintaxis 100 % válida** conforme al esquema.
2. **Validación semántica en tu código (Pydantic):** el JSON Schema garantiza que `precio` es un número, pero no que sea mayor que cero o que `fecha_fin >= fecha_inicio`. Eso lo valida tu modelo Pydantic en Python.

### Definir esquemas con Pydantic

```python
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class ExtraccionFactura(BaseModel):
    proveedor: str = Field(description="Nombre legal del emisor, tal como aparece en el documento")
    moneda: Literal["USD", "EUR", "VES"] = Field(description="Código ISO de la moneda")
    subtotal: float = Field(ge=0)
    impuesto: float = Field(ge=0)
    total: float = Field(ge=0)
    confianza: Literal["alta", "media", "baja"]
    motivo_duda: str | None = Field(
        default=None,
        description="Si confianza no es alta, explica qué dato faltaba o era ilegible",
    )

    @model_validator(mode="after")
    def comprobar_suma(self):
        if abs((self.subtotal + self.impuesto) - self.total) > 0.02:
            raise ValueError("subtotal + impuesto no coincide con total")
        return self
```

Detalles clave de ingeniería:

- Los `description` en `Field(...)` viajan dentro del JSON Schema y actúan como **micro-prompts** para cada campo. Un buen `description` es la mitad del trabajo de extracción.
- **Campos opcionales con salida de escape.** `motivo_duda` es opcional (`default=None`). Un campo obligatorio que no existe en la entrada empuja al modelo a alucinar; hacerlo opcional, con instrucción de cuándo rellenarlo, evita esa presión.
- **`Literal[...]`** acota los valores posibles. Es la forma más barata de impedir categorías inventadas.
- Incluir un campo `motivo` o `razonamiento` **antes** de la decisión final mejora la precisión, porque obliga al modelo a verbalizar la evidencia antes de emitir la etiqueta.

### Esquemas anidados

Los esquemas reales no son planos: una factura tiene **líneas**, y cada línea tiene producto, cantidad y precio. Los esquemas anidados se expresan con un modelo dentro de otro:

```python
class Linea(BaseModel):
    producto: str
    cantidad: int = Field(ge=1)
    precio_unitario: float = Field(ge=0)


class FacturaConLineas(BaseModel):
    proveedor: str
    lineas: list[Linea] = Field(description="Una entrada por producto facturado")
    total: float = Field(ge=0)
```

La decodificación restringida respeta la anidación: garantiza que cada elemento de `lineas` cumple `Linea`. Pero **no** garantiza que la suma de las líneas coincida con `total`; eso es regla de negocio y va en la sección 5.

### Comprueba que entendiste

Tienes un esquema con `moneda: Literal["USD", "EUR", "VES"]` y usas Structured Outputs con decodificación restringida. ¿Puede el modelo devolver `"moneda": "BTC"`? ¿Y `"moneda": "USD"` con un `total` que no cuadra?

**Respuesta:** No puede devolver `"BTC"`: el `Literal` forma parte del esquema y la decodificación restringida enmascara cualquier token fuera de esa lista. Sí puede devolver `"USD"` con un `total` descuadrado: la estructura y los tipos son correctos, pero la relación matemática entre campos no está en el JSON Schema. Esa comprobación va en tu código (Pydantic o validación aparte).

---

## 4. Parsing defensivo y bucle de autoreparación

Incluso con Structured Outputs, un modelo puede fallar una **regla de negocio** o devolver texto rodeado de bloques de código si usas un proveedor open-weight sin decodificación restringida. El patrón estándar es **extraer → validar → reintentar con el error exacto**, con un límite estricto de intentos (típicamente 2–3).

La idea, en pseudocódigo:

```text
mensajes = [instrucción]
repetir hasta max_intentos:
    texto = modelo(mensajes)
    intentar:
        dato = parsear(texto)          # lanza error si el formato es inválido
        validar_reglas_de_negocio(dato) # lanza error si incumple una regla
        devolver dato
    si falla:
        mensajes += [respuesta_fallida, "Tu salida fue inválida: <error>. Corrige y responde de nuevo."]
devolver error controlado
```

Tres decisiones de diseño importan:

- **Devuelve el error al modelo, no repitas a ciegas.** Añade la respuesta fallida y el mensaje exacto del validador como turno siguiente. El modelo corrige el error concreto en lugar de regenerar lo mismo. "El campo `total` no coincide con `subtotal + impuesto`" es infinitamente más útil que reintentar el mismo prompt.
- **Límite estricto de intentos.** Sin tope, un modelo que no acierta se queda en bucle quemando tokens. Dos o tres intentos; después, un error controlado o escalar a un modelo más capaz.
- **Separa *parsear* de *validar*.** `parsear` comprueba el formato (¿es JSON? ¿está el campo?); `validar` comprueba el significado (¿cuadran los números?). Son errores distintos y el feedback al modelo debe serlo también.

---

## 5. Validación semántica con reglas de negocio

Que el JSON valide **no significa que los datos sean correctos**. El esquema dice que `precio` es un número; no dice que sea positivo, que la moneda sea una de las permitidas en tu país o que `fecha_fin >= fecha_inicio`. Esas son **reglas de negocio**, y viven en tu código.

Dos lugares donde ponerlas:

- **En el modelo Pydantic**, con `@model_validator(mode="after")` (como en la sección 3). Ventaja: si usas el esquema también para Structured Outputs, la regla está en un solo sitio.
- **En una función de validación aparte**, cuando la regla depende de datos externos (por ejemplo, comprobar que el `cliente_id` existe en tu base). El esquema no puede mirar tu base de datos.

Reglas que aparecen una y otra vez: sumas que deben cuadrar (`subtotal + impuesto == total`), fechas coherentes, importes dentro de un rango razonable, códigos que deben existir en un catálogo, y textos que no pueden venir vacíos tras `strip()`. Valida siempre; un dato semánticamente imposible que pasa a tu base de datos es más caro de arreglar que un error en la frontera.

---

## 6. Modelos de razonamiento

Algunos modelos actuales están entrenados para **"pensar" antes de responder**: generan una cadena interna de pasos (a veces oculta al usuario) y luego dan la respuesta final. Se llaman **modelos de razonamiento**. No son "más listos" en todo: son más lentos y más caros porque producen muchos más tokens, pero destacan en tareas de varios pasos.

**Cuándo ayudan.**

- Problemas de **varios pasos** encadenados, donde un error en el paso 1 arruina el 5.
- **Matemáticas** y cálculos con precisión.
- **Código** no trivial: depurar, diseñar una solución, razonar sobre un algoritmo.
- **Decisiones con reglas**: aplicar una política con excepciones, comparar requisitos, elegir entre alternativas con criterios.

**Cuándo no ayudan.**

- Tareas simples donde la respuesta es directa: clasificar un mensaje, extraer un campo, responder una FAQ. Aquí el razonamiento solo añade **latencia y costo** sin mejorar la calidad.
- Cuando necesitas la mínima latencia (un chatbot en vivo): el "pensar" se nota como una espera larga hasta el primer token útil.

**El presupuesto de razonamiento.** Muchos proveedores permiten controlar cuánto "piensa" el modelo: un **presupuesto** (en tokens o en un nivel de esfuerzo). Más presupuesto significa más pasos internos, más tokens facturados y más latencia; a veces mejora la precisión y, pasado cierto punto, deja de hacerlo. La decisión correcta es por tarea: gasta razonamiento donde los errores cuestan dinero, no en el 80 % del tráfico que es simple.

**No le pidas su cadena de pensamiento interna.** En un modelo que ya razona, pedirle que "muestre sus pasos" suele ser contraproducente: puede alterar o empeorar el proceso interno, o duplicar lo que ya hace. Si necesitas explicabilidad, pide un **resumen del motivo** (un campo `motivo`), no el volcado del razonamiento interno. En modelos que **no** razonan por su cuenta, sí conviene pedir "razona paso a paso antes de responder", pero como texto de la respuesta, no como algo oculto.

### Comprueba que entendiste

Tu clasificador de correos de soporte tarda 200 ms y acierta el 97 % con un modelo pequeño. El equipo propone cambiarlo por un modelo de razonamiento. ¿Qué les dices?

**Respuesta:** que no, salvo que las mediciones digan lo contrario. Clasificar un correo es una tarea de un paso: un modelo de razonamiento añadiría latencia y costo sin mejorar un 97 % que probablemente ya está en el techo. El razonamiento se reserva para el tráfico difícil (los correos ambiguos), no para todo. La decisión se toma midiendo con el conjunto de evaluación, no por intuición.

---

## 7. Model routing: elegir el modelo más barato que resuelva

No tiene sentido usar el modelo más caro para clasificar si un mensaje dice "gracias" ni usar un modelo diminuto para auditar un contrato legal. **Model routing** consiste en elegir el modelo por tipo de tarea y **subir de nivel solo cuando el barato falla**.

```text
Entrada del usuario
   │
   ▼
[Clasificador rápido / reglas / modelo pequeño]
   ├── Tarea simple (FAQ, extracción directa, routing) ──▶ Modelo rápido y barato
   ├── Tarea media (RAG estándar, redacción, resumen)  ──▶ Modelo intermedio
   └── Tarea compleja (razonamiento, código difícil)   ──▶ Modelo frontera / razonamiento
```

Dos reglas prácticas:

- **Empieza por el modelo más barato que pase las evaluaciones** para esa tarea. Si el barato acierta el 98 %, el caro no aporta nada.
- **Combina routing con fallback:** si el modelo barato falla la validación Pydantic dos veces, reintenta una vez con el modelo superior. Así pagas el modelo caro solo en el pequeño porcentaje de casos que lo necesitan.

El routing también decide sobre el razonamiento (sección 6): la misma tarea puede ir a un modelo normal con presupuesto de razonamiento bajo, o a uno de razonamiento alto, según la dificultad estimada.

---

## 8. Versionado y gestión de prompts

Un prompt en producción cambia con frecuencia. Si lo tienes incrustado como un string suelto sin control, no sabrás qué versión causó una caída de calidad:

- **Trata los prompts como código versionado:** guárdalos en archivos dedicados (`prompts/extractor_v2.txt` o plantillas con `version: "2.1"`) bajo Git. Los que son texto estable van fuera del código Python; así los revisas y diffeas como cualquier archivo.
- **Registra la versión del prompt en cada traza/log** junto con el `model_id` y la temperatura. Cuando la calidad baje, querrás saber qué cambió.
- **Cambia una sola cosa a la vez** y mide el impacto sobre un **conjunto fijo de ejemplos**. Un cambio que "parece mejor" puede empeorar diez casos que no volviste a mirar. El conjunto de evaluación, cómo comparar versiones y cómo detectar regresiones está en `ia-evals-seguridad`.
- **Prueba los cambios en el conjunto de evaluación antes de desplegar**, igual que ejecutarías las pruebas unitarias. Si el prompt es código, sus pruebas también.

---

## 9. Errores típicos

- **Instrucciones vagas** y confiar en que el modelo adivine.
- **Meter datos del usuario sin delimitadores**, y que una frase del documento se lea como una orden.
- **Un ejemplo que sesga** la clasificación hacia donde no querías.
- **Pedir un formato imposible** o contradictorio.
- **Mezclar tres tareas** en un prompt y no saber cuál falló.
- **Campos obligatorios sin salida de escape**, que fuerzan alucinaciones.
- **Confundir JSON válido con datos correctos** y saltarse las reglas de negocio.
- **Reintentar el mismo prompt** en vez de devolverle al modelo el error exacto.
- **Usar un modelo de razonamiento para todo**, pagando latencia y costo en tareas triviales.
- **Pedir la cadena de pensamiento interna** a un modelo que ya razona.
- **Usar el modelo más caro siempre** en lugar de enrutar por dificultad.
- **Prompts incrustados y sin versión**, imposibles de comparar.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Anatomía | Papel y objetivo, delimitadores, few-shot, razonamiento antes de la respuesta, salida de escape |
| Errores de prompt | Instrucción vaga, ejemplo sesgado, formato imposible, tareas mezcladas |
| Structured Outputs | JSON Schema + decodificación restringida (sintaxis) y Pydantic (semántica) |
| Anidación | Modelos dentro de modelos; la estructura se garantiza, las relaciones no |
| Autoreparación | Devolver el error exacto al modelo, con límite de intentos |
| Validación semántica | Reglas de negocio (sumas, fechas, rangos) que el esquema no cubre |
| Razonamiento | Útil en varios pasos, matemáticas y código; inútil y caro en lo simple; no pedir su cadena interna |
| Routing | Modelo más barato que resuelva; subir de nivel solo si falla |
| Versionado | Prompts fuera del código, versión en cada traza, un cambio a la vez sobre el conjunto de evals |

## Autoevaluación final

1. Nombra las cinco piezas de un prompt de producción.
2. ¿Por qué un campo obligatorio sin salida de escape provoca alucinaciones?
3. Da un ejemplo de regla de negocio que un JSON Schema no puede comprobar.
4. En el bucle de autoreparación, ¿qué se le añade al modelo entre un intento y el siguiente?
5. Menciona dos tareas donde un modelo de razonamiento ayuda y una donde solo estorba.
6. ¿Por qué no conviene pedirle a un modelo que ya razona que muestre su cadena de pensamiento interna?
7. ¿Cuál es la regla del *model routing* respecto al costo?
8. ¿Por qué los prompts deben vivir fuera del código y con versión?

**Respuestas:** 1) Papel y objetivo, delimitadores para los datos, ejemplos few-shot, petición de razonamiento cuando ayude, y qué hacer si falta información (salida de escape). 2) Porque el modelo no puede devolver "no está" y, para cumplir el esquema, inventa un valor plausible. 3) Por ejemplo, que `subtotal + impuesto` coincida con `total`, o que `fecha_fin >= fecha_inicio`: el esquema garantiza tipos, no relaciones. 4) La respuesta fallida y el mensaje exacto del validador, para que corrija ese error concreto. 5) Ayuda en matemáticas o código difícil y en decisiones con reglas; estorba (añade latencia y costo) en clasificar un mensaje o responder una FAQ. 6) Porque puede alterar o duplicar su proceso interno y no aporta; si necesitas explicabilidad, pide un resumen del motivo. 7) Elegir el modelo más barato que pase las evaluaciones para esa tarea y subir de nivel solo cuando falle. 8) Para revisarlos y diffearlos como código, registrar su versión en cada traza y comparar cambios con un conjunto fijo de ejemplos.
