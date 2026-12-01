# Matemáticas para IA, con intuición

Para usar un modelo no hace falta saber matemáticas. Para **entender** qué hace, por qué falla y cómo mejorarlo, sí hace falta un poco:
el suficiente para que palabras como *embedding*, *softmax*, *pérdida* o *gradiente* dejen de ser magia. La buena noticia es que es una
porción pequeña de las matemáticas, y se entiende mucho mejor cuando **cada número significa algo real** y ves paso a paso qué pasa si
cambias un valor.

Este capítulo cubre exactamente lo que vas a necesitar en el resto del bloque: **vectores** (cómo representa un modelo el significado),
**matrices** (cómo transforma esa información una red), **probabilidad** (cómo elige un modelo la siguiente palabra) y **derivadas y
gradiente** (cómo aprende). Sin demostraciones abstractas: intuición, ejemplos con nombre y apellidos, y NumPy.

---

## 1. Vectores: listas de números con significado

Un **vector** es una lista ordenada de números. En IA casi todo se convierte en vectores:

- Una casa: `[metros, habitaciones, antigüedad]` → `[85, 3, 12]`.
- Una imagen pequeña en blanco y negro: un vector con el brillo de cada píxel.
- Una palabra o una frase: un **embedding**, un vector de cientos o miles de números que representa su significado.

Lo importante: **la posición importa**. `[85, 3, 12]` (85 m², 3 habitaciones) y `[3, 85, 12]` (3 m², 85 habitaciones) tienen los mismos
números, pero describen cosas completamente distintas. Cada posición es una **dimensión** o característica.

### Intuición visual: una flecha en el mapa

Imagina que caminas por una ciudad en cuadrícula: `[3, 4]` significa **3 cuadras al este y 4 cuadras al norte**. Con 768 dimensiones (como
un embedding real) no podemos dibujarlo, pero las mismas tres ideas — moverse, escalar y medir distancia — funcionan igual:

| Operación | Ejemplo con sentido | Cálculo paso a paso | Resultado |
|---|---|---|---|
| **Suma** (combinar dos desplazamientos) | Camina `[1, 2]` y luego `[3, 5]` | `[1+3, 2+5]` | `[4, 7]` |
| **Escalar** (repetir 3 veces el mismo paso) | `3 · [1, 2]` | `[3·1, 3·2]` | `[3, 6]` |
| **Norma / longitud** (distancia en línea recta) | Pitágoras en `[3, 4]` | `√(3² + 4²) = √(9 + 16) = √25` | `5` cuadras |

**Qué pasa si cambias un número:** si doblas ambos valores (`[6, 8]`), la flecha apunta en la **misma dirección**, pero su longitud se
duplica (`√(36 + 64) = 10`). En IA distinguimos mucho entre la **dirección** (el significado) y la **longitud** (la magnitud).

### NumPy: vectores de verdad en Python

Con listas normales de Python, `[1, 2] + [3, 5]` **concatena** (`[1, 2, 3, 5]`). Para operar como vectores se usa **NumPy**:

```python
import numpy as np

a = np.array([1, 2])
b = np.array([3, 5])
print(a + b)                               # [4 7]
print(3 * a)                               # [3 6]
print(np.linalg.norm(np.array([3, 4])))    # 5.0
```

NumPy opera con todos los elementos a la vez (**vectorización**), escrito en C y muchísimo más rápido que un bucle de Python. Es la base de
PyTorch, de scikit-learn y de casi todo el ML en Python.

---

## 2. El producto punto: la operación más importante de la IA

### La intuición antes de la fórmula

Imagina un recomendador de películas que mide tres gustos en una escala de `-1` (lo odio) a `+1` (me encanta):
`[acción, comedia, terror]`.

Supón que tus gustos son **`tu = [+1, 0, -1]`** (amas la acción, te da igual la comedia y odias el terror). Ahora llegan tres películas y
queremos una **puntuación de compatibilidad** con cada una. ¿Qué haces de forma natural? Multiplicas tu gusto en cada género por cuánto
tiene la película de ese género, y sumas los tres aportes:

- **Película A (acción pura `[+1, 0, 0]`):**
  `(+1)·(+1) + (0)·(0) + (-1)·(0) = +1 + 0 + 0 = +1` → **Buen match** (positivo).
