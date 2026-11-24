# Orquestación, LangGraph y sistemas multi-agente

Un agente con tres herramientas resuelve problemas acotados. Cuando una aplicación tiene que combinar pasos fijos, validaciones, trabajo en paralelo, aprobaciones humanas o varios especialistas, necesitas **orquestación**: decidir qué se ejecuta, en qué orden y quién lo decide.

En *Agentes, tool calling y MCP* viste la regla "empieza por lo más simple que funcione". Aquí vas a escribir los patrones, a construir un **grafo de estados** en Python puro para entender qué hace por dentro **LangGraph**, y a juzgar cuándo varios agentes ayudan y cuándo solo multiplican el costo.

En los ejemplos, `llm(texto)` es una función que envía un prompt al modelo y devuelve su respuesta como texto.

---

## 1. El espectro: de flujo fijo a agente

No hay dos opciones, hay una escala. A la izquierda decide tu código; a la derecha decide el modelo.

```text
Más predecible y barato                                     Más flexible y costoso
◄────────────────────────────────────────────────────────────────────────────────►
[Código fijo] ─▶ [Flujo con LLM] ─▶ [Enrutador + flujos] ─▶ [Agente único] ─▶ [Multi-agente]
```

Cada paso hacia la derecha añade llamadas, latencia, variabilidad y formas nuevas de fallar.

### La regla para decidir

Hazte una pregunta: **¿puedo escribir los pasos en un papel antes de ver la entrada?**

- **Sí, siempre son los mismos** → flujo fijo.
- **Sí, pero hay unos pocos caminos según el tipo de entrada** → enrutador con un flujo por camino.
- **No: el paso siguiente depende de lo que se descubre en el anterior** → agente.
- **No, y además hay partes independientes y pesadas** → quizá varios agentes (sección 6).

| Caso de negocio | ¿Pasos conocidos? | Solución |
|---|---|---|
| Extraer los datos de cada factura que llega por correo y guardarlos | Sí | Flujo fijo: extraer → validar → guardar |
| Responder mensajes de WhatsApp de una tienda (consulta, reclamo, compra) | Sí, tres caminos | Enrutador + un flujo por categoría |
| Redactar una propuesta comercial y asegurar que cumple una lista de requisitos | Sí, con repetición | Evaluador-optimizador |
| "Averigua por qué bajaron las ventas de octubre" explorando la base de datos | No | Agente con herramientas de consulta |
| Comparar a fondo cinco proveedores leyendo la documentación de cada uno | No, y es paralelizable | Orquestador con subagentes |

Los cuatro primeros cubren la mayoría de los encargos de un freelance.

---

## 2. Los cinco patrones de orquestación

### Encadenar (*prompt chaining*)

La salida de un paso es la entrada del siguiente, con una **comprobación en código** entre medias.

```python
def propuesta(pedido_cliente):
    requisitos = llm(f"Lista los requisitos de este pedido, uno por línea:\n{pedido_cliente}")
    if not requisitos.strip():
        return "No pude identificar requisitos. Pide más detalles al cliente."
    plan = llm(f"Escribe un plan de trabajo para estos requisitos:\n{requisitos}")
    return llm(f"Redacta una propuesta comercial breve a partir de este plan:\n{plan}")
```

El `if` del medio es la clave: entre dos llamadas puedes validar y detenerte antes de construir sobre un error. **Úsalo** cuando la tarea se divide en etapas claras.

### Enrutar (*routing*)

Una primera llamada clasifica; después, un diccionario elige el camino.

```python
RAMAS = {
    "facturacion": responder_facturacion,
    "soporte": responder_soporte,
    "ventas": responder_ventas,
}


def atender(mensaje):
    categoria = llm(f"Clasifica en facturacion, soporte o ventas. Responde solo la palabra.\n{mensaje}")
    rama = RAMAS.get(categoria.strip().lower(), responder_general)
    return rama(mensaje)
```

