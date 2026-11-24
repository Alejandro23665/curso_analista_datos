# RAG de producción: búsqueda híbrida, reranking y citas

Un RAG básico (partir un texto cada 500 caracteres, calcular embeddings y pasar los 3 fragmentos más cercanos al LLM) se programa en una tarde y **falla en cuanto lo pones frente a usuarios reales**.

Cuando responde mal, se suele culpar al modelo. Muy a menudo el fallo está antes, en la **recuperación** (*retrieval*): el documento correcto estaba en tu base de datos, pero no llegó al modelo, o llegó cortado, sin su título ni su tabla. Ningún prompt arregla un fragmento que no llegó.

En *IA generativa aplicada: LLMs, embeddings y RAG* construiste la versión básica. Este capítulo no la repite: añade las técnicas que convierten ese prototipo en un sistema fiable.

---

## 1. Por qué falla el RAG ingenuo

Cada fallo tiene un síntoma observable, una causa y un arreglo. Esta tabla es tu guía de diagnóstico:

| Síntoma | Causa | Arreglo |
|---|---|---|
| Responde "cuesta 5 USD" sin que se sepa de qué producto | El fragmento perdió su título al trocear | Troceado por estructura y contextual (sección 2) |
| No encuentra `ERR-4092` aunque está en el manual | Los embeddings captan significado, no cadenas exactas | Búsqueda léxica e híbrida (secciones 3 y 4) |
| A "¿y cuánto cuesta ese?" le devuelve fragmentos al azar | Se buscó la pregunta tal cual, sin el historial | Reescritura de la consulta (sección 7) |
| Un empleado ve datos de otro departamento | Los permisos se dejaron en manos del modelo | Filtro antes de buscar (sección 5) |
| El fragmento correcto queda en el puesto 8 y solo pasas 5 | El orden de la primera búsqueda es aproximado | Reranking (sección 6) |
| Mezcla datos correctos con otros que no vienen al caso | Demasiados fragmentos en el contexto | Menos y mejor elegidos (secciones 6 y 9) |
| Inventa cuando la respuesta no está en los documentos | Nada comprueba la falta de evidencia | Abstención y citas verificadas (secciones 10 y 11) |

Solo la última fila se arregla, en parte, con el prompt. Las demás se arreglan **antes** de llamar al modelo.

---

## 2. Ingesta y troceado

La **ingesta** es todo lo que ocurre desde que recibes un documento hasta que sus fragmentos quedan guardados: extraer el texto, trocearlo, enriquecerlo, calcular embeddings y guardar. Lo que se rompe aquí no se recupera después.

### Trocear por estructura

Ya sabes cortar por tamaño con solapamiento. El paso siguiente es **respetar la estructura**: primero se divide por títulos (`#`, `##`), luego por párrafos, y solo si un párrafo sigue siendo demasiado largo se corta por frases. El solapamiento queda para esos cortes forzados; entre dos secciones no hace falta, porque el corte coincide con un cambio de tema. Una **tabla** se guarda entera: media tabla sin su fila de encabezados no significa nada.

### Troceado contextual

Mira este fragmento suelto:

```text
El plazo es de 30 días desde la entrega.
```

¿El plazo de qué? ¿De devolución, de garantía, de pago? Su embedding tampoco lo sabe. El **troceado contextual** antepone a cada fragmento una frase que lo sitúa en el documento, **antes** de calcular el embedding:

```python
def con_contexto(fragmento):
    partes = [fragmento["documento"]] + fragmento["secciones"]
    ruta = " > ".join(partes)
    return f"{ruta}\n{fragmento['texto']}"
```

- `[fragmento["documento"]]` es una lista de un solo elemento; sumada a `fragmento["secciones"]` (otra lista) da el título del documento seguido de sus secciones.
- `" > ".join(partes)` une los elementos en un texto, separados por ` > `.
- La f-string devuelve la ruta, un salto de línea y el texto original.

```text
Política de devoluciones 2026 > Productos electrónicos > Plazos
El plazo es de 30 días desde la entrega.
```

Ahora una búsqueda de "devolver un televisor" tiene de dónde agarrarse. Hay una variante más potente: pedirle a un modelo, durante la ingesta, que escriba una o dos frases que sitúen el fragmento dentro del documento completo. Da mejor contexto, pero cuesta una llamada por fragmento. Empieza por la ruta de títulos: es gratis.

