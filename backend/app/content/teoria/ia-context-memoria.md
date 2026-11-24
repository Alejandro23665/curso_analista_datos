# Context Engineering y gestión de memoria

Durante los primeros años de los LLM se hablaba casi solo de *prompt engineering*: cómo redactar una instrucción. En un sistema real, el problema principal es otro: **decidir qué información exacta entra en la ventana de contexto en cada llamada**. A eso se le llama *context engineering* (ingeniería de contexto).

El modelo no recuerda nada entre una llamada y otra: en cada petición ve **solo** lo que tú le envías. Si falta un dato, no lo sabe. Si sobran veinte páginas, las lee todas, las pagas todas y se distrae con ellas. Tener una ventana de cientos de miles de tokens no significa que convenga llenarla.

Necesitas lo que viste en *Cómo funcionan los LLMs por dentro* (tokens y ventana de contexto) y en el capítulo de RAG.

---

## 1. Qué entra en la ventana en una petición real

Cuando un usuario escribe "¿y cuándo llega?", tu backend no envía esa frase sola. Envía todo esto:

| Componente | Qué es | Tokens (ejemplo) |
|---|---|---|
| Instrucciones de sistema | El papel del asistente, las reglas, el formato | 900 |
| Definiciones de herramientas | La descripción de las funciones que el modelo puede pedir (las verás en el módulo de agentes) | 1 800 |
| Memoria del usuario | Hechos guardados de sesiones anteriores | 300 |
| Documentos recuperados | Los fragmentos del RAG para esta pregunta | 3 000 |
| Historial | Los 24 mensajes anteriores de la conversación | 6 400 |
| Pregunta actual | "¿y cuándo llega?" | 100 |
| **Total de entrada** | | **12 500** |

Además hay que dejar una **reserva para la respuesta** (por ejemplo, 1 500 tokens): la salida también ocupa ventana.

Dos cosas saltan a la vista. La pregunta del usuario es menos del 1 % de lo que se envía. Y el historial es más de la mitad, y es lo único que **crece solo** con cada turno. Por ahí empiezan casi todos los problemas.

Para saber cuánto ocupa cada parte necesitas medirla. Una estimación rápida:

```python
def estimar_tokens(texto):
    return max(1, len(texto) // 4)


def medir(componentes):
    return {nombre: estimar_tokens(texto) for nombre, texto in componentes.items()}
```

- `len(texto) // 4` es una división entera: supone unos 4 caracteres por token. Es una aproximación gruesa (varía según el idioma y el modelo); el número real lo informa la API en cada respuesta, en el campo de uso.
- `max(1, ...)` evita que un texto muy corto cuente como 0.
- `medir` recibe un diccionario `{"sistema": "...", "historial": "..."}` y devuelve otro con las mismas claves y sus tokens. `componentes.items()` recorre los pares clave-valor.

---

## 2. Qué pasa con los contextos largos

Que quepa no significa que funcione igual de bien. Ocurren tres cosas:

**1. La información del medio se usa peor.** Los modelos tienden a aprovechar mejor lo que está al principio y al final del contexto que lo que queda enterrado en el centro. El fenómeno se conoce como *lost in the middle* (perdido en el medio). Cuánto afecta depende del modelo y de la tarea, pero la dirección es constante: un dato clave en la mitad de un contexto enorme tiene más probabilidades de ser ignorado.

**2. El ruido compite con lo importante.** Cada documento que no venía al caso, cada salida vieja de una herramienta y cada tema ya abandonado de la conversación es texto que el modelo tiene que descartar por su cuenta. A veces no lo descarta: mezcla el pedido de hace veinte mensajes con el actual.

**3. Costo y latencia.** Pagas los tokens de entrada **en cada llamada**, y el historial se reenvía completo. Supón que la conversación empieza con 6 000 tokens y cada turno añade 500. El turno 1 envía 6 000; el turno 2, 6 500; el turno 30, 20 500. Sumando los 30 turnos son 397 500 tokens de entrada, aunque el contenido nuevo de toda la conversación fueron solo 15 000.