`RAMAS.get(clave, por_defecto)` devuelve la función de esa categoría o, si el modelo contestó algo inesperado, la rama general: nunca confíes en que la etiqueta llegue limpia. Cada rama tiene su propio prompt y sus herramientas. **Úsalo** cuando hay tipos de entrada que se tratan mejor por separado.

### Paralelizar

Tiene dos variantes:

- **Por secciones:** partes independientes de un mismo trabajo, cada una con su prompt.
- **Por votación:** la misma pregunta a varios evaluadores y se toma la mayoría; sirve para decisiones delicadas.

```python
REVISIONES = {
    "seguridad": "Busca problemas de seguridad en este código:",
    "estilo": "Señala problemas de legibilidad en este código:",
    "rendimiento": "Indica cuellos de botella en este código:",
}


def revisar(codigo):
    informes = {nombre: llm(f"{prompt}\n{codigo}") for nombre, prompt in REVISIONES.items()}
    return "\n\n".join(f"## {nombre}\n{texto}" for nombre, texto in informes.items())
```

Este ejemplo hace las llamadas **una tras otra**. Para que se solapen en el tiempo se usan corrutinas con `asyncio.gather`, como viste en el capítulo de programación asíncrona. **Úsalo** cuando las partes no dependen unas de otras.

### Evaluador-optimizador

Un paso genera y otro evalúa; si no aprueba, la crítica vuelve al generador. Siempre con un máximo de vueltas.

```python
def redactar_con_revision(tarea, max_vueltas=3):
    critica = ""
    for vuelta in range(max_vueltas):
        borrador = llm(f"Tarea: {tarea}\nCorrige esto si aplica: {critica}")
        critica = llm(f"Evalúa el borrador con estos criterios. Responde APROBADO o lista los fallos.\n{borrador}")
        if critica.strip().startswith("APROBADO"):
            return borrador
    return borrador   # el último intento, aunque no aprobara
```

El evaluador no tiene por qué ser un modelo: unas **pruebas automáticas** son más baratas y fiables. **Úsalo** cuando existen criterios claros.

### Orquestador con trabajadores

Parecido a paralelizar, con una diferencia: las subtareas **no se conocen de antemano**; las decide el modelo según la entrada.

```python
import json


def investigar(pregunta):
    plan = json.loads(llm(f"Divide en 2 a 4 subpreguntas. Devuelve una lista JSON de textos.\n{pregunta}"))
    hallazgos = [llm(f"Responde con datos concretos: {sub}") for sub in plan]
    return llm(f"Pregunta: {pregunta}\nHallazgos:\n" + "\n".join(hallazgos) + "\nEscribe la respuesta final.")
```

En un sistema real, el plan se valida y cada trabajador puede ser un agente con herramientas. **Úsalo** cuando la forma de dividir el problema depende de cada caso.

### Comprueba que entendiste

Una clínica quiere que, al recibir un mensaje, el sistema decida si es una cita, una consulta de precios o una urgencia, y que las urgencias se pasen de inmediato a una persona. ¿Qué patrón usarías y por qué no un agente?

Respuesta: un enrutador. Los caminos son tres y se conocen de antemano; una llamada clasifica y el código decide qué sigue, incluida la derivación de urgencias, que no puede depender de que el modelo "se acuerde". Un agente añadiría costo y variabilidad donde hace falta un comportamiento predecible.

---

## 3. Un grafo de estados en Python puro

Los cinco patrones se dibujan igual: cajas (pasos) y flechas (qué va después). Un **grafo de estados** es ese dibujo convertido en datos:

1. **Estado:** un diccionario que viaja por todo el grafo. Es la memoria de la ejecución.
2. **Nodos:** funciones que reciben el estado y devuelven **solo las claves que cambian**.
3. **Aristas:** qué nodo va después. **Fijas** (siempre el mismo) o **condicionales** (una función mira el estado y elige).

Vamos a escribir el evaluador-optimizador de antes como grafo.

**Los nodos.** Dos funciones corrientes. Ninguna modifica `estado`: devuelven un diccionario con los cambios.

