# Observabilidad, caching y LLMOps en producción

En software tradicional, un error devuelve un `500 Internal Server Error` con su *stack trace*. En sistemas de IA, **el servicio devuelve `200 OK`, pero la respuesta está mal, tardó 18 segundos o quemó 40 000 tokens en un bucle oculto**. Sin observabilidad específica para LLMs, estás volando a ciegas: no sabes por qué una conversación se sintió lenta, por qué la factura subió o qué cambió entre ayer y hoy.

Este capítulo cubre qué medir en producción, cómo estructurar trazas de agentes y leerlas para encontrar el fallo, cómo evaluar trayectorias completas, cómo usar caché sin romper nada, cómo reaccionar a las caídas de un proveedor y cómo convertir los fallos reales en mejoras permanentes.

---

## 1. Anatomía de una traza (*Trace* y *Spans*)

Una petición del usuario rara vez es una sola llamada al LLM: puede incluir reescritura de consulta, búsqueda vectorial, reranking, varias llamadas a herramientas y la respuesta final. En observabilidad (OpenTelemetry, Langfuse, LangSmith, Arize) esto se modela como un **árbol de spans** dentro de un **trace**. Un span es una unidad de trabajo con inicio, fin, entrada y salida.

```text
Trace: req_7a91 (usuario: u_42, latencia total: 3.42s, costo total: $0.0084)
 ├── Span: rewrite_query        [LLM: mini | 210ms | 180 in / 24 out | $0.0001]
 ├── Span: hybrid_retrieval     [DB: pgvector+BM25 | 35ms | 20 docs]
 ├── Span: rerank               [CrossEncoder | 90ms | top 5 docs]
 ├── Span: tool.estado_pedido   [API | 140ms | status: ok]
 └── Span: final_answer         [LLM: frontier | TTFT: 420ms | total: 2.94s | $0.0083]
```

El árbol importa porque el total no basta: 3,42 s puede estar repartidos entre un reranking lento o un modelo que tardó en arrancar, y son problemas distintos. Qué se guarda en cada span:

- **Identidad y jerarquía:** un `trace_id` común, un `span_id` propio y el `parent_id`. Con eso reconstruyes el árbol y sabes qué llamó a qué.
- **De un span de LLM:** `model`, `prompt_version`, `temperature`, `input_tokens`, `cached_tokens`, `output_tokens`, `cost_usd`, `ttft_ms` (*Time To First Token*) y `latency_ms` total.
- **De un span de herramienta o base de datos:** el nombre, los argumentos (redactados si son sensibles), el resultado (o un resumen), el estado y la latencia.
- **Errores:** cualquier span puede fallar; guarda el mensaje y si el fallo fue transitorio o definitivo.
- **Entrada y salida** de cada paso, con **redacción de datos personales** antes de guardar (sección 5).

> **Regla práctica:** si no puedes responder "¿qué span consumió el tiempo y el dinero de esta petición?", tu traza está incompleta. Los totales son un resumen; el árbol es la evidencia.

---

## 2. Cómo leer una traza para encontrar el paso que falló

La traza no sirve para presumir de dashboards, sino para diagnosticar. Un caso narrado.

Un cliente escribe: "El asistente tardó una eternidad y encima me dio un precio equivocado". Abres la traza de esa petición y lees de arriba abajo:

1. `rewrite_query`: 210 ms, normal.
2. `hybrid_retrieval`: 35 ms, 20 documentos. Normal.
3. `rerank`: 90 ms. Normal.
4. `tool.precio_producto`: **1 800 ms**, y en la salida pone `status: timeout` seguido de un resultado vacío.
5. `final_answer`: 2,9 s, con el aviso de que el modelo **no recibió ningún precio** del catálogo y "recordó" uno.

El diagnóstico se escribe solo: la herramienta de precios se agotó por tiempo (timeout), devolvió vacío y el modelo, sin dato real, inventó el precio. El problema no era el modelo ni el prompt: era una llamada externa lenta que debía tener su propio tiempo máximo y un *fallback* a la base de datos local. Y la respuesta errónea es consecuencia directa, no un misterio.

La forma de leer una traza es siempre la misma:

1. **Localiza el span más lento.** Ahí suele estar la queja de latencia.
2. **Busca los spans con error o con salida vacía.** Ahí está la causa de la respuesta mala.
3. **Sigue el hilo hacia arriba:** ¿el paso que falló recibió lo que necesitaba? Si `final_answer` no tenía el precio, el fallo está en `tool.precio_producto`, no en la redacción.
4. **Comprueba el costo por span** para descartar un bucle o un modelo caro innecesario.

