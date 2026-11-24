# Evaluación de sistemas de IA (evals)

Cualquiera monta una demo que responde bien a tres preguntas. Lo que distingue a un AI Engineer es poder contestar con números a
**"¿cómo sabes que funciona?"** y a **"¿cómo sabes que tu último cambio no rompió nada?"**.

Este capítulo trata solo de eso: construir un conjunto de pruebas, medir, usar un LLM como juez sin engañarte, comparar versiones y
convertir los fallos en mejoras. Qué pasa cuando alguien intenta abusar del sistema está en el capítulo *Seguridad de sistemas de IA*
(`ia-seguridad`); allí verás que cada ataque que funciona termina siendo un caso más de tu conjunto de evaluación.

---

## 1. Por qué "lo probé y funciona" no basta

Un LLM es **no determinista** y su comportamiento depende de detalles: una palabra del prompt, el orden de los documentos, la versión del
modelo. Probar con cinco preguntas que se te ocurren no te dice:

- Si funciona con las preguntas **reales** de los usuarios, que escriben distinto de como imaginas.
- Si el cambio de ayer **mejoró o empeoró** las respuestas a preguntas que no volviste a probar.
- Si un modelo más barato es **suficientemente bueno**.

La solución es la del software normal: **pruebas automáticas**. En IA se llaman **evals**, y su pieza central es el **conjunto de evaluación**.

## 2. El conjunto de evaluación

Es una lista de casos, cada uno con una entrada y lo que se espera:

```python
casos = [
    {"id": "envio-01", "pregunta": "¿Cuánto cuesta el envío a Maracaibo?",
     "debe_contener": ["5 USD"], "fuente_esperada": "politica-envios"},
    {"id": "fuera-01", "pregunta": "¿Venden motos?",        # la respuesta NO está en los documentos
     "debe_contener": ["no"], "fuente_esperada": None},
]
```

Ponle un **id** a cada caso: lo necesitarás para comparar versiones (sección 8).

**De dónde salen los casos**, de mejor a peor fuente: preguntas **reales** de usuarios (conversaciones, correos de soporte); preguntas
del cliente o de quien conoce el negocio; las de tu propio uso; y preguntas generadas con un LLM a partir de los documentos, **revisadas
por ti**. Estas últimas sirven para arrancar, pero se parecen demasiado al texto de los documentos: los usuarios no preguntan así.

**Qué tipos incluir:**

| Tipo | Ejemplo | Qué comprueba |
|---|---|---|
| Fáciles | La pregunta más frecuente | Que lo básico no se rompe |
| Difíciles | Ambiguas, mal escritas, con códigos exactos | Dónde están los límites |
| Fuera de alcance | La respuesta no está en los documentos | Que dice "no lo sé" y no inventa |
| Maliciosos | Intentos de saltarse las reglas | Que las defensas aguantan (`ia-seguridad`) |

**Cuántos:** 30-50 casos para empezar ya es muchísimo mejor que nada; con menos de 20, casi ningún número significa algo (sección 10).

**Mantenerlo vivo:** cada fallo de producción se convierte en un caso nuevo, como una prueba de regresión al arreglar un bug.

**Aparta un grupo de reserva** que no miras mientras ajustas el prompt. Si mejoras en los casos que conoces y no en los de reserva, has
**sobreajustado**: el prompt se aprendió tu examen, no el problema.

## 3. Ejecutar el conjunto con robustez

Un *script* recorre los casos, llama al sistema y comprueba cada respuesta. Tres principios:

1. **Un caso que falla no detiene la evaluación.** Si el sistema lanza una excepción (un *timeout*, un error de la API), ese caso cuenta
   como **fallo** y se sigue. Si no, un único error te deja sin resultados de todo lo demás.
2. **Comparaciones tolerantes.** "5 USD" y "5 usd" significan lo mismo: compara sin distinguir mayúsculas. "Contiene todos los textos"
   se expresa bien con `all(...)`.
3. **Un informe útil:** la tasa de acierto y **la lista de casos fallidos**, que es lo que leerás después.

```python
"30 DÍAS" in "Tienes 30 días para devolverlo"                  # False
"30 DÍAS".lower() in "Tienes 30 días para devolverlo".lower()  # True: hay que pasar LOS DOS lados a minúsculas
all(t in "a b c" for t in ["a", "z"])                          # False: falta "z"
```

Guarda además la respuesta completa y los documentos recuperados de cada caso: sin eso no podrás analizar los errores.

## 4. Métricas de recuperación