```python
def generar(estado):
    numero = estado["intentos"] + 1
    return {"borrador": f"Borrador {numero} sobre {estado['tema']}", "intentos": numero}


def evaluar(estado):
    aprobado = estado["intentos"] >= 2        # aquí iría la llamada al evaluador
    return {"feedback": "OK" if aprobado else "Falta detalle"}
```

**Las aristas.** Las fijas son un diccionario "de este nodo se va a este otro". Las condicionales asocian un nodo con una función que **devuelve el nombre** del siguiente.

```python
FIN = "__fin__"


def despues_de_evaluar(estado):
    if estado["feedback"] == "OK" or estado["intentos"] >= 3:
        return FIN
    return "generar"


NODOS = {"generar": generar, "evaluar": evaluar}
FIJAS = {"generar": "evaluar"}
CONDICIONALES = {"evaluar": despues_de_evaluar}
```

`FIN` no corresponde a ningún nodo: significa "terminar". `NODOS` guarda las **funciones** (sin paréntesis: no se llaman todavía).

**El bucle que recorre el grafo.**

```python
def recorrer(inicio, estado_inicial, max_pasos=10):
    estado = dict(estado_inicial)                      # 1
    actual = inicio                                    # 2
    for _ in range(max_pasos):                         # 3
        if actual == FIN:                              # 4
            return estado
        cambios = NODOS[actual](estado)                # 5
        estado.update(cambios)                         # 6
        if actual in CONDICIONALES:                    # 7
            actual = CONDICIONALES[actual](estado)
        else:
            actual = FIJAS[actual]                     # 8
    estado["aviso"] = "límite de pasos alcanzado"      # 9
    return estado
```

Línea a línea:

1. Se copia el estado inicial para no modificar el de quien llama.
2. `actual` es el nombre del nodo que toca.
3. El `for` impone el **límite de pasos**: un grafo con ciclos, sin límite, puede no terminar nunca.
4. Si toca `FIN`, se devuelve el estado.
5. `NODOS[actual]` busca la función y `(estado)` la llama. El resultado son los cambios.
6. `update` copia esas claves sobre el estado: las que existían se **sobrescriben**, las nuevas se añaden.
7. Si el nodo tiene arista condicional, se llama a su función con el estado **ya actualizado** y lo que devuelve es el siguiente nodo.
8. Si no, se sigue la arista fija.
9. Si el `for` se agota, se termina de forma controlada dejando constancia.

Al llamar `recorrer("generar", {"tema": "RAG", "intentos": 0})`, el recorrido es generar → evaluar (feedback "Falta detalle") → generar → evaluar (feedback "OK") → fin, y el estado final tiene `intentos` igual a 2.

Eso es un motor de grafos. Lo que le falta para producción es lo que aporta una librería: guardar el estado tras cada nodo, pausar y reanudar, y ejecutar nodos en paralelo fusionando sus resultados.

---

## 4. Lo mismo con LangGraph

**LangGraph** es una librería del ecosistema LangChain que implementa esta idea. Compara este ejemplo con el de la sección anterior: las piezas son las mismas.

```python
from typing import Annotated, TypedDict
import operator
from langgraph.graph import END, START, StateGraph


class EstadoFlujo(TypedDict):
    pregunta: str
    borrador: str
    feedback: str
    intentos: int
    historial: Annotated[list[str], operator.add]  # reducer: concatena en vez de sobrescribir


def generar(state: EstadoFlujo) -> dict:
    # Llama al LLM usando state["pregunta"] y state["feedback"]
    nuevo = f"Borrador intento {state['intentos'] + 1}"
    return {"borrador": nuevo, "intentos": state["intentos"] + 1, "historial": [nuevo]}


def evaluar(state: EstadoFlujo) -> dict:
    ok = len(state["borrador"]) > 10
    return {"feedback": "OK" if ok else "Falta detalle técnico"}


def decidir_siguiente(state: EstadoFlujo) -> str:
    if state["feedback"] == "OK" or state["intentos"] >= 3:
        return END
    return "generar"


grafo = StateGraph(EstadoFlujo)
grafo.add_node("generar", generar)
grafo.add_node("evaluar", evaluar)
grafo.add_edge(START, "generar")
grafo.add_edge("generar", "evaluar")
grafo.add_conditional_edges("evaluar", decidir_siguiente, {"generar": "generar", END: END})
app = grafo.compile()
```