Un mismo síntoma ("respuesta mala") tiene causas distintas según el span que falle: recuperación, herramienta o modelo. Mirar la traza entera evita retocar el prompt para un problema que no era del prompt.

### Comprueba que entendiste

En la traza anterior, el equipo propone subir el `max_tokens` de `final_answer`. ¿Resuelve el problema?

**Respuesta:** No. El fallo está en `tool.precio_producto`, que se agotó por tiempo y devolvió vacío. Subir `max_tokens` no da el precio que faltaba; el modelo seguirá inventando. Lo que hay que arreglar es el tiempo máximo de la herramienta y añadir un *fallback* o una instrucción de "no des precios sin el dato del catálogo".

---

## 3. Las métricas operativas que importan

Las métricas dicen **cuánto** y **cuándo**, y avisan antes de que el cliente se queje.

| Métrica | Qué mide | Por qué importa |
|---|---|---|
| **Latencia p50 / p95 / p99** | Percentiles del tiempo de respuesta. | El **promedio engaña**: un p95 alto significa que 1 de cada 20 usuarios vive una mala experiencia, aunque el promedio se vea bien. |
| **TTFT** | Tiempo hasta el primer token en streaming. | Define la sensación de velocidad (objetivo típico: menos de 800 ms). |
| **Tasa de error** | Porcentaje de peticiones o de *tool calls* que fallan. | Detecta APIs rotas o herramientas mal descritas. |
| **Costo por conversación y por usuario** | Gasto medio por sesión resuelta, no por llamada suelta. | Un modelo barato que necesita cinco reintentos puede salir más caro que uno mejor que acierta. |
| **Tokens de entrada y salida** | Volumen consumido, incluidos los leídos de caché. | Si los tokens de entrada crecen sin que crezca el uso, algo se está acumulando. |
| **Tasa de "no lo sé"** | Cuántas veces el sistema responde que no tiene la información. | Una subida brusca suele indicar un problema de recuperación, no honestidad. |
| **Uso de caché** | Fracción de peticiones servidas por caché. | Mide cuánto ahorras y avisa si un cambio rompe el prefijo. |

### Por qué el promedio engaña

Tienes diez peticiones: nueve tardan 100–200 ms y una tarda 2 000 ms. El promedio es ~326 ms, y parece aceptable. Pero el **p50** (la mediana) es 140 ms y el **p95** es 2 000 ms: ese usuario tardó veinte veces más que la mitad de los demás. En latencia, lo que se recuerda no es la media, son los percentiles altos. Mide **p50** (el caso típico), **p95** (los malos) y **p99** (los muy malos, a menudo los que provocan las quejas).

### Un panel mínimo

No necesitas una suite entera. Un panel útil para empezar tiene: latencia p50 y p95, tasa de error, costo por día, tokens por día, tasa de "no lo sé" y uso de caché. Cuatro o cinco gráficos que alguien mira cada mañana valen más que cincuenta que nadie abre.

---

## 4. Evaluación de trayectorias de agentes a fondo

En un chat simple evalúas `(entrada → salida)`. En un agente, evaluar solo la respuesta final es insuficiente: un agente pudo acertar por suerte tras seis búsquedas inútiles, o llamar a una herramienta prohibida y luego disimular.

Se evalúan **dos cosas**:

- **El resultado final:** ¿la tarea quedó hecha? Compruébalo en el **estado del sistema**, no en el texto. Si el agente dice "pedido cancelado", mira si de verdad lo está en la base de pruebas.
- **La trayectoria:** el camino. Un acierto con mal camino es un sistema frágil que fallará mañana.

La trayectoria se mira en tres niveles:

1. **Selección de herramientas:** ¿llamó a las esperadas, sin omitir las obligatorias ni invocar las prohibidas?
2. **Calidad de argumentos:** ¿pasó filtros y parámetros correctos, con la identidad correcta?
3. **Eficiencia:** ¿resolvió dentro del presupuesto de pasos y tokens, sin vueltas?

Fallos típicos de trayectoria, con ejemplos:

- **Pasos innecesarios:** buscó el mismo pedido tres veces antes de responder. Acertó, pero gastó el triple.
- **Herramienta mal elegida:** usó `buscar_web` cuando existía `consultar_catalogo_interno`; la respuesta puede ser correcta pero la fuente no es fiable.
- **Bucles:** alternó dos llamadas sin progreso hasta agotar el presupuesto. El resultado puede ser un "no pude", pero la causa es un bucle.
- **Herramienta prohibida:** intentó `borrar_usuario` en una tarea de solo lectura.

Evalúa la trayectoria contra una trayectoria esperada o contra reglas: herramientas obligatorias presentes, prohibidas ausentes, número de pasos por debajo del máximo y sin repeticiones exactas. Los fallos de trayectoria encontrados en producción se convierten en casos del conjunto de evaluación (sección 9).