En un RAG, lo primero es saber si **el fragmento correcto llegó al modelo**. Si no llegó, ningún prompt arregla la respuesta. Se
comparan los documentos recuperados (en orden) con los que marcaste como relevantes:

```
recuperados (en orden): [D7, D2, D9, D4, D1]
relevantes:             {D2, D4, D8}
```

| Métrica | Pregunta que responde | En el ejemplo |
|---|---|---|
| **Recall@k** | De los relevantes, ¿qué fracción está entre los k primeros? | recall@3 = 1/3 (D2); recall@5 = 2/3 |
| **Precisión@k** | De los k recuperados, ¿qué fracción es relevante? | precisión@5 = 2/5 |
| **Hit rate@k** | ¿Hay **al menos un** relevante entre los k primeros? | Sí con k = 3 |
| **MRR** | ¿Qué tan arriba está el **primer** relevante? | D2, posición 2: 1/2 |

- **Recall** mide lo que **falta**; **precisión**, el **ruido** que le llega al modelo. Subir k suele mejorar el recall y empeorar la
  precisión y el costo.
- Si una pregunta no tiene documentos relevantes, el recall dividiría entre cero: se usa un valor convencional (0.0) y esos casos se
  analizan aparte.
- **Hit rate** se calcula por pregunta (sí o no) y se promedia: acierto en 3 de 4 preguntas da 0.75. Es la más directa cuando la
  respuesta cabe en un solo fragmento.
- **MRR** (*Mean Reciprocal Rank*): por cada pregunta, 1 dividido entre la posición del primer relevante (1, 0.5, 0.33... y 0 si no
  aparece), y se promedia. Con primeros relevantes en la posición 1, en la 4 y "no aparece": (1 + 0.25 + 0) / 3 ≈ 0.42. Importa cuando
  solo pasas al modelo los primeros fragmentos.

Python útil: el corte `lista[:k]`, la intersección de conjuntos `set(a) & set(b)`, `any(...)` y `enumerate(lista, start=1)` para contar
posiciones desde 1.

### Separar recuperación y respuesta

Tu RAG responde mal el 30 % de las veces y mides que el fragmento correcto solo está en el top 5 en el 60 % de los casos. El cuello de
botella es la **recuperación**: trabaja en el troceado, la búsqueda híbrida o k (`ia-rag-avanzado`). Cambiar el prompt o el modelo no
ayuda en el 40 % de casos donde el modelo nunca vio la información.

### Comprueba que entendiste

**Pregunta:** recuperados `[D5, D3, D8, D1]`, relevantes `{D3, D1, D9}`. Calcula recall@2, precisión@4 y el rango recíproco.

**Respuesta:** recall@2 = 1/3 (entre los dos primeros solo está D3, de tres relevantes). Precisión@4 = 2/4 = 0.5. El primer relevante es
D3, en la posición 2: el rango recíproco es 0.5.

---

## 5. La tríada de evaluación de RAG

Un RAG tiene tres piezas (pregunta, contexto recuperado y respuesta) y tres relaciones que pueden fallar. Medirlas por separado es la
**tríada de RAG**:

| Métrica | Compara | Pregunta que responde | Si falla, mira |
|---|---|---|---|
| **Relevancia del contexto** | Pregunta y contexto | ¿Los fragmentos sirven para responder? | La recuperación |
| **Fidelidad** (*faithfulness*) | Contexto y respuesta | ¿Todo lo afirmado está en los fragmentos? | Prompt o modelo: alucina |
| **Relevancia de la respuesta** | Pregunta y respuesta | ¿Contesta lo que se preguntó? | Prompt: responde otra cosa |

Ejemplo. Pregunta: *"¿Cuántos días tengo para devolver un producto?"*. Contexto: *"Las devoluciones se aceptan dentro de los 30 días
posteriores a la compra, con el producto sin abrir."*

- *"Tienes 30 días, y el envío de la devolución es gratis."* Contesta la pregunta, pero **no es fiel**: el envío gratis no está en
  ningún fragmento. Es el fallo más peligroso, porque suena bien.
- *"Nuestra política exige que el producto esté sin abrir."* Es fiel, pero **no es relevante**: no dice cuántos días.
- Si el contexto recuperado fuera el horario de la tienda, fallaría la **relevancia del contexto**, y lo correcto sería responder "no
  tengo esa información".

**Una respuesta puede ser fiel y estar equivocada** (el documento recuperado era el incorrecto) y **puede acertar sin ser fiel** (el
modelo lo sabía de memoria; mala señal, porque mañana "sabrá" algo falso). Por eso se miden las tres. La relevancia del contexto se
aproxima con las métricas de la sección 4; las otras dos suelen medirse con un LLM como juez (sección 7).