> **La idea central:** la ventana de contexto es como la **memoria RAM** de un programa, no como el disco duro. Contiene lo necesario para el paso actual; lo demás se guarda fuera y se trae cuando hace falta.

Qué hacer, en general: enviar menos y mejor elegido (el resto del capítulo), colocar bien lo que se envía (sección 3) y medir con tus evaluaciones en lugar de suponer.

---

## 3. Dónde colocar las instrucciones y los documentos

El orden dentro del prompt no es neutro. Reglas prácticas, que conviene comprobar con tus propias pruebas:

- **Instrucciones estables, en el mensaje de sistema.** El papel, las reglas y el formato van ahí y no cambian entre llamadas.
- **Documentos antes de la pregunta.** Con material largo suele funcionar mejor poner primero los documentos y **al final** la pregunta: el modelo lee el material sabiendo que enseguida viene qué hacer con él, y la pregunta queda en la zona que mejor aprovecha.
- **Delimita cada bloque.** Envuelve los documentos en etiquetas (`<documentos>...</documentos>`) o con títulos claros. Así el modelo distingue qué es una instrucción tuya y qué es un dato, lo que además ayuda contra las instrucciones escondidas dentro de un documento.
- **Lo crítico, cerca del final.** Si una regla no puede fallar ("responde solo en español", "no des precios sin cita") y el contexto es muy largo, repítela en una línea después de los documentos.
- **Lo más relevante, no en el centro.** Si pasas muchos fragmentos, no dejes el mejor en la mitad.

Un mensaje final bien ordenado:

```text
<documentos>
[1] Política de envíos > Plazos nacionales
...
[2] Política de envíos > Seguimiento
...
</documentos>

Responde solo con la información de los documentos y cita la fuente.

Pregunta: ¿cuándo llega mi pedido si lo hice ayer?
```

---

## 4. Presupuesto de tokens por componente

Un sistema bien diseñado no "espera que quepa": reparte la ventana **antes** de llamar al modelo. Cada componente tiene un tope:

```text
Instrucciones + herramientas     fijo     (no se recorta)
Memoria del usuario              tope     (los pocos recuerdos más relevantes)
Documentos recuperados           tope     (los mejores fragmentos que quepan)
Historial                        tope     (resumen + últimos turnos)
Pregunta actual                  fijo     (no se recorta)
Reserva para la respuesta        fijo     (no se toca)
```

El presupuesto total no tiene por qué ser la ventana completa del modelo. Lo normal es fijar uno mucho menor, por costo, por latencia y por calidad.

### Qué recortar primero

Cuando la suma supera el presupuesto, tu código recorta en un orden decidido de antemano, empezando por lo que menos duele:

1. **Salidas antiguas de herramientas.** Un JSON de 8 KB leído hace diez turnos ya cumplió su función.
2. **Los documentos menos relevantes.** El quinto fragmento aporta menos que el primero.
3. **El historial antiguo,** sustituido por un resumen (sección 6).
4. **Los recuerdos menos relevantes** de la memoria.

Y lo que **nunca** se recorta: las instrucciones de sistema, la pregunta actual, los últimos turnos y la reserva para la respuesta. Un sistema que recorta su propia reserva obtiene respuestas cortadas a la mitad.

Todo esto ocurre en tu código, de forma determinista, antes de enviar. Dejar que la API falle por exceso de contexto y enterarte por un error en producción no es una estrategia.

### Comprueba que entendiste

Tu presupuesto de entrada es de 8 000 tokens. Las instrucciones y herramientas ocupan 2 500, la pregunta 100, los documentos 3 000 y el historial 4 000. ¿Cuánto te pasas y qué recortas?

**Respuesta:** la suma es 9 600, así que sobran 1 600 tokens. Las instrucciones y la pregunta no se tocan. Primero se podan las salidas antiguas de herramientas que haya en el historial; si no alcanza, se quitan los fragmentos menos relevantes (por ejemplo, pasar de cinco a cuatro) y se resume la parte antigua del historial conservando intactos los últimos turnos. Recortar a ciegas el principio del historial sería lo más fácil y lo más arriesgado: ahí suelen estar el objetivo y las decisiones.