- **Película B (terror puro `[0, 0, +1]`):**
  `(+1)·(0) + (0)·(0) + (-1)·(+1) = 0 + 0 + (-1) = -1` → **Mala idea** (negativo: el signo menos "castiga" que tenga justo lo que odias).
- **Película C (comedia pura `[0, +1, 0]`):**
  `(+1)·(0) + (0)·(+1) + (-1)·(0) = 0` → **Indiferente** (perpendiculares: no comparten nada).

Eso que acabas de calcular es el **producto punto** (*dot product*): multiplicar posición a posición y sumar todo.

```
[2, 1, 3] · [4, 0, 1]  =  2·4 + 1·0 + 3·1  =  8 + 0 + 3  =  11
```

```python
np.dot([2, 1, 3], [4, 0, 1])                  # 11
np.array([2, 1, 3]) @ np.array([4, 0, 1])     # 11 (el operador @)
```

### ¿Qué pasa si cambio la escala? Por qué nace la similitud coseno

Fíjate en un detalle clave: si representamos tus gustos con números diez veces más grandes (`[+10, 0, -10]`), tus preferencias no cambiaron
en nada, pero el producto punto con la Película A salta de `+1` a `+10`.

Para comparar solo **dirección** (significado) sin que el tamaño del vector distorsione el resultado, dividimos entre las longitudes de
ambos vectores (es decir, **normalizamos** los vectores para que midan 1). A eso se le llama **similitud coseno**, y siempre cae entre
`−1` (opuestos), `0` (sin relación) y `+1` (idénticos):

```
similitud_coseno(a, b) = (a · b) / (‖a‖ · ‖b‖)
```

Así funciona la búsqueda en un **RAG**: la pregunta y los documentos se convierten en embeddings normalizados, y los fragmentos con mayor
producto punto frente a la pregunta son los más relevantes.

Y el mismo producto punto es el corazón de dos piezas que verás en este bloque:

- **Una neurona** calcula un producto punto entre sus entradas y sus pesos (mide cuánto "encaja" la entrada con el patrón que busca).
- **La atención** de un transformer calcula productos punto entre una "consulta" y unas "claves" para decidir a qué palabras prestar
  atención.

### Comprueba que entendiste

**Pregunta:** ¿cuál es el producto punto de `[1, -1]` y `[1, 1]`? ¿Qué dice de los dos vectores?

**Respuesta:** `1·1 + (−1)·1 = 1 − 1 = 0`: son perpendiculares (sus coincidencias positivas y negativas se cancelan exactamente, no se
parecen en dirección).

---

## 3. Matrices: tablas que transforman vectores

Una **matriz** es una tabla de números con filas y columnas. Su **forma** (*shape*) se escribe `(filas, columnas)`.

```python
M = np.array([[1, 2, 3],
              [4, 5, 6]])
M.shape          # (2, 3): 2 filas, 3 columnas
```

En ML, una matriz suele ser una de dos cosas:
- **Un conjunto de datos**: una fila por ejemplo, una columna por característica (100 casas × 3 características = forma `(100, 3)`).
- **Los pesos de una capa** de una red neuronal (cada fila o columna representa los pesos de una neurona).

### Matriz por vector, con un ejemplo con significado

Imagina que tienes una casa descrita por **2 datos**: `casa = [80, 3]` (`80` m² y `3` habitaciones). Quieres calcular **3 indicadores** a
la vez a partir de esos 2 datos:

1. **Precio estimado (en miles):** `1.5` por cada m² + `10` por cada habitación → fila `[1.5, 10]`
2. **Consumo eléctrico (kWh):** `2` por cada m² + `30` por cada habitación → fila `[2, 30]`
3. **Impuesto anual (USD):** `3` por cada m² + `0` por cada habitación → fila `[3, 0]`

Si apilas esas tres reglas en una matriz de forma `(3, 2)` y la multiplicas por el vector `[80, 3]`, cada fila hace **su propio producto
punto** con la casa:

```
Reglas (3, 2)        Casa (2,)     Cálculo fila por fila           Resultado (3,)
| 1.5   10 |         | 80 |        | 1.5·80 + 10·3 = 120 + 30 |    | 150 |  ← precio estimado (150k)
| 2     30 |    ·    |  3 |   =    | 2·80   + 30·3 = 160 + 90 |  = | 250 |  ← consumo eléctrico (250 kWh)
| 3      0 |                       | 3·80   +  0·3 = 240 +  0 |    | 240 |  ← impuesto anual (240 USD)
```

Mira lo que pasó: entraron **2 números** (características de la casa) y salieron **3 números nuevos** (indicadores). **Eso es exactamente
una capa de una red neuronal**: cada fila de la matriz es una neurona distinta mirando los mismos datos con sus propios pesos.

**La condición de encaje:** cada regla necesita un peso por cada dato de entrada. Por eso **el número de columnas de la matriz debe
coincidir con la longitud del vector**. Si la casa tuviera 4 datos y la matriz solo 2 columnas, sobran datos y NumPy/PyTorch lanza un error
de formas (*shape mismatch*), el error más frecuente del deep learning.

### Matriz por matriz: procesar 100 casas de golpe

¿Y si en vez de 1 casa tienes **100 casas** (una tabla `(100, 2)`) y quieres aplicarles 16 neuronas (una matriz de pesos `(2, 16)`)? En
lugar de hacer un `for` de 100 vueltas, haces una sola multiplicación de matrices. La regla de formas es siempre:

```
(n, k) @ (k, m)  →  (n, m)
```

Las dimensiones "de dentro" (`k`) deben coincidir y desaparecen; las de fuera dan la forma del resultado:

- `100` casas × `3` características: `(100, 3)`
- Pesos de una capa con `16` neuronas: `(3, 16)`
- Resultado: `(100, 16)` → **16 valores nuevos para cada una de las 100 casas**, en una sola operación.

Por eso las **GPU** aceleran tanto la IA: están diseñadas para hacer miles de estos productos punto en paralelo.

```python
X = np.random.rand(100, 3)
W = np.random.rand(3, 16)
(X @ W).shape        # (100, 16)
```

### La transpuesta

La **transpuesta** `M.T` intercambia filas por columnas: una matriz `(2, 3)` pasa a `(3, 2)`. La verás constantemente para voltear una
matriz cuando necesitas que las dimensiones de dentro encajen.

---

## 4. Probabilidad: cómo "elige" un modelo

Un modelo de lenguaje no "sabe" la siguiente palabra con certeza absoluta: calcula una **distribución de probabilidad** sobre todas las
palabras posibles de su vocabulario.

```
"El gato está en el ___"
  tejado: 0.42   sofá: 0.31   jardín: 0.18   coche: 0.09
```

Una distribución de probabilidad cumple dos reglas: **cada probabilidad está entre 0 y 1** y **todas suman 1**.

### Media, varianza y desviación típica: por qué la media sola engaña

Imagina dos cafeterías que venden, en promedio, **5 cafés por hora**:
- **Cafetería A:** `[4, 5, 5, 6]` cafés/hora → súper predecible.
- **Cafetería B:** `[0, 1, 9, 10]` cafés/hora → pasa de estar vacía a colapsar.

Ambas tienen la misma **media (5)**, pero se comportan completamente distinto. Para medir cuánto se alejan los datos del centro calculamos
las distancias a la media:
- En B, las diferencias `x − media` son `[-5, -4, +4, +5]`. Si las sumas tal cual, ¡los negativos cancelan a los positivos y da `0`!
- Por eso las elevamos **al cuadrado** (así todas son positivas y además castigamos más los extremos): `[25, 16, 16, 25]`.
- El promedio de esos cuadrados es la **varianza**: `(25 + 16 + 16 + 25) / 4 = 20.5`.
- Como la varianza está en "cafés al cuadrado" (difícil de leer), sacamos la raíz cuadrada y obtenemos la **desviación típica**:
  `√20.5 ≈ 4.53` cafés. En cambio, en la Cafetería A la desviación típica es solo `0.71` cafés.

Otro ejemplo exacto paso a paso con `[2, 4, 4, 4, 5, 5, 7, 9]`:
1. **Media:** `(2+4+4+4+5+5+7+9) / 8 = 40 / 8 = 5`.
2. **Diferencias respecto a 5:** `[-3, -1, -1, -1, 0, 0, +2, +4]`.
3. **Al cuadrado:** `[9, 1, 1, 1, 0, 0, 4, 16]` → suma `32`.
4. **Varianza:** `32 / 8 = 4`.
5. **Desviación típica:** `√4 = 2` (la mayoría de los valores está a unas 2 unidades del 5).