| En nuestro motor | En el ejemplo de LangGraph |
|---|---|
| Diccionario de estado | `EstadoFlujo`, un `TypedDict` que declara las claves y sus tipos |
| `NODOS` | `add_node(nombre, funcion)` |
| `FIJAS` | `add_edge(origen, destino)` |
| `CONDICIONALES` | `add_conditional_edges(origen, funcion, mapa)` |
| `inicio` y `FIN` | `START` y `END` |
| `recorrer(...)` | El objeto que devuelve `compile()` |

La pieza nueva es el ***reducer***. En nuestro motor, `update` sobrescribe siempre. Aquí, `Annotated[list[str], operator.add]` declara que la clave `historial` **no se sobrescribe, se suma**: cada nodo devuelve una lista con lo nuevo y la librería la concatena con la que había. Es imprescindible cuando varios nodos en paralelo escriben en la misma clave: sin una regla de fusión, uno pisaría al otro.

Este ejemplo es **conceptual**. Las librerías de este campo cambian con frecuencia: antes de escribir código real, confirma la sintaxis vigente en la documentación oficial de LangGraph y fija la versión en tu proyecto.

---

## 5. Persistencia del estado y pausas humanas en un grafo

Un grafo tiene una ventaja natural para guardar su progreso: después de cada nodo, **todo lo que importa está en dos datos**: el diccionario de estado y el nombre del nodo siguiente. Guardar ese par es un *checkpoint*, la misma idea del capítulo del arnés.

En nuestro motor bastaría con añadir, tras calcular el siguiente nodo, algo como `guardar(id_ejecucion, estado, actual)`, y permitir que `recorrer` empiece desde un par guardado. Con eso consigues:

- **Recuperación:** si el proceso se cae en el tercer nodo, se reanuda sin repetir los dos primeros.
- **Pausas humanas:** un nodo `pedir_aprobacion` guarda el estado y **detiene** el recorrido. Cuando la persona responde, su decisión se escribe en el estado (`{"aprobado": True}`) y el recorrido continúa; una arista condicional lee esa clave y elige entre ejecutar la acción o volver atrás.

Sigue valiendo la advertencia del capítulo anterior: si un nodo que envía un correo terminó pero su checkpoint no se guardó, al reanudar se ejecutará otra vez. Los nodos con efectos externos necesitan una clave de idempotencia.

LangGraph trae integradas las dos capacidades: un componente de persistencia (*checkpointer*) que guarda el estado tras cada paso, y un mecanismo de interrupción para pausar y reanudar con la respuesta de la persona. Es la principal razón para adoptarlo; los nombres exactos y la configuración, de nuevo, en su documentación.

### Comprueba que entendiste

En el motor de la sección 3, cambia `despues_de_evaluar` para que devuelva siempre `"generar"`. ¿Qué ocurre al llamar a `recorrer("generar", {"tema": "RAG", "intentos": 0}, max_pasos=6)` y cuánto vale `intentos` al final?

Respuesta: el grafo nunca llega a `FIN`, así que el `for` se agota tras 6 nodos ejecutados: generar, evaluar, generar, evaluar, generar, evaluar. `generar` se ejecutó 3 veces, por lo que `intentos` vale 3, y el estado incluye la clave `aviso` con "límite de pasos alcanzado".

---

## 6. Sistemas multi-agente: cuándo ayudan y cuándo estorban

Un sistema **multi-agente** reparte el trabajo entre varios agentes, cada uno con su propio prompt, sus herramientas y, sobre todo, **su propio historial**.