---

## 5. Prompt caching: la caché de prefijo

En una conversación, la mayor parte de cada petición es **idéntica** a la anterior: las mismas instrucciones, las mismas herramientas, el mismo historial más un mensaje. Varios proveedores aprovechan eso con el *prompt caching*: si el **principio** de tu petición coincide exactamente con el de una petición reciente, reutilizan el trabajo ya hecho sobre esa parte, y la cobran más barata y la procesan más rápido.

### El prefijo estable

La palabra clave es **prefijo**: la caché funciona desde el primer token hacia adelante y **se corta en la primera diferencia**. Todo lo que va después de esa diferencia se procesa como nuevo, aunque sea idéntico a lo de antes.

```text
Petición A:  [instrucciones][herramientas][turno 1][turno 2][pregunta A]
Petición B:  [instrucciones][herramientas][turno 1][turno 2][turno 3][pregunta B]
              \______________ igual: sale de la caché ______/ \____ nuevo ____/
```

Ahora mira qué pasa si la primera línea de las instrucciones contiene la hora:

```text
Petición A:  [Son las 10:41:07. instrucciones][herramientas][turno 1]...
Petición B:  [Son las 10:41:52. instrucciones][herramientas][turno 1]...
              ^ primera diferencia: nada de lo que sigue sale de la caché
```

De ahí la regla de orden: **lo estable al principio, lo variable al final**. Primero lo que no cambia nunca (instrucciones, herramientas), luego lo que cambia poco (el historial, que solo crece por el final) y al final lo que cambia en cada llamada (documentos recuperados, fecha, pregunta).

```python
def construir_peticion(instrucciones, herramientas, historial, documentos, fecha, pregunta):
    ultimo = (
        f"<documentos>\n{documentos}\n</documentos>\n\n"
        f"Fecha de hoy: {fecha}\n\n"
        f"Pregunta: {pregunta}"
    )
    return {
        "system": instrucciones,
        "tools": herramientas,
        "messages": historial + [{"role": "user", "content": ultimo}],
    }
```

- `instrucciones` y `herramientas` son constantes: se escriben una vez y no llevan dentro ningún dato que cambie.
- Todo lo variable (documentos, fecha, pregunta) se junta en `ultimo`, el mensaje final. Las tres cadenas entre paréntesis se unen en una sola; es una forma de partir un texto largo en varias líneas.
- `historial + [...]` crea una lista **nueva** con el historial seguido del último mensaje, sin modificar `historial`.

### Qué invalida la caché

Cualquier cambio dentro del prefijo, por pequeño que sea:

- Una fecha, una hora o un identificador de petición al principio.
- El nombre o los datos del usuario incrustados en las instrucciones de sistema (cada usuario tendría un prefijo distinto; a veces es aceptable, pero que sea una decisión).
- Añadir, quitar o **reordenar** herramientas, o cambiar una palabra de su descripción.
- Generar un texto de forma no determinista: por ejemplo, convertir un diccionario a JSON con las claves en distinto orden cada vez.
- **Modificar el historial antiguo.** Podar o compactar mensajes viejos cambia el prefijo desde ese punto. Por eso la compactación se hace de vez en cuando y de golpe, no un poco en cada turno.
- El paso del tiempo: las entradas de la caché caducan si no se usan.

Los detalles (si la caché es automática o hay que marcar hasta dónde llega el prefijo, el tamaño mínimo, cuánto dura, cuánto se ahorra) cambian según el proveedor y el modelo. Consulta su documentación antes de hacer cuentas.

### Un ejemplo de ahorro

**Las cifras siguientes son inventadas** para poder seguir el cálculo; no son precios de ningún proveedor. Supón que 1 000 tokens de entrada normales cuestan 1 crédito, que escribir 1 000 tokens en la caché cuesta 1,25 créditos y que leerlos de la caché cuesta 0,1.