```python
d = np.array([2, 4, 4, 4, 5, 5, 7, 9])
d.mean(), d.var(), d.std()      # (5.0, 4.0, 2.0)
```

### Estandarizar: poner peras y manzanas en la misma escala

Si entrenas un modelo con `metros` (de 40 a 200) y `habitaciones` (de 1 a 5), una diferencia de 20 metros parece diez veces mayor que una
diferencia de 2 habitaciones solo por las unidades. **Estandarizar** traduce cada dato a *"¿cuántas desviaciones típicas está por encima o
por debajo de su media?"*:

```
z = (x − media) / desviación
```

En el ejemplo anterior (`media = 5`, `desviación = 2`), el valor `9` pasa a `z = (9 − 5) / 2 = +2.0` (dos desviaciones por encima de lo
normal) y el `2` pasa a `z = (2 − 5) / 2 = −1.5`. Al estandarizar todas las columnas, todas quedan con media `0` y desviación `1`, y
ninguna aplasta a las demás.

La **distribución normal** (la "campana de Gauss") describe muchísimos fenómenos: aproximadamente el **68 %** de los valores cae entre
`−1` y `+1` desviaciones típicas, el **95 %** entre `−2` y `+2`, y el **99.7 %** entre `−3` y `+3`. Cuando en PyTorch inicializas pesos
con `torch.randn`, los sacas de una normal de media `0` y desviación `1`.

### De puntuaciones a probabilidades: softmax

Una red neuronal produce primero puntuaciones sin acotar (*logits*), y **softmax** las convierte en una distribución de probabilidades que
suma 1 (aplicando `exp` y dividiendo entre la suma, restando el máximo para estabilidad numérica). La explicación paso a paso y el efecto
de la **temperatura** están completos en [Cómo funcionan los LLMs por dentro](/tema/ia-llm-fundamentos).

### Entropía: cuántas preguntas de sí/no necesitas para adivinar

La palabra *entropía* suena intimidante, pero tiene una intuición cristalina: **es el número promedio de preguntas de sí/no (bits) que
necesitas para adivinar un resultado**.