### Hijos pequeños, padre grande

Un fragmento pequeño se encuentra con precisión, pero da poco contexto al modelo. La técnica *parent-document* separa las dos funciones: **indexas** fragmentos pequeños y, cuando uno resulta elegido, **entregas** la sección completa a la que pertenece. Basta con guardar en cada hijo el identificador de su padre.

### Metadatos

Junto a cada fragmento guarda lo que necesitarás para filtrar, citar y actualizar: `doc_id`, `titulo`, `seccion`, `fecha`, `vigente` y los `grupos` que pueden verlo. Un metadato que no guardaste en la ingesta no existe a la hora de buscar.

---

## 3. Búsqueda léxica: BM25

La búsqueda vectorial encuentra por significado. La **búsqueda léxica** encuentra por **palabras**: puntúa cada fragmento según las palabras de la consulta que contiene. El algoritmo estándar se llama **BM25**, y su intuición cabe en tres ideas.

**1. Frecuencia del término.** Si la palabra aparece más veces en el fragmento, puntúa más, pero con **rendimientos decrecientes**. Con un valor habitual de los parámetros, una aparición aporta 1,0; dos, 1,38; diez, 1,96; y nunca se pasa de 2,2. Repetir una palabra cien veces no gana la búsqueda.

**2. Rareza del término.** Una palabra presente en casi todos los fragmentos no distingue a ninguno; una que aparece en uno solo lo señala. Esa rareza se mide con el **IDF** (*inverse document frequency*). En su versión más simple:

```text
idf(palabra) = ln(N / n)      N = total de fragmentos, n = fragmentos que contienen la palabra
```

Un ejemplo con 4 fragmentos y la consulta `envio ERR-4092`:

```text
F1: El envio nacional tarda 3 dias
F2: El envio internacional tarda 10 dias
F3: Si el envio falla con ERR-4092 revisa la direccion
F4: Costo del envio: gratis desde 50 USD
```

- `envio` está en los 4: `ln(4 / 4) = 0`. No ayuda a elegir.
- `ERR-4092` está en 1: `ln(4 / 1) ≈ 1,39`. Todo el puntaje viene de aquí.

F3 obtiene 1,39 y los demás 0. La búsqueda léxica acierta sin entender qué es un envío: le basta con que el código sea raro y coincida.

**3. Longitud del fragmento.** Una mención de "reembolso" en un fragmento de 20 palabras pesa más que en uno de 400: en el corto es buena parte del contenido; en el largo puede ser un comentario de paso. BM25 compara cada fragmento con la longitud media y penaliza a los largos.

No necesitas programar BM25: los motores de búsqueda y varias bases vectoriales lo traen incorporado, y PostgreSQL tiene búsqueda de texto completo (`tsvector`) con su propia función de relevancia, que no es BM25 exactamente pero cumple el mismo papel.

### Cuándo gana a la vectorial

| Consulta | Gana | Por qué |
|---|---|---|
| `ERR-4092`, `SKU-8841`, "pedido 4471" | Léxica | Códigos y números: o coinciden o no |
| "Ley 14.220", "Dra. Urdaneta" | Léxica | Nombres propios y referencias exactas |
| "SLA", siglas internas | Léxica | El modelo de embeddings quizá nunca vio esa sigla |
| "anular mi compra" (el documento dice "cancelar pedido") | Vectorial | Sinónimos: no comparten ninguna palabra |

La léxica tiene sus puntos ciegos: no sabe de sinónimos y sufre con erratas, plurales y tildes (por eso se normaliza el texto). Ninguna de las dos basta sola.

---

## 4. Búsqueda híbrida y fusión RRF

La **búsqueda híbrida** ejecuta las dos búsquedas y combina sus resultados. El problema es cómo: BM25 da puntajes sin techo (14,2 por ejemplo) y la similitud coseno vive entre -1 y 1. Sumarlos sería sumar metros con kilos.

**Reciprocal Rank Fusion (RRF)** lo evita usando solo las **posiciones**:

```text
puntaje_RRF(doc) = suma, por cada lista donde aparece, de  1 / (k + posición)      (k suele ser 60)
```

