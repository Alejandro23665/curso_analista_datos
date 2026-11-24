# Fine-Tuning práctico: datos sintéticos, LoRA y QLoRA

Muchos equipos cometen uno de dos errores opuestos: o intentan hacer *fine-tuning* el día 1 para "meterle documentos de la empresa al modelo" (para eso existe RAG), o creen que el *fine-tuning* es territorio exclusivo de grandes laboratorios.

En realidad, hoy un solo AI Engineer puede hacer *fine-tuning* de un modelo de 7B–8B parámetros en una sola GPU en menos de una hora y lograr **menor latencia, privacidad total y costos 10x menores** en tareas específicas. Este capítulo te enseña **cuándo** hacerlo, cómo preparar los datos y cómo funcionan **LoRA**, **QLoRA** y **DPO**.

---

## 1. Cuándo hacer Fine-Tuning (y cuándo NO)

Usa esta matriz antes de entrenar nada:

| Necesidad | Mejor técnica | Por qué |
|---|---|---|
| Dar al modelo conocimiento privado o cambiante (precios, políticas, tickets) | **RAG** | El *fine-tuning* no es una base de datos fiable y se desactualiza al día siguiente. |
| Probar una nueva tarea o iterar rápido | **Prompting + Few-shot + Evals** | Sin costo de entrenamiento; iteras en minutos. |
| Forzar un estilo, formato complejo, clasificación de dominio o *tool calling* muy específico con alta velocidad/bajo costo | **Fine-Tuning (SFT / LoRA)** | Un modelo pequeño (7B–8B) afinado puede igualar a un modelo frontera en **una tarea acotada** a una fracción del costo y latencia. |
| Destilar un modelo caro a uno barato (*Model Distillation*) | **Datos sintéticos + Fine-Tuning** | Generas ejemplos de alta calidad con el modelo frontera, los filtras con verificadores y entrenas un modelo pequeño. |

> **Regla de oro:** nunca hagas *fine-tuning* antes de tener un **conjunto de evaluación (golden set)** y una línea base con prompting/RAG. Si no puedes medir la mejora, no sabrás si el modelo afinado realmente superó al original.

---

## 2. Datos: el 90 % del éxito del Fine-Tuning

En *Supervised Fine-Tuning* (SFT), **500–2 000 ejemplos limpios, diversos y verificados** suelen superar a 50 000 ejemplos ruidosos.

### Formato estándar (Chat JSONL)
Cada línea de tu archivo `train.jsonl` sigue el formato de conversación del modelo base:

```json
{"messages": [
  {"role": "system", "content": "Extrae entidad, intención y prioridad en JSON."},
  {"role": "user", "content": "El servidor de facturación da error 502 desde hace 10 minutos."},
  {"role": "assistant", "content": "{\"entidad\": \"facturacion\", \"intencion\": \"incidente\", \"prioridad\": \"alta\"}"}
]}
```

### Generación y curación de datos sintéticos
Cuando no tienes miles de ejemplos etiquetados a mano:
1. Toma entradas reales (o escenarios variados con casos borde).
2. Genera salidas candidatas con un modelo frontera.
3. **Filtra automáticamente** con reglas deterministas (esquema JSON válido, pruebas unitarias, verificadores) y revisa manualmente una muestra.
4. **Deduplica** y separa siempre un conjunto de validación (`val.jsonl`, 10–15 %) que el modelo nunca vea durante el entrenamiento.

---

## 3. Cómo funciona LoRA (Low-Rank Adaptation)

Entrenar **todos** los pesos de un modelo de 8 000 millones de parámetros (*Full Fine-Tuning*) exige enormes cantidades de VRAM (pesos + gradientes + estados del optimizador AdamW ≈ 16 bytes por parámetro → ~128 GB de VRAM solo para un modelo 8B) y conlleva riesgo alto de **olvido catastrófico** (el modelo mejora en tu tarea pero olvida hablar bien o seguir instrucciones básicas).

**LoRA** resuelve ambos problemas con una idea matemática elegante:
- **Congela** la matriz de pesos original $W \in \mathbb{R}^{d \times k}$ del modelo base.
- En lugar de aprender una matriz completa de cambios $\Delta W \in \mathbb{R}^{d \times k}$, la aproxima como el producto de **dos matrices pequeñas de rango bajo $r$** (con $r \ll \min(d, k)$, p. ej. $r = 8, 16, 32$):

