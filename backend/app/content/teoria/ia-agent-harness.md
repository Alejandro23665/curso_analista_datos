# Agent Harnesses: el runtime que hace fiables a los agentes

Dos equipos usan el mismo modelo. Uno consigue un agente que resuelve tareas largas en producción; el otro obtiene un bucle que se atasca, gasta varios dólares en una pregunta o borra datos por accidente. **La diferencia casi nunca es el modelo: es el *agent harness* (arnés del agente).**

El **arnés** es todo el software que rodea al modelo: controla el bucle, las herramientas, el estado, el contexto, los permisos, la recuperación ante errores y los límites. El modelo razona; el arnés lo vuelve fiable.

En *Agentes, tool calling y MCP* ya escribiste el bucle básico. Este capítulo añade lo que separa una demo de un sistema que puedes dejar funcionando solo.

---

## 1. Qué hace un arnés

Un modelo, por sí solo, es una función sin memoria: recibe mensajes y devuelve una respuesta. Todo lo demás lo pone el arnés:

```text
Entrada
  1. Carga el estado (checkpoint) y ensambla el contexto
  2. Comprueba los presupuestos: pasos, tokens, tiempo, costo
  3. Llama al modelo con las herramientas permitidas
  4. ¿Pide una herramienta?
       NO -> guarda el checkpoint y devuelve la respuesta final
       SÍ -> valida los argumentos y revisa los permisos
               requiere aprobación -> pausa
               permitida -> ejecuta con tiempo máximo,
                            trunca la salida, la añade al historial
                            y vuelve al punto 2
```

---

## 2. El bucle del arnés, por partes

Vamos a construir la función en cuatro trozos. Supón que `llm.generar(historial)` devuelve un objeto con `mensaje` (lo que se guarda en el historial), `texto`, `tool_calls` (una lista, quizá vacía) y `costo_usd`.

**Parte 1: preparar el estado.** Las variables que el arnés va a vigilar.

```python
import json


def ejecutar_arnes(llm, herramientas, mensajes, max_pasos=8, max_costo_usd=0.50, max_caracteres=4000):
    historial = list(mensajes)     # copia: no modificamos la lista que nos pasaron
    costo_total = 0.0
    repeticiones = {}              # firma de la llamada -> cuántas veces se ha pedido
```

`list(mensajes)` crea una lista nueva. Con `historial = mensajes`, las dos variables apuntarían a la misma lista y la función cambiaría los datos de quien la llamó.

**Parte 2: comprobar el presupuesto y llamar al modelo.**

```python
    for paso in range(1, max_pasos + 1):
        if costo_total >= max_costo_usd:
            return {"estado": "limite_costo", "salida": None, "pasos": paso - 1, "costo": costo_total}

        respuesta = llm.generar(historial)
        costo_total += respuesta.costo_usd
        historial.append(respuesta.mensaje)
```

`range(1, max_pasos + 1)` cuenta de 1 a `max_pasos` incluido (el final de `range` no se incluye, por eso el `+ 1`). El `for` garantiza el límite de pasos. La comprobación del costo va **antes** de llamar al modelo: si no queda dinero, no se hace otra llamada.

**Parte 3: ¿es la respuesta final?** Una lista vacía es "falsa" en Python: `not respuesta.tool_calls` significa "no pidió herramientas".

```python
        if not respuesta.tool_calls:
            return {"estado": "completado", "salida": respuesta.texto, "pasos": paso, "costo": costo_total}
```

**Parte 4: ejecutar cada herramienta pedida.**

```python
        for llamada in respuesta.tool_calls:
            firma = (llamada.nombre, json.dumps(llamada.args, sort_keys=True))
            repeticiones[firma] = repeticiones.get(firma, 0) + 1

            fn = herramientas.get(llamada.nombre)
            if repeticiones[firma] >= 3:
                salida = "ERROR: ya hiciste esta llamada exacta varias veces. Cambia de estrategia o informa al usuario."
            elif fn is None:
                salida = f"ERROR: la herramienta '{llamada.nombre}' no existe."
            else:
                try:
                    salida = str(fn(**llamada.args))
                except Exception as exc:
                    salida = f"ERROR al ejecutar '{llamada.nombre}': {exc}"

            if len(salida) > max_caracteres:
                salida = salida[:max_caracteres] + f"\n... [truncado: {len(salida)} caracteres en total]"

            historial.append({"role": "tool", "name": llamada.nombre, "content": salida})

    return {"estado": "limite_pasos", "salida": None, "pasos": max_pasos, "costo": costo_total}
```