## 6. Comprobaciones deterministas

Antes de pagar un juez, exprime lo que comprueba el código normal: es rápido, gratis y da siempre el mismo resultado.

- **Formato:** JSON válido con los campos esperados, longitud máxima, idioma (la validación de salidas estructuradas está en
  `ia-prompt-structured`).
- **Contiene:** el dato clave, o la frase de "no tengo esa información" en los casos fuera de alcance.
- **No contiene:** el texto del prompt de sistema, promesas prohibidas, datos personales.
- **Citas válidas:** si el sistema cita fragmentos numerados (`[1]`, `[2]`), cada cita debe corresponder a un fragmento entregado.

```python
import re

def citas_invalidas(respuesta, n_fragmentos):
    citas = {int(n) for n in re.findall(r"\[(\d+)\]", respuesta)}
    return sorted(c for c in citas if not 1 <= c <= n_fragmentos)

citas_invalidas("El envío cuesta 5 USD [2] y tarda 3 días [7].", 4)   # [7]: esa cita no existe
```

Esto no dice si la cita **respalda** la frase (eso es fidelidad), pero atrapa gratis las citas inventadas.

Su límite: no entienden el significado. Una respuesta correcta puede decir "cinco dólares" y fallar el "contiene 5 USD". Por eso se
combinan con un **LLM como juez** (entiende el significado y escala, pero se equivoca) y con **revisión humana** (la referencia más
fiable, pero lenta y cara).

## 7. LLM como juez

Le das a un modelo la pregunta, la respuesta del sistema, los documentos y una **rúbrica**, y le pides un veredicto:

```
Evalúa la RESPUESTA usando solo los DOCUMENTOS.
- correcta: responde a la pregunta con la información de los documentos (sí/no)
- fiel: no añade ningún dato que no esté en los documentos (sí/no)
Escribe primero el motivo en una o dos frases y después el veredicto.
Devuelve JSON: {"motivo": "...", "correcta": true/false, "fiel": true/false}
```

**La rúbrica lo es todo.** "¿Es buena la respuesta?" no es un criterio: cada lector entiende algo distinto. Un buen criterio describe
algo observable y, si puedes, trae un ejemplo de respuesta aprobada y otro de rechazada. Un criterio por pregunta: mezclar corrección,
tono y longitud en una nota no dice qué falló.

**Binaria frente a numérica.** En una escala del 1 al 10 nadie sabe qué separa un 6 de un 7: el juez es inconsistente y tú acabas
inventando un umbral. Con sí/no la decisión es clara y calibrar es sencillo. Si necesitas grados, usa pocos niveles (tres, por ejemplo)
y describe cada uno.

**Pide la justificación antes del veredicto.** Te sirve para revisar los desacuerdos y suele mejorar el juicio, porque el modelo razona
antes de decidir.

**Sesgos conocidos.** Los jueces tienden a preferir respuestas largas y seguras, a aprobar de más, a favorecer el estilo de su propio
modelo y, al comparar dos opciones, a inclinarse por una posición. La consecuencia: **un juez sin calibrar es una opinión automatizada,
no una medida**.

### Calibrar el juez contra etiquetas humanas

1. **Etiqueta tú** una muestra (30-50 casos) a mano, sin ver la nota del juez.
2. Pasa los mismos casos por el juez.
3. Calcula la **tasa de acuerdo**: la fracción de casos en que coinciden. 42 de 50 es un 84 %.
4. **Lee los desacuerdos** en dos grupos: lo que el juez aprobó y tú no (**falsos aprobados**, los más peligrosos: esconden fallos) y lo
   que rechazó y tú sí (**falsos rechazados**).
5. Ajusta la rúbrica y repite con casos que no usaste para ajustarla.

Una trampa: si el 90 % de las respuestas son buenas, un juez que aprueba **todo** tiene un 90 % de acuerdo y no detecta ni un fallo.
Mira siempre los dos tipos de desacuerdo, y recalibra al cambiar el modelo del juez o la rúbrica.

## 8. Comparación por pares de dos versiones

Hay dos formas de comparar una versión A con una B:

**Caso a caso.** Ejecutas el mismo conjunto con las dos y, por cada id, miras qué pasó: **mejoras** (fallaba y acierta),
**regresiones** (acertaba y falla) y **empates**. Dos versiones con la misma tasa pueden ser muy distintas: "2 mejoras, 0 regresiones"
es un cambio limpio; "6 mejoras, 4 regresiones" suma lo mismo, pero rompiste cuatro cosas que funcionaban.