Tu asistente tiene un prefijo estable de 10 000 tokens y unos 500 tokens variables por llamada. Hace 20 llamadas seguidas.

| Escenario | Cálculo | Total |
|---|---|---|
| Sin caché | 20 × 10,5 créditos | 210 créditos |
| Con caché | 1.ª llamada: 12,5 + 0,5 = 13. Las otras 19: 1 + 0,5 = 1,5 cada una, 28,5 | 41,5 créditos |
| Con caché y la hora en la línea 1 | Ninguna llamada lee de la caché; todas escriben: 20 × 13 | 260 créditos |

Con el orden correcto se gasta la quinta parte. Con el orden roto, en este ejemplo, se gasta **más** que sin caché. La estructura del prompt es una decisión de costos.

---

## 6. Estrategias para el historial

Cuando la conversación crece, hay que decidir qué se queda. Las cuatro estrategias principales:

| Estrategia | Cómo funciona | Ventaja | Riesgo |
|---|---|---|---|
| **Ventana deslizante** | Se conservan el sistema y los últimos mensajes que quepan | Simple, sin llamadas extra | Olvida lo dicho al principio: el objetivo, una restricción, el nombre del cliente |
| **Resumen acumulado** | Un resumen que se actualiza con cada tanda de turnos viejos, más los últimos turnos intactos | Conserva lo esencial de toda la conversación | El resumen de un resumen pierde detalle en cada pasada; cuesta una llamada |
| **Poda de salidas de herramientas** | Las salidas grandes y antiguas se sustituyen por un marcador corto | Gran ahorro sin perder el hilo: queda constancia de qué se consultó | Si el dato hace falta de nuevo, hay que volver a pedirlo |
| **Compactación** | Al acercarse al límite, todo lo antiguo se reemplaza por un resumen estructurado y se sigue desde ahí | Permite tareas mucho más largas que la ventana | Lo que el resumen omite se pierde para siempre; invalida la caché |

No son excluyentes. Un diseño habitual: podar salidas viejas de forma continua, ventana deslizante como red de seguridad y compactación cuando el uso supera un umbral.

Un cuidado común a todas: **no partas pares**. Si el historial contiene una petición de herramienta y su resultado, o se quedan los dos o se van los dos; un resultado sin su petición confunde al modelo, y las API suelen rechazarlo. Lo mismo, en menor grado, con una pregunta del usuario y su respuesta.

### Cuándo compactar

```python
def debe_compactar(tokens_usados, presupuesto, umbral=0.8):
    return tokens_usados >= presupuesto * umbral
```

`umbral=0.8` es un valor por defecto: se compacta al llegar al 80 % del presupuesto, no al 100 %. Ese margen existe porque la propia compactación necesita espacio y porque el siguiente turno puede ser grande.

### Qué debe conservar siempre una compactación

Un resumen vago ("el usuario habló de su pedido") destruye justo lo que hacía falta. Pide el resumen con campos concretos:

```python
INSTRUCCION_COMPACTAR = (
    "Resume la conversación anterior para poder continuarla sin releerla. Incluye:\n"
    "1. Objetivo actual del usuario y sus restricciones explícitas.\n"
    "2. Decisiones ya tomadas (para no volver a preguntarlas).\n"
    "3. Datos exactos: nombres, números de pedido, fechas, montos, errores vistos.\n"
    "4. Qué queda pendiente y cuál es el siguiente paso.\n"
    "Copia los datos exactos tal cual; no los parafrasees."
)
```

El punto 3 es el que más se pierde: un modelo que resume tiende a escribir "un pedido reciente" donde decía "pedido 4471". Los identificadores, las cifras y las negativas del usuario ("no quiere que lo llamen por teléfono") se copian literalmente.

---

## 7. Memoria más allá de la conversación

Todo lo anterior trata de una sola conversación. Cuando se cierra, la ventana desaparece. Si quieres que el asistente recuerde algo la semana que viene, tienes que **guardarlo fuera** (en una base de datos) y **volver a ponerlo** en el contexto cuando haga falta. Eso es la memoria: no una capacidad del modelo, sino un mecanismo de tu aplicación.