### Un ejemplo calculado

```text
Léxica:     1.º D3    2.º D1    3.º D7
Vectorial:  1.º D1    2.º D5    3.º D3
```

Con `k = 60`:

| Documento | Léxica | Vectorial | Total |
|---|---|---|---|
| D1 | 2.º: 1/62 = 0,01613 | 1.º: 1/61 = 0,01639 | **0,03252** |
| D3 | 1.º: 1/61 = 0,01639 | 3.º: 1/63 = 0,01587 | **0,03226** |
| D5 | no aparece | 2.º: 1/62 = 0,01613 | 0,01613 |
| D7 | 3.º: 1/63 = 0,01587 | no aparece | 0,01587 |

Orden final: **D1, D3, D5, D7**. Los que aparecen en **las dos** listas quedan muy por encima: RRF premia el consenso. D1 le gana a D3 por poco: un primero y un segundo valen más que un primero y un tercero.

¿Para qué sirve `k`? Amortigua la diferencia entre los primeros puestos. Con `k = 60`, el primero vale 1/61 y el segundo 1/62: casi lo mismo. Con `k = 1` valdrían 1/2 y 1/3, y un solo primer puesto pesaría muchísimo. Un `k` grande significa "no me fío demasiado del orden exacto de ninguna lista".

### Comprueba que entendiste

Con `k = 60`, el documento X es 1.º en la lista léxica y no aparece en la vectorial. El documento Y es 4.º en las dos. ¿Cuál queda más arriba?

**Respuesta:** Y. X suma 1/61 ≈ 0,0164. Y suma 1/64 + 1/64 ≈ 0,0313, casi el doble. Aparecer en las dos listas, aunque sea en puestos modestos, pesa más que ganar una sola.

---

## 5. Filtros por metadatos y permisos, antes de buscar

Hay condiciones que no son cuestión de parecido sino de **sí o no**: el documento está vigente, este usuario puede verlo. Se aplican como filtro en la base de datos, **antes o durante** la búsqueda:

```sql
SELECT id, contenido
FROM fragmentos
WHERE grupo = ANY(:grupos_del_usuario)   -- permisos
  AND vigente                            -- solo versiones actuales
ORDER BY embedding <=> :vector_de_la_pregunta
LIMIT 20;
```

El `WHERE` descarta lo que el usuario no puede ver; `ORDER BY ... LIMIT` busca solo entre lo que queda. `:grupos_del_usuario` sale de la **sesión** en tu backend, nunca de algo que escriba el modelo o el usuario en el chat.

Este diseño evita dos errores:

- **Filtrar después.** Si recuperas 5 y luego descartas los prohibidos, puedes quedarte con ninguno aunque hubiera fragmentos válidos en el puesto 6.
- **Pedirle al modelo que "no use" lo privado.** Lo que entró en el contexto ya se filtró: el modelo puede citarlo o ser manipulado para revelarlo.

---

## 6. Reranking: recuperar muchos, reordenar pocos

Los modelos de embeddings codifican la pregunta y cada fragmento **por separado**. Eso permite calcular los vectores de los documentos una sola vez y buscar muy rápido, pero el modelo nunca ve la pregunta y el fragmento juntos: su orden es aproximado.

Un **reranker** (o *cross-encoder*) recibe el par `(pregunta, fragmento)` **junto** y devuelve un puntaje de relevancia. Es más preciso y mucho más lento: se ejecuta una vez por par, en el momento de la consulta. Por eso se usa en dos etapas:

```text
Todos los fragmentos
   |  Etapa 1: búsqueda híbrida con filtros (rápida, aproximada)
   v
30 candidatos
   |  Etapa 2: reranker (lento, preciso)
   v
5 fragmentos  -->  modelo
```

La primera etapa tiene un solo trabajo: que el fragmento correcto esté **entre los candidatos**, en el puesto que sea. La segunda lo sube arriba.

**El costo** es latencia en cada pregunta, y crece con el número de candidatos y con su longitud. Con cifras inventadas: si el reranker tarda 5 ms por par, reordenar 30 candidatos suma 150 ms y reordenar 200, un segundo entero. Mide con tus datos: si pasar de 30 a 100 no mejora los resultados, quédate en 30. Hay rerankers por API y modelos abiertos; comprueba que el que elijas funciona bien en español.