- **Carta trucada `[1.0, 0, 0, 0]`:** siempre sale la primera. ¿Cuántas preguntas necesitas? **0 preguntas → 0 bits** (certeza total).
- **Moneda justa `[0.5, 0.5]`:** necesitas **1 pregunta** ("¿salió cara?") → **1 bit**.
- **4 cartas igual de probables `[0.25, 0.25, 0.25, 0.25]`:** necesitas **2 preguntas** ("¿está en la mitad izquierda?", y luego "¿es la
  primera de esa mitad?") → **2 bits**.

¿De dónde sale la fórmula? Para un evento con probabilidad `p`, el valor **`−log₂(p)`** mide cuánta **sorpresa** (o cuántas preguntas)
cuesta ese resultado:
- Si `p = 1.0` (seguro): `−log₂(1.0) = 0` (cero sorpresa).
- Si `p = 0.5`: `−log₂(0.5) = 1` (1 bit).
- Si `p = 0.25`: `−log₂(0.25) = 2` (2 bits).
- Si `p = 0.01` (muy raro): `−log₂(0.01) ≈ 6.64` (mucha sorpresa).

La **entropía** es simplemente el **promedio ponderado de esa sorpresa** sobre todas las opciones posibles:

```
H = − Σ p · log₂(p)
```

*(Los términos con `p = 0` no cuentan: un evento imposible aporta `0`.)*

| Distribución | Entropía | Interpretación |
|---|---|---|
| `[1.0, 0, 0, 0]` | `0` bits | Certeza total (0 preguntas) |
| `[0.5, 0.5]` | `1` bit | Una moneda justa (1 pregunta) |
| `[0.25, 0.25, 0.25, 0.25]` | `2` bits | Máxima incertidumbre con 4 opciones (2 preguntas) |
| `[0.7, 0.1, 0.1, 0.1]` | `1.357` bits | Bastante seguro de la primera, pero aún hay duda |

Veamos la última paso a paso:
- Opción 1 (`p = 0.7`): sorpresa `−log₂(0.7) ≈ 0.515`, ponderada por `0.7` → `0.7 × 0.515 = 0.360`.
- Cada opción rara (`p = 0.1`): sorpresa `−log₂(0.1) ≈ 3.322`, ponderada por `0.1` → `0.1 × 3.322 = 0.332`. Como son 3 opciones iguales:
  `3 × 0.332 = 0.997`.
- Suma total: `0.360 + 0.997 = 1.357 bits`.

**Por qué importa en IA:** la **entropía cruzada** (*cross-entropy*) es la **función de pérdida** con la que se entrenan los LLMs y los
clasificadores. Mide exactamente la sorpresa del modelo (`−log(p_correcta)`) cuando ve la palabra correcta: si el modelo le dio
probabilidad `0.99` a la palabra correcta, la pérdida es casi `0`; si le dio `0.01`, la pérdida es enorme y recibe un "tirón" fuerte para
corregir sus pesos.

### Logaritmos en dos líneas

- `log₂(8) = 3` porque `2³ = 8`. El logaritmo pregunta: *"¿a qué potencia elevo la base para obtener este número?"*.
- `log(1) = 0` en cualquier base, y el logaritmo de un número entre `0` y `1` es **negativo** (por ejemplo `log₂(0.5) = −1`). Por eso la
  entropía lleva un signo menos delante: para que el resultado sea positivo.
- En Python: `math.log2(x)`, `math.log(x)` (logaritmo natural, base `e`) y `np.log(x)` para vectores. El logaritmo de `0` **no existe**:
  siempre se evita calcular `log(0)`.

### Comprueba que entendiste

**Pregunta:** ¿qué distribución tiene más entropía, `[0.9, 0.1]` o `[0.6, 0.4]`?

**Respuesta:** `[0.6, 0.4]`: está más cerca de la incertidumbre total (`0.5, 0.5`), así que requiere más preguntas en promedio.

---

## 5. Derivadas: hacia dónde ir para mejorar

Entrenar un modelo significa **ajustar sus pesos para que se equivoque menos**. Medimos el error con una **función de pérdida**, y
necesitamos una brújula que nos diga: *"si muevo este peso un poquito a la derecha, ¿el error sube o baja, y cuánto?"*. Esa brújula es la
**derivada**.

### Intuición con números reales (sin magia)

Toma `f(x) = x²` y párate en `x = 3`, donde el valor es `f(3) = 9`. Ahora empuja `x` un pasito diminuto hacia la derecha (`+0.01`, hasta
`3.01`):

```
Antes:    f(3.00) = 3.00² = 9.0000
Después:  f(3.01) = 3.01² = 9.0601
Cambio:   subió +0.0601 cuando movimos x en +0.01
Razón:    +0.0601 / 0.01 = 6.01  ≈  6
```

Ese `6` es la **derivada** en `x = 3` (y coincide con la fórmula `f'(x) = 2x → 2·3 = 6`). Te dice dos cosas a la vez:
1. **El signo (`+`):** si aumentas `x`, `f(x)` **sube**. Como queremos **bajar** el error, debemos mover `x` en sentido contrario (a la
   izquierda).
2. **La magnitud (`6`):** el terreno está bastante empinado; cada pequeño cambio en `x` cambia `f` unas 6 veces más rápido.

Ahora prueba en `x = −2` (donde `f(−2) = 4`):
- Si mueves a la derecha (`x = −1.99`), `f(−1.99) = 3.9601`: el valor **bajó** (`−0.0399 / 0.01 ≈ −4`).
- La derivada es **`−4` (negativa)**: moverse a la derecha baja el error.
- En `x = 0`, la derivada es **`0`**: el terreno está plano, llegaste al fondo del valle (el mínimo).

**Regla universal del entrenamiento:** para bajar el error, **muévete siempre en sentido contrario al signo de la derivada**.

No necesitas calcular derivadas complejas a mano (PyTorch las calcula automáticamente). Estas cinco reglas básicas bastan para seguir los
ejemplos:

| Función | Derivada | Intuición |
|---|---|---|
| `c` (constante) | `0` | Un número fijo nunca cambia aunque muevas `x` |
| `a·x` | `a` | Una recta siempre sube/baja al mismo ritmo `a` |
| `x²` | `2x` | Cuanto más lejos de 0 estás, más empinada es la curva |
| `(x − c)²` | `2(x − c)` | Igual que `x²`, pero con el fondo del valle centrado en `c` |
| `eˣ` | `eˣ` | Crece proporcionalmente a su propio tamaño |

### Derivada numérica (para verificar tus cuentas)

Si no recuerdas la fórmula, puedes hacer exactamente el experimento del "pasito diminuto" en Python:

```python
def derivada_numerica(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)

derivada_numerica(lambda x: x ** 2, 3)    # ≈ 6.0
```

Es un truco estándar para **comprobar** que una derivada calculada a mano (o por tu código) es correcta.

---

## 6. El gradiente y el descenso de gradiente

Un modelo real no tiene un solo peso `x`, sino millones. El **gradiente** es simplemente el vector que guarda la derivada de la pérdida
respecto a **cada** peso: te dice, para cada tornillo del modelo, hacia qué lado girarlo y cuánto influye en el error.

El **descenso de gradiente** repite una sola regla una y otra vez:

```
peso_nuevo = peso − tasa_de_aprendizaje × derivada
```

- **¿Por qué se resta?** Porque si la derivada es positiva (sube a la derecha), restar mueve el peso a la izquierda. Si la derivada es
  negativa (baja a la derecha), restar un negativo **suma** y mueve el peso a la derecha. Siempre vas cuesta abajo.
- **¿Qué hace la tasa de aprendizaje (*learning rate*)?** Decide el tamaño de tu paso.

Imagina que bajas una montaña en medio de la niebla: no ves el valle entero, pero sientes la pendiente bajo los pies, das un paso cuesta
abajo y vuelves a medir.

### Un ejemplo completo paso a paso (con el error bajando)

Imagina un mini-modelo con un solo peso `w` intentando acertar el precio real de un producto (`5` USD). Su error cuadrático es
`error(w) = (w − 5)²`, cuya derivada es `2(w − 5)`. Empezamos adivinando mal en `w = 1` (error = `16`) con tasa de aprendizaje `0.25`:

| Paso | Peso `w` | Error `(w − 5)²` | Derivada `2(w − 5)` | Ajuste `−0.25 · derivada` | Nuevo peso `w` |
|---|---|---|---|---|---|
| 1 | `1.00` | `16.00` | `−8.0` (baja a la derecha) | `+2.00` | `3.00` |
| 2 | `3.00` | `4.00` | `−4.0` | `+1.00` | `4.00` |
| 3 | `4.00` | `1.00` | `−2.0` | `+0.50` | `4.50` |
| 4 | `4.50` | `0.25` | `−1.0` | `+0.25` | `4.75` |

Mira dos cosas preciosas en esa tabla:
1. El error se desploma en solo 4 pasos (`16 → 4 → 1 → 0.25`).
2. Aunque la tasa (`0.25`) no cambia, **los pasos se hacen solos cada vez más pequeños** (`+2 → +1 → +0.5 → +0.25`) porque al acercarte al
   fondo la pendiente es más suave y no te pasas de largo.

### ¿Qué pasa si cambio la tasa de aprendizaje?

- **Demasiado pequeña** (ej. `0.001`): das pasitos minúsculos; llegas al mínimo, pero necesitas miles de pasos.
- **Adecuada** (ej. `0.25`): bajas rápido y suave hasta el fondo.
- **Demasiado grande** (ej. `1.2`): saltas al otro lado del valle, **más alto** de donde empezaste, y cada rebote es peor hasta que el
  entrenamiento explota (`inf` o `nan`):

| Paso | Peso `w` | Error `(w − 5)²` | Derivada `2(w − 5)` | Nuevo peso `w − 1.2 · derivada` |
|---|---|---|---|---|
| 1 | `1.00` | `16.0` | `−8.0` | `1.00 + 9.60 = 10.60` *(se pasó del 5)* |
| 2 | `10.60` | `31.4` | `+11.2` | `10.60 − 13.44 = −2.84` *(aún más lejos)* |
| 3 | `−2.84` | `61.5` | `−15.68` | `−2.84 + 18.82 = 15.98` *(explotando)* |

Por eso, cuando ves una pérdida subir hasta `nan`, el primer sospechoso siempre es una tasa de aprendizaje demasiado alta.

### Comprueba que entendiste

**Pregunta:** en `f(x) = x²`, estás en `x = −4` con tasa `0.1`. ¿Cuál es el siguiente `x`?

**Respuesta:** la derivada es `2·(−4) = −8`; `x_nuevo = −4 − 0.1·(−8) = −4 + 0.8 = −3.2`. Se acerca al mínimo (`0`).

---

## 7. Cómo encaja todo

Este es el mapa del resto del bloque, con las piezas de este capítulo:

```
datos ──► vectores (características o embeddings)
           │
           ▼
capa: matriz de pesos @ vector + sesgo ──► activación ──► ... más capas ...
           │
           ▼
puntuaciones (logits) ──► softmax ──► probabilidades
           │
           ▼
pérdida (entropía cruzada) frente a la respuesta correcta
           │
           ▼
gradiente de la pérdida respecto a cada peso ──► descenso de gradiente ──► pesos un poco mejores
           │
           └── se repite miles de veces = entrenar
```

Cada flecha usa algo de este capítulo: vectores, productos de matrices, probabilidades, logaritmos y derivadas.

---

## 8. Errores frecuentes

| Error | Qué pasa | Solución |
|---|---|---|
| Sumar listas de Python esperando sumar vectores | Se concatenan | Usar arrays de NumPy |
| Confundir `*` y `@` en NumPy | `*` multiplica elemento a elemento; `@` hace producto punto o matricial | Pensar qué forma esperas |
| Formas incompatibles en un producto | Error de *shape* | Comprobar que coincidan las dimensiones de dentro |
| Calcular `log(0)` | `-inf` o error | Filtrar los ceros o usar un mínimo pequeño |
| `exp` de números grandes | Desbordamiento (`inf`) | Restar el máximo antes del softmax |
| Tasa de aprendizaje demasiado grande | La pérdida explota | Reducirla (por ejemplo, dividir entre 10) |

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Vector | Lista ordenada de números; cada posición, una característica |
| NumPy | Operaciones con vectores y matrices enteros, rápidas |
| Producto punto | Multiplicar y sumar; mide similitud de dirección; base de neuronas y atención |
| Matriz | Tabla `(filas, columnas)`; matriz por vector = una capa |
| Regla de formas | `(n, k) @ (k, m) → (n, m)` |
| Media y desviación típica | Centro y dispersión; estandarizar = `(x − media) / desviación` |
| Softmax | Puntuaciones → probabilidades que suman 1 |
| Entropía | `−Σ p·log₂ p`; preguntas promedio de sí/no (bits); 0 = certeza |
| Derivada | Cuánto y en qué sentido cambia la salida ante un paso pequeño |
| Descenso de gradiente | `peso − tasa × derivada`, repetido; la tasa decide si converge o explota |

## Autoevaluación final

1. ¿Qué devuelve `[1, 2] + [3, 4]` con listas de Python y con arrays de NumPy?
2. Calcula el producto punto de `[1, 2, 3]` y `[4, 5, 6]`.
3. Una matriz de forma `(5, 3)` multiplica a un vector de 3 elementos. ¿Qué forma tiene el resultado?
4. ¿Se puede calcular `(4, 2) @ (3, 5)`? ¿Por qué?
5. ¿Cuál es la entropía de `[0.25, 0.25, 0.25, 0.25]`?
6. En el descenso de gradiente, ¿por qué se **resta** la derivada?
7. La pérdida de tu entrenamiento crece en cada paso hasta `nan`. ¿Qué sospechas?

**Respuestas:** 1) Listas: `[1, 2, 3, 4]` (se concatenan); NumPy: `[4, 6]`. 2) 4 + 10 + 18 = 32. 3) Un vector de 5 elementos. 4) No: las
dimensiones de dentro (2 y 3) no coinciden. 5) 2 bits. 6) Porque la derivada apunta hacia donde la pérdida sube; restarla mueve el peso
hacia donde baja. 7) Una tasa de aprendizaje demasiado grande.