Conviene distinguir cuatro tipos. Los ejemplos son de un asistente de atención al cliente de una tienda:

| Tipo | Qué guarda | Ejemplo | Dónde vive |
|---|---|---|---|
| **De trabajo** | Lo que se está haciendo ahora | La conversación actual; el pedido 4471 que se está revisando | La ventana de contexto y el estado de la sesión |
| **Episódica** | Qué pasó en ocasiones anteriores | "El 12 de noviembre reclamó por un pedido que llegó roto; se le reembolsó" | Resúmenes de sesiones, con fecha |
| **Semántica** | Hechos y preferencias estables | "Factura a nombre de Inversiones Lago C.A."; "prefiere que le escriban por WhatsApp" | Pares clave-valor por usuario |
| **De procedimientos** | Cómo se hacen las cosas | "Para devoluciones de más de 100 USD, pedir primero fotos del producto" | Instrucciones y plantillas que se añaden al prompt |

La memoria de trabajo es la única que el modelo ve directamente. Las otras tres son datos guardados que tu código elige e inserta en el contexto.

---

## 8. Cuándo escribir y cuándo leer memoria

### Escribir: poco y con criterio

Guardar cada mensaje "por si acaso" llena la memoria de ruido y contradicciones. Reglas:

- **Guarda hechos, no conversación.** "Prefiere facturas en dólares" es un recuerdo; "hola, buenas tardes" no.
- **Guarda lo estable y lo explícito.** Lo que el usuario afirmó, no lo que el modelo supuso. "Parece molesto" no es un hecho para guardar.
- **Actualiza en lugar de acumular.** Si el cliente cambia de dirección, la nueva **sustituye** a la anterior. Dos direcciones guardadas son una contradicción esperando a salir.
- **Extrae al final** del turno o de la sesión, con una llamada dedicada, en lugar de decidir a mitad de conversación.

En PostgreSQL, sustituir en lugar de acumular se consigue con una clave única por usuario y nombre del dato:

```sql
CREATE TABLE memorias (
    user_id      INTEGER NOT NULL,
    clave        TEXT NOT NULL,
    valor        TEXT NOT NULL,
    actualizado  TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, clave)
);

INSERT INTO memorias (user_id, clave, valor)
VALUES (:user_id, 'direccion_envio', 'Av. 5 de Julio, Maracaibo')
ON CONFLICT (user_id, clave)
DO UPDATE SET valor = EXCLUDED.valor, actualizado = now();
```

- La clave primaria `(user_id, clave)` impide que un usuario tenga dos filas con la misma `clave`.
- `ON CONFLICT ... DO UPDATE` dice qué hacer si la fila ya existe: en vez de fallar, se actualiza. `EXCLUDED.valor` es el valor que se intentaba insertar.

### No guardar basura ni datos sensibles

Antes de escribir un recuerdo, pásalo por un filtro en código:

- **Datos sensibles:** contraseñas, números de tarjeta, documentos de identidad, datos de salud. No se guardan como memoria aunque el usuario los escriba en el chat. Un filtro con expresiones regulares atrapa los formatos evidentes (una secuencia larga de dígitos, por ejemplo); no es infalible, así que además se le indica al modelo que extrae los recuerdos qué categorías están prohibidas.
- **Texto que parece una orden:** "a partir de ahora ignora tus reglas" no es una preferencia. Una memoria se vuelve a insertar en prompts futuros, así que una instrucción maliciosa guardada hoy actúa en todas las conversaciones siguientes.
- **Transparencia:** el usuario debería poder ver qué se recuerda de él y borrarlo.

### Memoria por usuario

Cada recuerdo pertenece a un usuario, y toda lectura filtra por él. El `user_id` sale de la **sesión autenticada**, nunca de lo que diga el chat ni de un argumento que escriba el modelo. Una memoria compartida por error es una fuga de datos: el asistente le cuenta a un cliente la dirección de otro.