---

## 7. Transformación de consultas

A veces el índice está bien y lo que falla es **la consulta**: lo que escribe el usuario no siempre es lo que conviene buscar.

**Reescritura con el historial.** Tras hablar del plan Pro, el usuario escribe "¿y cuánto cuesta ese?". Buscar esa frase no devuelve nada útil. Antes de buscar, una llamada corta al modelo la convierte en una pregunta que se entiende sola:

```python
INSTRUCCION_REESCRITURA = (
    "Reescribe la última pregunta del usuario para que se entienda sin el historial. "
    "Sustituye pronombres y referencias por aquello a lo que se refieren. "
    "No la respondas. Devuelve solo la pregunta reescrita."
)
# Resultado esperado: "¿Cuánto cuesta el plan Pro?"
```

Se **busca** con la pregunta reescrita; al modelo que responde se le sigue pasando la conversación original.

**Expansión.** Se generan dos o tres formulaciones de la misma pregunta ("cancelar suscripción", "dar de baja el plan"), se busca con cada una y se fusionan las listas con RRF. Ayuda cuando el vocabulario del usuario y el de los documentos no coinciden.

**Descomposición.** "¿Qué diferencia hay entre el plan Pro y el Enterprise en límites de API?" son dos búsquedas. Una sola suele traer fragmentos de un único plan. Se divide en subpreguntas, se busca cada una y se juntan los fragmentos.

Las tres cuestan una llamada extra antes de buscar. No las apliques siempre: en el primer mensaje de una conversación no hay nada que reescribir.

---

## 8. RAG agéntico, en lo esencial

Todo lo anterior es un **flujo fijo**: se busca una vez y se responde. En el **RAG agéntico**, la búsqueda es una **herramienta** que el modelo decide usar: `buscar_docs(consulta, filtro)`. El modelo elige **si** busca (a un "gracias" no hace falta), **qué** busca y **si repite** con otra consulta cuando lo obtenido no alcanza.

Ganas flexibilidad con las preguntas compuestas y pierdes previsibilidad: más llamadas, más latencia y la posibilidad de que el modelo no busque cuando debía. Dos reglas no cambian: los permisos se aplican **dentro del código de la herramienta**, y hace falta un límite de búsquedas por pregunta. Cómo funcionan las herramientas y ese bucle lo estudiarás en el módulo de agentes. Empieza por el flujo fijo.

---

## 9. Ensamblar el contexto

Ya tienes los fragmentos elegidos. Cómo los colocas en el prompt también cuenta.

- **Duplicados.** El solapamiento, la expansión de consultas y los documentos repetidos producen fragmentos iguales o casi iguales, y cada duplicado ocupa el sitio de uno que aportaría algo. Elimínalos comparando el texto normalizado.
- **Presupuesto de tokens.** Decide de antemano cuántos tokens pueden ocupar los documentos, como viste en *Context Engineering y gestión de memoria*. Si un fragmento no cabe, déjalo fuera **entero**: medio fragmento es el problema que el buen troceado quería evitar.
- **Orden.** Los modelos aprovechan peor lo que queda en medio de un contexto largo: no entierres el mejor fragmento en el centro. Los fragmentos de un mismo documento van juntos y en su orden original.
- **Etiquetas.** Cada fragmento va numerado y con su origen (`[2] Política de devoluciones > Plazos`). Sin eso no hay citas posibles.

---

## 10. Citas verificables

Una cita permite al usuario comprobar la respuesta y a ti depurarla. Pero el modelo también puede **inventar una cita**: hay que pedirlas bien y comprobarlas en código.

**Pedirlas.** Además del formato `[n]` en el texto, puedes exigir con una salida estructurada que cada cita venga con la **frase literal** del fragmento en la que se apoya:

```json
{
  "respuesta": "Tienes 30 días para devolver un televisor [2].",
  "citas": [{"n": 2, "texto_citado": "El plazo es de 30 días desde la entrega."}]
}
```

**Comprobarlas.** `fragmentos` es un diccionario con lo que **realmente** se entregó al modelo en esta petición: `{1: {...}, 2: {...}}`.