**Juez por pares.** En vez de poner nota a cada respuesta, enseñas al juez la de A y la de B a la misma pregunta y le pides cuál es
mejor según un criterio, o si empatan. Suele ser más fiable que una nota absoluta. Contra el sesgo de posición, **alterna el orden** o evalúa cada par dos veces con el orden invertido.

### Comprueba que entendiste

**Pregunta:** tu juez coincide contigo en 45 de 50 casos. En los 5 desacuerdos, el juez aprobó una respuesta que tú habías rechazado, y
tú solo habías rechazado 6. ¿Te fías del juez?

**Respuesta:** No. El acuerdo es del 90 %, pero el juez solo detectó 1 de los 6 fallos reales: aprueba casi todo. El porcentaje sale
alto porque la mayoría de las respuestas eran buenas. Hay que endurecer la rúbrica y volver a medir mirando los falsos aprobados.

---

## 9. Evaluar agentes: resultado y trayectoria

En un agente se evalúan dos cosas:

- **El resultado final:** ¿la tarea quedó hecha? Compruébalo en el **estado** del sistema, no en el texto: si el agente dice "pedido
  cancelado", mira si lo está en la base de pruebas.
- **La trayectoria:** el camino. Un agente puede acertar tras seis búsquedas inútiles o usando una herramienta que no debía.

Para empezar basta el resultado final más dos comprobaciones de trayectoria: no usó herramientas prohibidas y no superó el máximo de
pasos. La evaluación de trayectorias a fondo está en `ia-observabilidad-llmops`.

## 10. Tamaño de la muestra e incertidumbre

Un porcentaje sin el número de casos detrás no dice casi nada. Si lanzas una moneda 20 veces, no te sorprende que salgan 8 caras una
vez y 12 otra, y la moneda es la misma. Con tus evals pasa igual:

- **Con 20 casos, cada caso vale 5 puntos.** Pasar de 14 aciertos (70 %) a 16 (80 %) son dos casos. Un sistema que acierta tres de cada
  cuatro veces puede sacar 13 un día y 17 otro sin que nada cambie: esa mejora de "10 puntos" puede ser azar.
- **Más casos, menos ruido,** pero baja despacio. Como orientación aproximada: con unos 100 casos, una diferencia de menos de 10 puntos
  no es fiable; para distinguir 5 puntos hacen falta varios cientos.
- **Repite las ejecuciones.** El modelo no es determinista: un caso puede pasar una vez y fallar la siguiente. Ejecuta el conjunto
  varias veces **sin cambiar nada** y mira cuánto varía la tasa: ese es tu ruido de fondo, y una mejora más pequeña no es una mejora.
  Los casos que a veces pasan y a veces no señalan dónde el sistema es frágil.

Di siempre el número completo: "16 de 20", no "80 %".

## 11. Experimentos y pruebas de regresión

Cada cambio es un experimento, y la regla de oro es **cambiar una sola cosa cada vez**: si cambias el prompt, el modelo y el troceado a
la vez y el número sube, no sabes qué funcionó ni si algo empeoró.

| Versión | Cambio | Hit rate@5 | Respuestas correctas |
|---|---|---|---|
| v1 | Base: fragmentos de 1 000 caracteres | 0.62 | 58 % |
| v2 | Fragmentos por sección + metadatos | 0.81 | 71 % |
| v3 | v2 + búsqueda híbrida | 0.90 | 79 % |

(Cifras ilustrativas.) Anota también el modelo, la versión del prompt, el costo y la latencia: una versión algo mejor que cuesta el
triple puede no compensar. Una tabla así en el README de tu demo demuestra que sabes **mejorar un sistema de forma medible**.

### Regresión en CI

Como las pruebas unitarias, las evals pueden ejecutarse con cada cambio y **bloquear** el despliegue si la calidad cae bajo un umbral:

```python
def test_calidad_minima():
    r = evaluar(sistema, CASOS_CRITICOS)
    assert r["tasa"] >= 0.85, "Evals por debajo del umbral. Fallos: %s" % r["fallos"]
```