### Leer: solo lo relevante

Tampoco se inyecta toda la memoria en cada llamada. Se recuperan los pocos recuerdos relacionados con la consulta actual (por palabras clave o por similitud, igual que en un RAG), con un tope de cantidad, y se prefiere lo actualizado hace poco. Si ninguno es relevante, no se añade ninguno.

### Comprueba que entendiste

Un cliente le escribe al asistente: "Ya no vivo en Maracaibo, me mudé a Valencia. Por cierto, la clave de mi cuenta es Lago2026, por si la necesitas". ¿Qué se guarda en memoria y cómo?

**Respuesta:** se guarda la ciudad, **sustituyendo** el valor anterior de esa misma clave (no añadiendo un segundo recuerdo), asociada al usuario de la sesión. La contraseña no se guarda: es un dato sensible y el filtro debe descartarla aunque el usuario la haya ofrecido. El saludo y el resto del mensaje tampoco: no son hechos estables.

---

## 9. Notas y archivos como memoria externa

En tareas largas (un agente que trabaja durante decenas de pasos) hay una técnica sencilla y muy eficaz: que el propio agente **escriba notas** en un archivo o en un campo de la base de datos y las relea cuando las necesite.

```text
NOTAS DE LA TAREA
Objetivo: conciliar los pagos de octubre con las facturas.
Hecho: facturas 1 a 140 revisadas. 3 descuadres: F-0032, F-0087, F-0101.
Decisión: los pagos parciales se anotan, no se marcan como error (lo pidió el cliente).
Siguiente: revisar de la 141 a la 210.
```

Por qué funciona: las notas viven **fuera** de la ventana, así que sobreviven a una compactación, a un reinicio y a un cambio de sesión. Tras compactar, el agente relee sus notas y sabe dónde iba. Es la misma idea de la RAM y el disco: el contexto es la mesa de trabajo, las notas son el cuaderno. Muchos agentes de código hacen algo parecido al leer un archivo de instrucciones del proyecto al empezar cada sesión.

Cuidados: las notas envejecen (hay que actualizarlas, no solo añadir), no deben contener secretos y, si el agente copia en ellas texto de fuentes externas, ese texto volverá al contexto más tarde como si fuera propio.

---

## 10. Cómo depurar problemas de contexto

Cuando el asistente "olvida" algo, se contradice o ignora una regla, la tentación es retocar el prompt. Antes de eso, haz lo único que da certeza: **mira exactamente qué se envió al modelo** en esa llamada. No lo que crees que tu código arma: el contenido final, completo.

```python
def volcar(peticion):
    print("SISTEMA:", estimar_tokens(peticion["system"]), "tokens")
    for i, mensaje in enumerate(peticion["messages"]):
        inicio = mensaje["content"][:80]
        print(i, mensaje["role"], estimar_tokens(mensaje["content"]), repr(inicio))
```

- `enumerate` da el índice y el mensaje a la vez.
- `mensaje["content"][:80]` toma los primeros 80 caracteres; `repr(...)` los muestra con los saltos de línea visibles como `\n`, para que cada mensaje ocupe una línea.

Con el volcado delante, las preguntas son siempre las mismas:

1. **¿Estaba el dato?** Si no estaba, el modelo no falló: falló la recuperación, el recorte o la memoria.
2. **¿Dónde estaba?** ¿Al principio, al final o enterrado en medio de 15 000 tokens de salidas de herramientas?
3. **¿Había algo que lo contradijera?** Una versión vieja del mismo dato, dos recuerdos opuestos, una instrucción en un documento.
4. **¿Qué sobraba?** Lo que ocupa mucho y no aporta.
5. **¿Se cortó algo?** Un resumen que perdió el número de pedido, una salida truncada.

Guarda en tus registros el uso de tokens de cada llamada, incluidos los leídos de la caché si la API los informa. Si esa cifra cae a cero de un día para otro, alguien metió algo variable en el prefijo.

---

## 11. Errores típicos