### El costo en tokens, primero

Cada agente es un bucle completo: en cada paso reenvía su prompt de sistema, sus esquemas de herramientas y su historial. Al dividir una tarea entre un orquestador y tres subagentes, pagas:

- el contexto base (sistema y herramientas) **cuatro veces** en lugar de una;
- las instrucciones que el orquestador escribe para cada subagente;
- todos los pasos internos de cada subagente;
- la lectura, por parte del orquestador, de lo que cada uno devuelve;
- y a menudo trabajo duplicado, porque los subagentes no ven lo que hacen los demás.

Un sistema así gasta, para la misma tarea, **varias veces** los tokens de un agente único. Solo compensa si el resultado mejora de forma medible: compara, con los mismos casos, calidad, costo y latencia.

### Cuándo ayudan

1. **Contextos separados.** Un subagente lee veinte archivos o quince páginas, gasta ahí su ventana y devuelve un resumen corto. El orquestador conserva un contexto limpio. Es la razón más sólida.
2. **Tareas paralelizables.** Cuatro investigaciones independientes a la vez tardan lo que la más lenta, no la suma.
3. **Permisos separados.** El agente que lee contenido no confiable no tiene herramientas de escritura; el que escribe solo recibe datos ya validados.

### Cuándo estorban

- **Tareas muy acopladas.** Si cada parte necesita conocer las decisiones de las demás (un programa cuyos módulos deben encajar), los agentes toman decisiones incompatibles.
- **Errores que se propagan.** Un subagente devuelve un dato falso con tono seguro; el orquestador no lo vio trabajar y lo da por bueno.
- **Coordinación.** Decidir quién hace qué y cuándo terminar también cuesta tokens y también falla.

### Tres formas de organizarlos

| Patrón | Cómo coordina | Caso de uso |
|---|---|---|
| **Orquestador con trabajadores** | Un coordinador reparte subtareas y combina los resultados. | Investigación, informes largos. |
| **Traspaso de control** (*handoff*) | Un agente cede la conversación entera a otro especialista (triaje → facturación). | Atención al cliente con varios departamentos. |
| **Subagente como herramienta** | El agente principal lo invoca como una función más (`investigar_mercado(tema)`). | Aislar una tarea ruidosa sin cambiar la arquitectura. |

El tercero es el mejor punto de partida: sigue siendo un agente único.

---

## 7. El traspaso de contexto entre agentes

El subagente **no ve** la conversación del orquestador. Empieza de cero con lo que le pasen, y eso es a la vez su ventaja (contexto limpio) y su riesgo (le falta información).

**Lo que el orquestador pasa.** No "investiga los precios", sino un encargo completo:

```python
encargo = {
    "objetivo": "Averiguar el precio mensual del plan básico de los proveedores A y B.",
    "contexto": "El cliente es una tienda de 3 empleados en Venezuela; paga en USD.",
    "limites": "Usa solo las páginas oficiales. No contactes a nadie. Máximo 10 pasos.",
    "formato": "Lista JSON: [{proveedor, precio_usd, fuente}]. Si no encuentras un dato, null.",
    "listo_cuando": "Tengas precio y fuente de ambos, o hayas agotado los pasos.",
}
```

Cinco partes: **objetivo**, **contexto mínimo necesario** (no todo el historial), **límites**, **formato de salida** y **criterio de fin**.

**Lo que el subagente devuelve.** No su historial ni sus resultados crudos, sino:

- el **resultado** en el formato pedido, breve;
- las **fuentes** o evidencias, para que se pueda verificar;
- un **estado** claro: completado, parcial o fallido, con lo que faltó.

Ese último punto frena la propagación de errores: un subagente que puede decir "no lo encontré" no necesita inventar. Y el orquestador debe tratar lo que recibe como un dato a comprobar (validar el formato, revisar que haya fuentes), no como una verdad.

---

## 8. Python puro o framework