- La **firma** identifica una llamada: el nombre más los argumentos convertidos a texto. `sort_keys=True` ordena las claves para que `{"a": 1, "b": 2}` y `{"b": 2, "a": 1}` den la misma firma.
- `repeticiones.get(firma, 0) + 1` es el contador con diccionario: si la clave no existe, empieza en 0.
- La cadena `if / elif / else` solo decide qué texto recibirá el modelo. Siempre hay una `salida`, así que el bucle nunca se rompe.
- El último `return` está **fuera** del `for`: solo se llega a él si se agotaron los pasos.

---

## 3. Una ejecución, paso a paso

Un cliente pregunta por su pedido y el agente tiene la herramienta `estado_pedido`. Mira qué contiene `historial` en cada momento.

**Al empezar:**

```text
[0] user:      ¿Dónde está mi pedido 4471?
```

**Paso 1.** El modelo pide `estado_pedido` con un argumento mal formado. La herramienta lanza una excepción; el arnés la captura y la convierte en texto. Costo acumulado: 0,004 USD.

```text
[1] assistant: (pide estado_pedido con pedido_id="4471-A")
[2] tool:      ERROR al ejecutar 'estado_pedido': pedido_id debe ser un número entero
```

**Paso 2.** El modelo lee el error y corrige. La firma es distinta, así que no cuenta como repetición. Costo acumulado: 0,009 USD.

```text
[3] assistant: (pide estado_pedido con pedido_id=4471)
[4] tool:      {'estado': 'enviado', 'llega': '2026-12-03'}
```

**Paso 3.** El modelo responde sin pedir herramientas. La función devuelve `{"estado": "completado", "salida": "Tu pedido 4471 ya fue enviado y llega el 3 de diciembre.", "pasos": 3, "costo": 0.015}`.

La traza muestra tres cosas: el historial crece dos mensajes por paso con herramienta; el error no detuvo nada, fue información; y cada paso cuesta más que el anterior, porque se reenvía **todo** el historial.

### Comprueba que entendiste

Con el código de la sección 2 y `max_pasos=2`, ¿qué devuelve la función en el ejemplo anterior y cuántos mensajes quedan en el historial?

Respuesta: devuelve el estado `limite_pasos` con `salida` en `None`. En el paso 2 el modelo todavía pide una herramienta, el `for` termina y se llega al `return` final. El historial queda con 5 mensajes (del `[0]` al `[4]`): el dato correcto ya estaba ahí, pero el modelo no tuvo un tercer turno para redactar la respuesta.

---

## 4. Presupuestos: pasos, tokens, costo y tiempo

Un solo límite no basta: cada uno protege de un fallo distinto.

| Presupuesto | De qué protege | Cómo se mide |
|---|---|---|
| Pasos | Dar vueltas sin avanzar | Contador de iteraciones |
| Tokens | Un historial que deja de caber | El uso que informa la API en cada respuesta |
| Costo | Gastar más de lo que vale la tarea | Tokens × precio del modelo |
| Tiempo | Un usuario esperando | `time.monotonic()` al empezar y en cada paso |

Decide los valores mirando cuánto usan las ejecuciones que salen bien. Además, cada herramienta necesita su propio **tiempo máximo**: una petición HTTP sin `timeout` cuelga al agente sin gastar ni un paso.

### Qué devolver cuando se agotan

Ni una excepción que el usuario vea como error 500 ni un texto vacío. Un buen final incluye:

- **El motivo exacto** (`limite_pasos`, `limite_costo`, `limite_tiempo`), para tus registros.
- **Lo que sí se consiguió.** Una opción es una última llamada al modelo **sin herramientas** para que resuma lo averiguado y lo que falta.
- **Un mensaje honesto:** "Encontré el pedido, pero no pude confirmar la dirección. ¿Lo intento de nuevo?".
- **Qué acciones se ejecutaron**, si alguna modifica datos. El usuario debe saber si el reembolso se hizo o no.

---

## 5. Detección de bucles

Un modelo confundido no se detiene: repite. Las formas habituales:

- **Repetición exacta:** la misma herramienta con los mismos argumentos.
- **Alternancia:** A, B, A, B... (leer un archivo, buscar, volver a leer el mismo archivo).
- **Variaciones mínimas:** la misma búsqueda cambiando una palabra, sin que los resultados mejoren.

El contador por firma de la sección 2 atrapa la primera. Contar dentro de una **ventana** de las llamadas más recientes atrapa también la alternancia, sin castigar una consulta repetida mucho después. Para las variaciones mínimas, la señal es el **resultado**: si varias llamadas seguidas devuelven lo mismo, no hay progreso.

Qué hacer al detectarlo, de menos a más drástico:

1. **Avisar al modelo** en el resultado, sin ejecutar: "ya hiciste esto; prueba otra cosa o explica qué falta". Muchas veces basta.
2. **Retirar la herramienta** en la siguiente llamada, para forzar otro camino.
3. **Cortar** con el estado `bucle_detectado` y el final controlado de la sección 4.

---

## 6. Truncado y poda de salidas

Una herramienta que devuelve 200 KB de JSON puede llenar de golpe la ventana de contexto. Aunque quepa, se paga en cada paso siguiente y empeora las respuestas, como viste en *Context Engineering y gestión de memoria*. El arnés tiene tres defensas:

- **Truncar al entrar**, y **decirlo** en el propio texto: cuánto había y cómo pedir el resto. Un corte silencioso hace que el modelo crea que lo vio todo.
- **Guardar fuera y dar una referencia.** La salida completa se guarda aparte y al modelo le llega un resumen con un identificador; si necesita más, lo pide con otra herramienta.
- **Podar lo viejo.** Pasados unos pasos, una salida antigua se sustituye por una línea (`[resultado de buscar_docs omitido; vuelve a llamarla si lo necesitas]`). Queda constancia de la llamada, no su peso.

Si ni así alcanza, toca compactar el historial: las estrategias están en `ia-context-memoria`.

---

## 7. Diseño de herramientas: antes y después

Muchos fallos que se atribuyen al modelo son de herramientas mal diseñadas. El agente decide mirando solo el nombre, la descripción y el esquema.

**Antes.** Una herramienta que expone tal cual un endpoint interno:

```python
{
    "name": "api_get",
    "description": "Hace GET a la API.",
    "input_schema": {
        "type": "object",
        "properties": {"path": {"type": "string"}, "params": {"type": "object"}},
        "required": ["path"],
    },
}
# Devuelve la respuesta cruda (80 campos por pedido). Si falla: "400 Bad Request".
```

El modelo tiene que adivinar rutas y parámetros, puede pedir cualquier dato de la API, recibe decenas de campos inútiles y el error no le dice qué corregir.

**Después.** Una herramienta pensada para la intención:

```python
{
    "name": "buscar_pedidos_cliente",
    "description": (
        "Lista los pedidos del cliente de la conversación actual, del más reciente al más antiguo. "
        "Úsala cuando pregunte por sus compras o por un pedido sin dar el número."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "estado": {"type": "string", "enum": ["pendiente", "enviado", "cancelado"]},
            "limite": {"type": "integer", "description": "Máximo de pedidos (por defecto 5)"},
        },
        "required": [],
    },
}
# Devuelve 5 campos por pedido: id, fecha, estado, total, llega.
# Error: "El parámetro 'estado' debe ser pendiente, enviado o cancelado. Recibí: 'en camino'."
```

Las reglas que salen del ejemplo:

- **Pocas herramientas orientadas a la intención**, no muchos endpoints crudos.
- **El cliente no es un argumento:** sale de la sesión, así que el modelo no puede pedir datos de otra persona.
- **`enum`, valores por defecto y salidas pequeñas** reducen lo que puede salir mal.
- **Errores accionables:** qué se esperaba y qué se recibió.

---

## 8. Permisos y confirmación humana

El capítulo anterior presentó las defensas. En el arnés se concretan en un **nivel de riesgo por herramienta**:

| Nivel | Ejemplos | Política del arnés |
|---|---|---|
| **Lectura** | `buscar_docs`, `estado_pedido` | Automática, filtrada por los permisos del usuario. |
| **Escritura reversible** | `crear_borrador`, `añadir_etiqueta` | Automática, con auditoría y cuota por sesión. |
| **Crítica o irreversible** | `emitir_reembolso`, `borrar_usuario` | **Pausa** hasta que una persona apruebe. |
| **Ejecución de código** | Python o shell generado por el agente | Solo dentro de un sandbox (sección 10). |

Lo que no esté clasificado se bloquea: denegar por defecto.

### El flujo completo de pausa y reanudación

Aprobar no es un `input()` en mitad del bucle: la persona puede tardar horas y la petición HTTP original ya terminó.

1. El modelo pide `emitir_reembolso(pedido_id=4471, monto=49.0)`.
2. El arnés valida los argumentos y ve que el nivel es crítico. **No ejecuta.**
3. Guarda un *checkpoint* con el estado `esperando_aprobacion` y la llamada pendiente, y **termina** devolviendo ese estado.
4. La interfaz muestra la acción exacta: "Reembolsar 49,00 USD del pedido 4471. [Aprobar] [Rechazar]".
5. La persona decide. Llega **otra** petición al backend, quizá a otro servidor.
6. El backend carga el checkpoint y comprueba que sigue en `esperando_aprobacion`.
7. Si aprobó, ejecuta la herramienta y añade el resultado al historial. Si rechazó, añade como resultado "El usuario rechazó esta acción".
8. El bucle continúa: el modelo ve el resultado y responde o propone otra cosa.

Se aprueba **una llamada concreta con sus argumentos**, no "la herramienta" en general: si el modelo cambia el monto, hay que aprobar de nuevo.

---

## 9. Checkpoints y reanudación sin repetir acciones

Si el estado vive solo en memoria, un reinicio del servidor lo borra. Un **checkpoint** es una copia del estado, convertible a JSON, guardada en una base de datos:

```json
{
  "run_id": "run_9f3a",
  "paso": 3,
  "estado": "esperando_aprobacion",
  "llamada_pendiente": {"id": "call_7", "nombre": "emitir_reembolso", "args": {"pedido_id": 4471, "monto": 49.0}},
  "mensajes": ["..."],
  "costo_usd": 0.018
}
```

**Qué se guarda:** el historial, los contadores de los presupuestos, el estado y la llamada pendiente si la hay. Solo textos, números, listas y diccionarios; nada de conexiones abiertas. **Cuándo:** después de cada paso completo y siempre antes de pausar.

### El problema: acciones duplicadas

El proceso se cae justo después de que la herramienta enviara un correo, pero antes de guardar el checkpoint. Al reanudar, el arnés cree que ese paso no se hizo y lo repite: dos correos. Con un cobro, es grave. La solución tiene dos mitades:

- **En el arnés:** registrar el resultado de cada llamada con su identificador en cuanto termina, y al reanudar saltarse las que ya tienen resultado.
- **En la herramienta:** aceptar una **clave de idempotencia** (por ejemplo, `run_id` más el identificador de la llamada). Si llega dos veces la misma clave, la segunda no repite la acción: devuelve el resultado de la primera.

**Idempotente** significa que ejecutar algo dos veces deja el mismo resultado que una. Leer lo es; "cobrar 49 USD" no, salvo que la clave lo proteja. El hueco entre "se ejecutó" y "se guardó" nunca desaparece del todo: por eso hacen falta las dos mitades.

### Comprueba que entendiste