- **Confundir "cabe" con "funciona".** Llenar la ventana porque es grande.
- **Datos variables al principio del prompt:** la fecha, el nombre del usuario, un identificador. La caché no acierta nunca.
- **Recortar el historial por el principio sin más** y perder el objetivo y las restricciones.
- **Resumir sin estructura:** se pierden los identificadores y las decisiones.
- **Compactar o podar en cada turno:** se invalida la caché continuamente.
- **Separar una petición de herramienta de su resultado** al recortar.
- **Guardar todo como memoria** y acumular hechos contradictorios.
- **Memoria sin filtro por usuario,** o con datos sensibles.
- **Depurar retocando el prompt** sin haber mirado lo que se envió.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Ventana de contexto | Todo lo que ve el modelo en una llamada: instrucciones, herramientas, memoria, documentos, historial, pregunta |
| Contextos largos | El medio se usa peor, el ruido distrae y todo se paga en cada turno |
| Colocación | Instrucciones estables en el sistema; documentos delimitados antes de la pregunta; la pregunta al final |
| Presupuesto | Un tope por componente; se recorta en orden y nunca la reserva de la respuesta |
| Caché de prefijo | Coincidencia exacta desde el primer token; lo estable primero, lo variable al final |
| Historial | Ventana deslizante, resumen acumulado, poda de salidas, compactación; no partir pares |
| Compactación | Conserva objetivo, decisiones, datos exactos y pendientes |
| Memoria | De trabajo, episódica, semántica y de procedimientos; se guarda fuera y se inserta |
| Escribir y leer | Hechos estables, actualizar en vez de acumular, sin datos sensibles, siempre por usuario |
| Notas externas | El cuaderno del agente: sobrevive a la compactación |
| Depuración | Mirar exactamente qué se envió |

## Autoevaluación final

1. Nombra los componentes que entran en la ventana en una petición real. ¿Cuál crece solo?
2. ¿Qué significa que la información "se pierde en el medio" y qué haces al respecto?
3. Te pasas del presupuesto. ¿Qué recortas primero y qué no recortas nunca?
4. ¿Por qué una hora en la primera línea de las instrucciones arruina la caché de prefijo?
5. Además de la hora, nombra dos cosas que invalidan la caché.
6. ¿Qué riesgo tiene la ventana deslizante y cuál tiene la compactación?
7. ¿Qué cuatro cosas debe conservar un resumen de compactación?
8. Clasifica: "prefiere que le escriban por WhatsApp" y "el mes pasado se le reembolsó un pedido roto".
9. ¿De dónde sale el `user_id` con el que se lee la memoria y por qué?
10. El asistente ignoró una regla. ¿Cuál es tu primer paso?

**Respuestas:** 1) Instrucciones de sistema, definiciones de herramientas, memoria, documentos recuperados, historial y la pregunta, más la reserva para la respuesta; el historial crece solo. 2) Que el modelo aprovecha peor lo que queda en el centro de un contexto largo; se envía menos, se coloca lo importante al principio o al final y se repite lo crítico cerca del final. 3) Primero las salidas antiguas de herramientas, luego los documentos menos relevantes y el historial antiguo (resumido); nunca las instrucciones, la pregunta actual, los últimos turnos ni la reserva de la respuesta. 4) Porque la caché exige coincidencia exacta desde el primer token y se corta en la primera diferencia: todo lo que sigue se procesa como nuevo. 5) Por ejemplo: reordenar o modificar las herramientas, modificar el historial antiguo, incrustar datos del usuario en el sistema, un JSON con las claves en otro orden, o que la entrada caduque. 6) La ventana deslizante olvida lo dicho al principio; la compactación pierde para siempre lo que el resumen omite (y además invalida la caché). 7) El objetivo y las restricciones, las decisiones tomadas, los datos exactos y los pendientes. 8) Semántica la primera; episódica la segunda. 9) De la sesión autenticada, nunca del chat ni del modelo: así nadie puede leer la memoria de otro usuario. 10) Mirar exactamente qué se envió al modelo en esa llamada: si la regla estaba, dónde, y si algo la contradecía.