```python
def normalizar(texto):
    return " ".join(texto.lower().split())


def comprobar_citas(citas, fragmentos):
    problemas = []
    for cita in citas:
        fragmento = fragmentos.get(cita["n"])
        if fragmento is None:
            problemas.append(f"[{cita['n']}] no es un fragmento entregado")
        elif normalizar(cita["texto_citado"]) not in normalizar(fragmento["contenido"]):
            problemas.append(f"[{cita['n']}] la frase citada no está en el fragmento")
    return problemas
```

- `normalizar` pasa a minúsculas y deja un solo espacio entre palabras: `split()` sin argumentos corta por cualquier grupo de espacios o saltos de línea, y `" ".join(...)` vuelve a unir.
- `fragmentos.get(cita["n"])` devuelve `None` si ese número no existe, en lugar de lanzar un error. Primera comprobación: la cita apunta a algo que **sí se recuperó**.
- El `elif` es la segunda: la frase citada aparece de verdad en ese fragmento. Con textos, `a not in b` pregunta si `a` no es un trozo de `b`.
- Una lista vacía significa que todo cuadra.

Con solo el formato `[n]`, los números se extraen con una expresión regular (lo practicarás en los ejercicios). Si hay problemas, no muestres la respuesta tal cual: pide una corrección o retira la afirmación sin respaldo.

Un límite: esto demuestra que la cita **existe**, no que el fragmento **respalde** lo que la respuesta afirma. Eso es la fidelidad, y se mide con evaluaciones.

---

## 11. Cuando no hay evidencia suficiente

La peor respuesta de un RAG es una invención dicha con seguridad. Hay tres momentos para evitarla:

1. **Antes de llamar al modelo.** Si tras los filtros no queda ningún fragmento, o el mejor tiene un puntaje del reranker por debajo de un umbral fijado con tus datos, no hay evidencia: responde directamente.
2. **En el prompt.** La regla de responder solo con los documentos y decir cuándo la respuesta no está.
3. **Después.** Una respuesta con datos concretos y ninguna cita válida se trata como falta de evidencia.

Una buena abstención dice **qué no se encontró** y **qué puede hacer el usuario**: "No encontré información sobre devoluciones de productos personalizados. Puedes escribir a soporte o darme el número de pedido". Registra esas preguntas: son la lista de lo que le falta a tu documentación.

### Comprueba que entendiste

Un usuario pregunta por el horario de la sede de Maracaibo. El buscador devuelve cinco fragmentos sobre horarios, todos de la sede de Caracas, y el asistente responde con ese horario como si fuera el de Maracaibo. ¿Dónde se pudo detener el error?

**Respuesta:** en la búsqueda, con un filtro por el metadato de la sede. Antes de llamar al modelo, con el umbral del reranker: ningún fragmento habla de Maracaibo. Y en el prompt, con la regla de admitir cuando la respuesta no está. Además, con troceado contextual cada fragmento empezaría por "Sede Caracas" y el modelo vería que no corresponde.

---

## 12. Mantener el índice al día

Un índice desactualizado responde con seguridad cosas que ya no son ciertas. Para detectar cambios, guarda junto a cada documento una **huella** de su contenido:

```python
import hashlib


def huella(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()
```

`encode("utf-8")` convierte el texto a bytes (lo que `sha256` necesita) y `hexdigest()` devuelve la huella como texto. El mismo contenido da siempre la misma huella; cambiar una coma la cambia entera. Si la huella nueva es distinta de la guardada:

- **Reemplaza, no acumules.** Borra **todos** los fragmentos anteriores del documento e inserta los nuevos en la misma transacción. Si solo añades, las dos versiones conviven y el buscador puede devolver la vieja.
- **Propaga los borrados.** Si un documento se elimina del origen, sus fragmentos salen del índice.
- **Actualiza los dos índices,** el vectorial y el léxico.

---

## 13. Evaluación

Un RAG se mejora midiendo, no a ojo. La **tríada de RAG** separa recuperación y generación: **relevancia del contexto** (¿los fragmentos sirven para la pregunta?), **fidelidad** (¿lo que afirma la respuesta está en los fragmentos?) y **relevancia de la respuesta** (¿responde lo que se preguntó?). Todo el diseño de conjuntos de prueba y métricas de recuperación y generación está desarrollado a fondo en [Evaluación de sistemas de IA (evals)](/tema/ia-evals-seguridad).