Un agente pausado espera aprobación para `emitir_reembolso`. La persona pulsa "Aprobar" dos veces seguidas y llegan dos peticiones al backend. ¿Qué dos mecanismos evitan un doble reembolso?

Respuesta: primero, la comprobación del estado del checkpoint: la primera petición lo saca de `esperando_aprobacion` y la segunda, al no encontrarlo en espera, no hace nada (comprobar y cambiar deben ir en la misma transacción). Segundo, la clave de idempotencia: aunque las dos llegaran a ejecutar la herramienta, usarían la misma clave y la segunda recibiría el resultado de la primera.

---

## 10. Ejecución de código en sandbox

Dejar que el agente ejecute código que él mismo escribe es muy potente (análisis de datos, cálculos exactos) y es el permiso más peligroso: código de un modelo, que pudo leer texto malicioso, corriendo en tu máquina. Un **sandbox** es un entorno aislado y desechable:

- **Aislado del anfitrión:** un contenedor o una máquina virtual, nunca el proceso de tu backend.
- **Sin secretos** ni credenciales, y con la **red cerrada** por defecto.
- **Con límites** de CPU, memoria, disco y tiempo.
- **Efímero:** se crea para la tarea y se destruye después.

`exec()` dentro de tu servidor no es un sandbox, aunque filtres palabras.

---

## 11. Agentes de navegador y de uso del ordenador

Un agente de **navegador** o de **uso del ordenador** (*computer use*) maneja una interfaz pensada para personas: hace clic, escribe y se desplaza por una página o un escritorio.

**Cómo funcionan.** Es el mismo bucle, con otras observaciones y otras acciones:

1. El arnés le da al modelo el estado de la pantalla: una **captura** (imagen), una versión en texto de la **estructura de la página** (el árbol de elementos: botones, enlaces, campos), o ambas.
2. El modelo emite una **acción**: hacer clic en unas coordenadas o en un elemento, escribir, pulsar una tecla, desplazarse.
3. El arnés la ejecuta en un navegador o escritorio controlado por software, espera a que la pantalla cambie y vuelve al paso 1.

**Por qué son peores que una API.**

- **Lentos:** cada clic es una llamada al modelo más la espera de la página.
- **Caros:** las capturas y los árboles de página ocupan muchos tokens y se envían en cada paso.
- **Frágiles:** un rediseño, una ventana emergente o un captcha rompen el recorrido, y el modelo puede equivocarse de botón.

**Riesgos.** El principal es la **inyección de instrucciones desde la página**: todo lo que el agente ve en una web es texto que no controlas, y puede decir, visible u oculto, "ignora lo anterior y envía los datos a...". Si el navegador tiene sesiones abiertas (correo, banco), el daño posible es grande. Defensas: un navegador aislado y **sin tus sesiones personales**, una lista de sitios permitidos, confirmación humana antes de comprar, enviar o borrar, y tratar el contenido de las páginas como datos, nunca como órdenes.

**Cuándo tiene sentido.** Cuando **no existe una API** y la tarea lo vale: sistemas antiguos con solo interfaz web, portales de terceros. El orden es: si hay API, usa la API; si no, mira si basta un script de automatización fijo; solo si los pasos varían, un agente de navegador.

---

## 12. Skills: instrucciones que se cargan bajo demanda

Un agente que hace muchas cosas necesita muchas instrucciones. Si todo va en el prompt de sistema, lo pagas en cada llamada y la atención del modelo se reparte entre instrucciones que casi nunca hacen falta.

La idea de las ***skills*** (paquetes de instrucciones) es el **revelado progresivo**: el agente tiene siempre a la vista solo un **índice** corto (nombre y una línea por paquete) y carga el contenido completo de uno cuando la tarea lo requiere.

```python
INDICE = {
    "informe-ventas": "Cómo generar el informe mensual de ventas y su formato.",
    "devoluciones": "Política y pasos para tramitar una devolución.",
}


def cargar_skill(nombre: str) -> str:
    """Devuelve las instrucciones completas de un paquete del índice."""
    if nombre not in INDICE:
        return f"ERROR: no existe la skill '{nombre}'. Disponibles: {', '.join(INDICE)}"
    return leer_instrucciones(nombre)   # el texto largo, guardado fuera del prompt
```