---

## 5. Dónde y qué registrar sin filtrar datos personales

La observabilidad choca con la privacidad: para depurar quieres guardar entradas y salidas completas, pero ahí van datos de personas. El principio es **guardar lo útil y redactar lo sensible**, y a ser posible en el momento de escribir, no después.

- **Redacta en la frontera:** antes de guardar una traza, sustituye por un marcador los campos sensibles (correos, teléfonos, números de tarjeta, documentos de identidad, contraseñas y tokens). Una función que reconoce el **nombre** del campo o patrones evidentes evita fugas accidentales.
- **Minimiza:** no guardes el texto completo si un resumen estructurado basta. Muchas depuraciones solo necesitan el esquema, las longitudes y las métricas, no el contenido literal.
- **Separa:** los datos personales pueden vivir en un almacén con acceso restringido y retención corta, y las métricas agregadas en otro. No todo tiene que estar en el mismo sitio ni durar lo mismo.
- **Define retención:** no conserves trazas para siempre "por si acaso". Un plazo claro y una política de borrado protegen a los usuarios y te protegen a ti.

Las reglas concretas de qué es dato sensible, cómo enmascararlo y qué exige la ley están en `ia-seguridad`; aquí basta con que la redacción sea parte del diseño de la traza, no un parche posterior.

---

## 6. Dos niveles de caché

Una caché guarda un resultado para no volver a calcularlo. En LLMs hay dos niveles, con lógicas muy distintas.

**A. Caché exacto.** La clave es un hash del prompt completo, el modelo y los parámetros. Si la petición es **idéntica**, devuelves la respuesta guardada: costo casi cero y latencia de milisegundos. Perfecto para clasificaciones repetidas, FAQs exactas o extracciones del mismo documento.

**B. Caché semántico.** Calculas el *embedding* de la pregunta y buscas si ya respondiste una pregunta con similitud muy alta (por ejemplo, `>= 0.96`). Sirve para capturar parafraseos: "¿cuánto tarda el envío?" y "¿qué tiempo tarda el envío?". El acierto puede ser alto, pero el **peligro** es real.

- **Nunca uses caché semántico en consultas dependientes del usuario** (`"¿cuál es mi saldo?"`): devolverías el saldo de otra persona.
- **Cuidado con diferencias sutiles:** `"precio plan Pro"` y `"precio plan Enterprise"` pueden tener similitud alta y respuestas opuestas.
- **Un umbral bajo devuelve respuestas a preguntas distintas.** Subirlo reduce el acierto pero también el riesgo; el umbral se calibra con tus propias preguntas.

**Cuándo NO cachear:** datos en tiempo real, respuestas que dependen de la sesión, acciones con efectos (nunca cachees "enviar el correo"), y cualquier cosa donde una respuesta obsoleta sea peor que ninguna. La caché ahorra dinero; una respuesta equivocada cuesta clientes.

---

## 7. Fallbacks y disyuntores entre proveedores

Las APIs de LLMs tienen caídas parciales, picos de latencia y errores `429 Rate Limit` o `529 Overloaded`. Tu cliente de IA debe reaccionar sin que el usuario lo note.

- **Reintentos con espera exponencial y *jitter*** solo en errores **transitorios** (`429`, `5xx`, timeouts), nunca en `400 Bad Request` (reintentar no arregla una petición mal formada).
- **Cadena de *fallback*:** si el proveedor principal falla tras los reintentos, redirige automáticamente a un modelo secundario equivalente **con el mismo esquema de salida**. El usuario no debería notar el cambio.
- **Disyuntor (*circuit breaker*):** tras N fallos seguidos, el disyuntor se **abre** y deja de llamar al proveedor durante un tiempo, para no castigarlo con más carga ni hacer esperar a los usuarios en vano. Pasado el tiempo, se **cierra** (o pasa a semiabierto) y deja pasar un intento de prueba; si funciona, vuelve a la normalidad.
- **Degradación elegante:** si todo falla, responde algo honesto ("estoy teniendo problemas, inténtalo en un momento") en lugar de un error 500 seco.
- **Límites de peticiones:** tanto peticiones por minuto como **tokens o dólares diarios por usuario**, para que un abuso o un bug en el frontend no dispare tu factura.

---

## 8. Control de costos en producción

El costo es una métrica de primera clase, no una sorpresa de fin de mes.