---

## 14. Dos técnicas que conviene conocer de nombre

- **GraphRAG.** Durante la ingesta, un modelo extrae entidades (personas, productos, empresas) y sus relaciones, y con eso se construye un grafo que se consulta además de los fragmentos. Míralo cuando tus preguntas necesiten conectar datos repartidos en muchos documentos o sean globales ("¿cuáles son los temas principales de estos informes?"). La ingesta es bastante más cara.
- **Modelos de interacción tardía.** En lugar de un vector por fragmento, guardan uno por cada token y comparan los tokens de la pregunta con los del fragmento al buscar. Quedan entre los embeddings normales y un reranker: más precisos que los primeros, a cambio de un índice mucho mayor.

Ninguna es un punto de partida: antes agota el troceado contextual, la híbrida, el reranking y la evaluación.

---

## 15. Errores típicos

- **Cambiar el prompt cuando el fallo es de recuperación.** Mira primero qué fragmentos llegaron al modelo.
- **Subir `k` "por si acaso":** más ruido, más costo y peores respuestas.
- **Solo búsqueda vectorial** en un negocio lleno de códigos y nombres propios.
- **Permisos en el prompt** en lugar de en el filtro.
- **Añadir versiones nuevas sin borrar las viejas.**
- **Mostrar citas sin comprobarlas.**
- **Añadir reranking, expansión y agentes a la vez sin medir.** Un cambio, una medición.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Diagnóstico | Del síntoma a la causa; casi todo se arregla antes de llamar al modelo |
| Troceado | Por estructura, con contexto antepuesto y metadatos |
| BM25 | Frecuencia con saturación, rareza (IDF) y longitud; gana con códigos, nombres y siglas |
| Híbrida y RRF | Fusión por posición: `1 / (k + posición)`; premia el consenso |
| Filtros | Permisos y vigencia en el `WHERE`, con datos de la sesión |
| Reranking | Recuperar muchos, reordenar pocos; precisión a cambio de latencia |
| Consultas | Reescribir con el historial, expandir, descomponer |
| Contexto | Sin duplicados, dentro del presupuesto, fragmentos enteros y etiquetados |
| Citas | Comprobar en código que apuntan a fragmentos entregados |
| Sin evidencia | Umbral, regla en el prompt y abstención útil |
| Índice | Huella de contenido; reemplazar y borrar |

## Autoevaluación final

1. Un RAG no encuentra el fragmento que menciona `SKU-8841`, aunque existe. ¿Causa y arreglo?
2. ¿Qué es el troceado contextual y qué problema resuelve?
3. Con 8 fragmentos, una palabra aparece en los 8 y otra en 1. ¿Cuál tiene más IDF?
4. Con `k = 60`, ¿cuánto suma en RRF un documento que es 2.º en una lista y 3.º en la otra?
5. ¿Por qué el filtro de permisos se aplica antes de buscar?
6. ¿Por qué no se usa el reranker sobre todo el índice?
7. ¿Qué comprueba el código sobre una cita y qué no puede comprobar?
8. Se actualiza la política de envíos. ¿Qué hace el índice?

**Respuestas:** 1) La búsqueda vectorial no capta cadenas exactas; se añade búsqueda léxica y se fusiona (híbrida). 2) Anteponer a cada fragmento una frase o ruta que lo sitúa en su documento antes de calcular el embedding; evita fragmentos que sueltos son ambiguos. 3) La que aparece en 1: `ln(8/1) ≈ 2,08` frente a `ln(8/8) = 0`. 4) 1/62 + 1/63 ≈ 0,0320. 5) Filtrar después puede dejarte sin resultados, y lo que entra en el contexto ya está expuesto al modelo. 6) Evalúa cada par pregunta-fragmento en el momento de la consulta: con miles, la latencia sería inaceptable. 7) Que el número corresponde a un fragmento entregado y que la frase citada aparece en él; no que el fragmento respalde la afirmación (fidelidad). 8) Calcula la huella; al ser distinta, borra los fragmentos anteriores e inserta los nuevos en una transacción, en los dos índices.