```text
W_efectivo = W_congelado + (alpha / r) · (B · A)

donde:  A tiene forma (r, k)  — inicializada con ruido gaussiano
        B tiene forma (d, r)  — inicializada en ceros (así al inicio ΔW = 0)
```

### El ahorro real de parámetros
Si una capa lineal tiene $d = 4096$ y $k = 4096$:
- Pesos originales: $4096 \times 4096 = 16\,777\,216$ parámetros.
- Con LoRA de rango $r = 16$: $(4096 \times 16) + (16 \times 4096) = 131\,072$ parámetros (**menos del 0,8 %**!).

Además:
- Un adaptador LoRA pesa apenas **20–150 MB** en disco. Puedes tener un solo modelo base en GPU y cambiar de adaptador por cliente o tarea.
- Al terminar, puedes **fusionar (*merge*)** los pesos ($W' = W + \frac{\alpha}{r}BA$) para tener **cero latencia extra** en inferencia.

### Hiperparámetros clave de LoRA
- **`r` (rango):** 8–16 para tareas de formato/estilo; 32–64 para tareas más complejas o de código.
- **`lora_alpha`:** factor de escala del adaptador (convención común: `alpha = r` o `alpha = 2 * r`).
- **`target_modules`:** aplicar LoRA no solo a `q_proj`/`v_proj`, sino a **todas las proyecciones lineales** (`q, k, v, o, gate, up, down`) da resultados mucho más cercanos al *full fine-tuning*.
- **`learning_rate`:** más alto que en *full fine-tuning* (típicamente `1e-4` a `2e-4`) y **pocas épocas (1–3)** para no sobreajustar.

---

## 4. QLoRA: Fine-Tuning en una GPU de consumo

**QLoRA** combina dos ideas:
1. Carga los pesos congelados del modelo base **cuantizados a 4 bits (NF4 — NormalFloat4)**, reduciendo ~4x el consumo de VRAM.
2. Entrena los adaptadores LoRA en precisión de 16 bits (`bfloat16`), des-cuantizando los pesos base al vuelo solo durante el cálculo.

Resultado práctico: puedes afinar un modelo de **7B–8B en una sola GPU de 16–24 GB** (como una RTX 4090, L4 o A10G en la nube por pocos dólares).

---

## 5. Más allá de SFT: Alineación con DPO (Direct Preference Optimization)

SFT enseña al modelo *qué responder* mediante ejemplos correctos, pero no le enseña explícitamente *qué evitar*. Cuando el modelo sigue cometiendo un error sutil (respuestas demasiado largas, tono incorrecto o aceptar peticiones indebidas), se usa **DPO**:

- El dataset consta de tripletas: `(prompt, respuesta_elegida, respuesta_rechazada)`.
- DPO ajusta los pesos (normalmente también con LoRA) para **subir la probabilidad de la respuesta elegida y bajar la de la rechazada** sin necesitar entrenar un modelo de recompensa separado (mucho más simple y estable que RLHF/PPO).

---

## 6. Errores típicos al hacer Fine-Tuning

- **Sobreajustar (demasiadas épocas):** la *training loss* baja a 0.05, pero la *validation loss* sube y el modelo empieza a repetir frases o memorizar el dataset. Detente cuando la *validation loss* deje de bajar.
- **No evaluar en casos fuera de distribución:** verifica siempre que el modelo afinado no haya perdido habilidades generales ni seguridad básica.
- **Chat template incorrecto:** entrenar con un formato de tokens especiales distinto al que espera el modelo base (ej. `<|im_start|>` vs. `[INST]`) arruina por completo el rendimiento.

---

## Cómo sabes que dominas este tema

- Decides objetivamente cuándo usar RAG/prompting vs. Fine-Tuning (SFT/LoRA) vs. DPO.
- Sabes preparar y validar un dataset limpio en formato chat JSONL (incluyendo destilación sintética).
- Explicas la matemática de LoRA ($W + \frac{\alpha}{r}BA$), calculas el ahorro de parámetros y distingues LoRA de QLoRA.
- Reconoces el sobreajuste y el olvido catastrófico leyendo las curvas de entrenamiento y validación.