- **Presupuestos por usuario u organización:** un tope de gasto diario o mensual. Al superarlo, degradas a un modelo más barato, limitas el uso o avisas, en vez de seguir gastando.
- **Alertas por umbral:** "gasto del día por encima del doble de la media" o "coste por conversación subió un 40 %". Pocas y accionables.
- **Muestreo del tráfico para evaluar:** no evalúas cada conversación (sería carísimo). Tomas una **muestra** al azar de las trazas de producción y las pasas por tus evaluaciones. Así detectas regresiones con datos reales sin pagar por analizar todo.
- **Presupuestos por tarea:** algunas tareas (un resumen largo, un agente con muchas herramientas) tienen un tope de pasos y de costo; al agotarlo, cierras con un mensaje honesto.

---

## 9. El ciclo de mejora continua (*Data Flywheel*)

El valor real de la observabilidad aparece cuando la conectas con tus evaluaciones:

```text
Producción (trazas + feedback) ──▶ Detectas fallos reales ──▶ Los conviertes en tests (golden set)
               ▲                                                            │
               └────────── Despliegas si pasan los evals ◀── Mejoras prompt / RAG / harness
```

Cada fallo visto en producción (una respuesta mala marcada por el usuario, una traza con un bucle, un caso de "no lo sé" que no debía serlo) se convierte en un **caso permanente de tu conjunto de evaluación**. A partir de ahí, la mejora es medible: si el caso pasa, el fallo no vuelve; si el número de la suite sube, mejoraste de verdad. Cómo construir ese conjunto, calibrar un juez y comparar versiones está en `ia-evals-seguridad`.

---

## 10. Errores típicos

- **No instrumentar nada** y depurar por intuición.
- **Mirar solo el promedio** de latencia y no los percentiles.
- **Registrar entradas y salidas crudas** con datos personales.
- **Caché semántico en consultas por usuario** o con umbral bajo.
- **Reintentar errores `400`** o reintentar sin espera.
- **Fallback sin el mismo esquema de salida**, que rompe el parseo.
- **Sin límites por usuario**, a merced de un abuso o un bug.
- **Evaluar la respuesta del agente y no su trayectoria.**
- **No convertir los fallos de producción en casos de evaluación.**

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Traza | Árbol de spans con entrada, salida, tokens, latencia, costo, modelo y errores |
| Leer una traza | Span más lento, spans con error o vacío, y seguir el hilo hacia arriba |
| Métricas | Percentiles (el promedio engaña), tasa de error, costo por conversación, tokens, "no lo sé", caché |
| Trayectorias | Resultado final en el estado del sistema + camino: herramientas, argumentos y eficiencia |
| Privacidad | Redactar en la frontera, minimizar, separar y definir retención |
| Caché | Exacto (idéntico) y semántico (parafraseos); peligros y cuándo no cachear |
| Resiliencia | Reintentos con backoff, fallback con mismo esquema, disyuntor y límites |
| Costos | Presupuestos por usuario, alertas, muestreo del tráfico |
| Flywheel | Cada fallo real se convierte en un caso del conjunto de evaluación |

## Autoevaluación final

1. ¿Qué guarda un span de LLM y por qué el árbol de spans es más útil que el total?
2. Una respuesta salió mal y lenta. ¿Qué dos cosas buscas primero en la traza?
3. Diez peticiones: nueve de ~150 ms y una de 2 000 ms. ¿Por qué el promedio miente y qué miras?
4. ¿Qué diferencia hay entre evaluar el resultado final y evaluar la trayectoria de un agente?
5. ¿Por qué es peligroso el caché semántico en consultas por usuario?
6. ¿Cuándo se abre y cuándo se cierra un disyuntor?
7. ¿Por qué no se evalúan todas las conversaciones de producción?
8. ¿Qué haces con un fallo detectado en producción?

**Respuestas:** 1) Modelo, versión de prompt, tokens (entrada/salida/caché), costo, TTFT y latencia total; el árbol muestra qué paso consumió el tiempo y el dinero. 2) El span más lento y los spans con error o salida vacía, y sigues el hilo hacia arriba para ver qué paso faltó. 3) Porque el promedio (~326 ms) esconde que 1 de cada 20 usuarios espera 2 000 ms; se miran p50 y p95 (y p99). 4) El resultado se comprueba en el estado del sistema; la trayectoria mira las herramientas usadas, los argumentos y la eficiencia, y detecta aciertos frágiles o caros. 5) Porque una pregunta parecida de otro usuario podría recibir la respuesta privada del primero. 6) Se abre tras N fallos seguidos para no seguir castigando al proveedor; se cierra (o pasa a semiabierto) pasado un tiempo, con un intento de prueba. 7) Porque evaluarlas todas costaría tanto como generarlas; se toma una muestra al azar. 8) Convertirlo en un caso del conjunto de evaluación, para que no vuelva a ocurrir y para medir si la mejora funciona.