- **Python puro + el SDK del proveedor + Pydantic.** Para un flujo fijo, un RAG o un agente con pocas herramientas. Ves cada prompt que se envía y no dependes de cambios de terceros. Es donde debes empezar.
- **LangGraph.** Cuando necesitas grafos con ciclos, ramas en paralelo, persistencia y pausas humanas, y no quieres escribir ni mantener esa infraestructura; o cuando el equipo al que te unes ya lo usa. Si trabajas en ese ecosistema, prefiere grafos con llamadas explícitas a las abstracciones antiguas que ocultan qué prompt se envía.
- **Frameworks ligeros orientados a tipos** (por ejemplo, PydanticAI o el SDK de agentes de OpenAI). Cuando quieres validación con Pydantic y poca carga conceptual.

Preguntas para decidir: ¿necesito persistencia y pausas ya, o solo "por si acaso"? ¿Puedo ver qué se envía al modelo? ¿Cuánto cuesta salir del framework? En entrevistas, la respuesta que demuestra criterio es: "empiezo en Python puro y adopto un framework cuando el problema pide lo que el framework aporta".

---

## 9. Errores típicos

- **Empezar por multi-agente** porque impresiona, sin haber medido un agente único.
- **Un agente donde bastaba un flujo fijo:** más caro, más lento y menos predecible.
- **Ciclos sin límite** en un evaluador-optimizador o en un grafo.
- **Nodos que modifican el estado directamente** en vez de devolver cambios: se vuelve imposible saber quién cambió qué.
- **Olvidar el *reducer*** en una clave que escriben varios nodos en paralelo: se pierden resultados.
- **Pasar al subagente todo el historial** (se pierde la ventaja del contexto limpio) **o casi nada** (trabaja a ciegas).
- **Copiar código de un tutorial antiguo** de una librería que cambió su interfaz.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Espectro | De código fijo a multi-agente; avanza solo cuando haga falta |
| Regla | Si puedes escribir los pasos antes de ver la entrada, es un flujo fijo |
| Patrones | Encadenar, enrutar, paralelizar, evaluador-optimizador, orquestador con trabajadores |
| Grafo de estados | Estado (diccionario), nodos (funciones que devuelven cambios), aristas fijas y condicionales, límite de pasos |
| LangGraph | El mismo modelo, con reducers, persistencia y pausas integradas; confirma la sintaxis en su documentación |
| Multi-agente | Ayuda con contextos separados, paralelismo y permisos; cuesta varias veces más tokens |
| Traspaso | Encargo: objetivo, contexto, límites, formato, fin. Devolución: resultado, fuentes, estado |
| Framework | Python puro primero; framework cuando el problema pida lo que aporta |

## Autoevaluación final

1. ¿Qué diferencia hay entre paralelizar por secciones y el orquestador con trabajadores?
2. ¿Por qué un evaluador-optimizador necesita un máximo de vueltas?
3. En un grafo de estados, ¿qué recibe y qué devuelve un nodo?
4. ¿Qué resuelve un *reducer*?
5. ¿Por qué un sistema multi-agente gasta más tokens que un agente único?
6. Da una situación en la que varios agentes ayudan y otra en la que estorban.
7. ¿Qué cinco partes tiene un buen encargo a un subagente?

**Respuestas:** 1) En secciones, las partes las fija el código de antemano; en el orquestador, las decide el modelo según la entrada. 2) Porque el evaluador puede no aprobar nunca y el ciclo no terminaría. 3) Recibe el estado completo y devuelve solo las claves que cambian. 4) Define cómo fusionar las escrituras sobre una misma clave (por ejemplo, concatenar) en lugar de sobrescribir. 5) Cada agente repite su contexto base y su propio bucle, y además se pagan los encargos, la lectura de resultados y el trabajo duplicado. 6) Ayudan al investigar fuentes independientes con mucho material; estorban en tareas acopladas donde cada parte necesita las decisiones de las demás. 7) Objetivo, contexto mínimo, límites, formato de salida y criterio de fin.