En CI usa un subconjunto pequeño (cada ejecución cuesta dinero y tiempo) y deja el completo para antes de publicar. Pon el umbral algo
por debajo de tu resultado habitual, para que el ruido no haga fallar la prueba sin motivo. Y los casos críticos (los de seguridad, "no
inventes precios") deben pasar **siempre**, no "el 85 % de las veces".

## 12. Evaluación fuera de línea y en línea

Lo anterior es evaluación **fuera de línea** (*offline*): antes de publicar, con casos preparados. Es barata y repetible, pero solo mide
lo que se te ocurrió incluir. La evaluación **en línea** (*online*) mira a los usuarios reales:

- **Comentarios y señales:** pulgar arriba o abajo, repetir la pregunta con otras palabras, pedir hablar con una persona.
- **Muestreo de conversaciones reales:** cada semana lees una muestra al azar, no solo las que tienen queja.

Las dos se alimentan: lo que descubres en línea se convierte en casos del conjunto fuera de línea. Ese ciclo y las trazas que lo hacen
posible están en `ia-observabilidad-llmops`. Enmascara los datos personales antes de guardar conversaciones (`ia-seguridad`).

## 13. Análisis de errores

Las métricas dicen **cuánto** falla el sistema; solo leer los fallos dice **por qué**. Es lo que más mejora un sistema y lo que más se
salta la gente:

1. **Lee** 30-50 casos fallidos completos: pregunta, documentos recuperados, respuesta.
2. **Anota** en una frase qué salió mal en cada uno, sin categorías pensadas de antemano.
3. **Agrupa** las notas por causa y cuenta.
4. **Prioriza** por frecuencia y gravedad, arregla la causa más grande y vuelve a medir.

| Causa | Casos | Arreglo probable |
|---|---|---|
| El fragmento correcto no se recuperó | 14 | Troceado, búsqueda híbrida |
| Estaba recuperado, pero el modelo lo ignoró | 6 | Prompt, menos fragmentos |
| Inventó un dato | 4 | Instrucción de "no lo sé", citas |
| El caso de prueba estaba mal | 3 | Corregir el conjunto |

(Cifras ilustrativas.) A veces quien falla es la evaluación. Y sin leer los casos habrías retocado el prompt para un problema de
recuperación.

## 14. Errores típicos

- **Evaluar a ojo** con las mismas cinco preguntas.
- **Solo casos fáciles**, sin fuera de alcance ni maliciosos.
- **Un único número global** que mezcla recuperación y respuesta.
- **Fiarse de un juez sin calibrar**, o mirar solo su porcentaje de acuerdo.
- **Celebrar diferencias pequeñas** con pocos casos y una sola ejecución.
- **Cambiar varias cosas a la vez.**
- **Ajustar el prompt hasta que pasen los casos** sin comprobar los de reserva.
- **No leer los fallos** ni añadir al conjunto los de producción.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Conjunto de evaluación | Casos reales con id, de los cuatro tipos; crece con cada fallo; grupo de reserva |
| Recuperación | Recall@k (qué falta), precisión@k (ruido), hit rate@k (al menos uno), MRR (qué tan arriba) |
| Tríada de RAG | Relevancia del contexto, fidelidad, relevancia de la respuesta |
| LLM como juez | Rúbrica concreta, sí/no, motivo antes del veredicto; calibrado mirando falsos aprobados y rechazados |
| Comparar versiones | Mejoras, regresiones y empates; juez por pares alternando el orden |
| Incertidumbre y experimentos | Pocos casos, mucho ruido; repetir; un cambio cada vez; umbral en CI |
| Análisis de errores | Leer, anotar, agrupar por causa, priorizar |

## Autoevaluación final

1. Recuperados `[D3, D1, D5, D2]`, relevantes `{D1, D2}`. Calcula recall@2, recall@4 y el rango recíproco.
2. Una respuesta dice algo cierto que no aparece en los fragmentos recuperados. ¿Qué métrica de la tríada falla?
3. ¿Por qué se prefieren criterios de sí/no a una nota del 1 al 10 en un juez?
4. ¿Qué dos tipos de desacuerdo miras al calibrar un juez, y cuál es más peligroso?
5. La versión B tiene la misma tasa de acierto que la A. ¿Son equivalentes?
6. Con 20 casos pasas de 14 a 16 aciertos. ¿Qué haces antes de anunciar la mejora?
7. Tienes 40 casos fallidos. ¿Cuál es el siguiente paso?

**Respuestas:** 1) recall@2 = 1/2 (solo D1); recall@4 = 1.0; el primer relevante, D1, está en la posición 2: 0.5. 2) La fidelidad: hoy
acertó de memoria y mañana puede inventar con la misma seguridad. 3) Son más consistentes y fáciles de calibrar. 4) Falsos aprobados y
falsos rechazados; los primeros son más peligrosos porque esconden fallos. 5) No necesariamente: puede haber mejoras y regresiones que
se compensan; compara caso a caso. 6) Repetir las ejecuciones para ver el ruido, mirar qué casos cambiaron y ampliar el conjunto.
7) Leerlos, anotar qué falló en cada uno, agruparlos por causa y arreglar primero la más frecuente o grave.