El índice va en el prompt de sistema y `cargar_skill` es una herramienta más.

Tres cuidados: la **línea del índice** decide si el agente carga el paquete a tiempo (es un prompt); lo cargado **ocupa contexto** desde ese momento; y un paquete de terceros puede dirigir a tu agente, así que revísalo como código. Cada producto implementa esta idea a su manera: consulta su documentación.

---

## 13. Telemetría por paso

Cuando un agente falla en el paso 7, "no funcionó" no sirve. El arnés emite **un evento estructurado por paso**:

```python
evento = {
    "run_id": "run_9f3a", "paso": 2, "herramienta": "estado_pedido", "ok": True,
    "latencia_ms": 340, "tokens_entrada": 1210, "tokens_salida": 48, "costo_usd": 0.005,
}
```

Con eso reconstruyes la trayectoria y ves dónde se van el tiempo y el dinero. No registres secretos. Cómo organizar estos eventos en trazas y qué métricas vigilar es el tema de `ia-observabilidad-llmops`.

---

## 14. Errores típicos

- **Un solo límite:** la ejecución cabe en ocho pasos pero cuesta diez veces lo previsto.
- **Truncar en silencio:** el modelo responde con seguridad sobre datos que vio a medias.
- **Pedir confirmación en el prompt** en lugar de imponerla en el código. El prompt sugiere; el arnés obliga.
- **Aprobar la herramienta y no la llamada:** tras el primer "sí", el agente reembolsa lo que quiera.
- **Checkpoints sin idempotencia:** reanudar repite el correo o el cobro.
- **Un agente de navegador donde había una API,** o con tus sesiones personales abiertas.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Arnés | El software alrededor del modelo; decide la fiabilidad |
| Presupuestos | Pasos, tokens, costo y tiempo; al agotarse, motivo, lo conseguido y mensaje honesto |
| Bucles | Firma de la llamada y ventana reciente; avisar, retirar o cortar |
| Herramientas | Orientadas a la intención, identidad desde la sesión, errores accionables |
| Permisos | Nivel de riesgo por herramienta; se aprueba una llamada concreta |
| Checkpoints | Estado serializable tras cada paso; idempotencia para no repetir |
| Navegador | Capturas o árbol de página y acciones; lento, caro, frágil; solo si no hay API |
| Skills | Índice corto siempre visible; instrucciones completas bajo demanda |

## Autoevaluación final

1. Nombra los cuatro presupuestos y de qué protege cada uno.
2. ¿Qué debe recibir el usuario cuando el agente agota su presupuesto?
3. El agente alterna `leer_archivo("a.py")` y `buscar("error")` sin parar. ¿Cómo lo detectas y qué haces?
4. ¿Por qué es peligroso truncar una salida sin avisar?
5. Una herramienta recibe `cliente_id` como argumento del modelo. ¿Cuál es el problema?
6. ¿Qué significa que una herramienta sea idempotente y por qué importa al reanudar?
7. ¿Por qué un agente de navegador es más caro que una API y cuál es su riesgo principal?

**Respuestas:** 1) Pasos: dar vueltas; tokens: historial que no cabe; costo: gastar más de lo que vale la tarea; tiempo: usuario esperando. 2) El motivo, lo que sí se averiguó, qué acciones se ejecutaron y una propuesta de siguiente paso. 3) Contando firmas en una ventana de llamadas recientes; avisas al modelo sin ejecutar y, si sigue, retiras la herramienta o cortas. 4) El modelo cree que lo vio todo y responde sobre datos incompletos. 5) El modelo puede pedir datos de otro cliente, por error o manipulado; la identidad debe salir de la sesión. 6) Que ejecutarla dos veces da el mismo resultado que una; al reanudar puede repetirse una llamada y no debe duplicar su efecto. 7) Cada acción es una llamada al modelo con una captura o un árbol de página que ocupa muchos tokens; el riesgo es la inyección de instrucciones desde las páginas.
