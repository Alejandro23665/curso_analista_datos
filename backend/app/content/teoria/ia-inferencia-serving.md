# Inferencia, cuantización y serving de modelos open-weight

Cuando una empresa exige **privacidad total de datos**, **latencia ultra baja** o tiene un volumen tan alto que las APIs cerradas se vuelven carísimas, despliega modelos *open-weight* (Llama, Qwen, DeepSeek, Mistral, Gemma) en su propia infraestructura o en GPUs alquiladas.

Para hacerlo bien necesitas entender cómo ocurre la inferencia en hardware real: por qué un modelo consume tanta VRAM, qué es el **KV-cache**, cómo funciona la **cuantización** y por qué **vLLM** sirve 10x más usuarios simultáneos que un script básico de PyTorch.

---

## 1. Las dos fases de la inferencia de un LLM

Generar una respuesta no es un proceso uniforme; tiene dos fases con cuellos de botella completamente distintos:

1. **Prefill (procesar el prompt de entrada):**
   - Todos los tokens del prompt se procesan **en paralelo** mediante grandes multiplicaciones de matrices.
   - Es **compute-bound** (limitado por la potencia de cálculo FLOPS de la GPU).
   - Determina el **TTFT (*Time To First Token*)**.
2. **Decode (generar la respuesta token a token):**
   - Cada nuevo token depende del anterior, así que se genera **secuencialmente**, uno por paso.
   - En cada paso hay que leer **todos los pesos del modelo** desde la memoria VRAM de la GPU para producir un solo token.
   - Es **memory-bandwidth bound** (limitado por el ancho de banda de la VRAM en GB/s).
   - Determina los **tokens por segundo (TPOT)**.

```text
Prompt (2000 tokens) ──▶ [PREFILL: paralelo, compute-bound] ──▶ Token 1 (TTFT)
                                                                    │
                         [DECODE: secuencial, memory-bound] ◀───────┘
                         Token 2 ──▶ Token 3 ──▶ ... ──▶ Token N
```

---

## 2. El KV-Cache y cómo calcular VRAM real

En la fase *decode*, sin optimizaciones, el modelo tendría que recalcular las claves ($K$) y valores ($V$) de atención de todos los tokens anteriores en cada paso. Para evitarlo, la GPU guarda esas matrices en memoria: eso es el **KV-Cache**.

### Presupuesto de VRAM para servir un modelo

La memoria GPU total que necesitas es la suma de tres bloques:

```text
VRAM_total ≈ Memoria_pesos + Memoria_KV_cache + Overhead_activaciones (~15-20 %)
```

1. **Memoria de pesos:**
   $$\text{Bytes pesos} = N_{\text{parámetros}} \times \text{bytes por parámetro}$$
   - En **FP16 / BF16** (2 bytes): un modelo 8B ocupa ~16 GB; un 70B ocupa ~140 GB.
   - En **FP8 / INT8** (1 byte): un 8B ocupa ~8 GB; un 70B ocupa ~70 GB.
   - En **INT4 / Q4** (~0.5 bytes): un 8B ocupa ~4–4.5 GB; un 70B ocupa ~35–40 GB.
2. **Memoria del KV-Cache (crece con longitud de contexto × usuarios simultáneos):**
   $$\text{Bytes KV} = 2 \times n_{\text{capas}} \times n_{\text{kv\_heads}} \times d_{\text{head}} \times \text{seq\_len} \times \text{batch\_size} \times \text{bytes\_dtype}$$
   *(El factor 2 es por K y V; las arquitecturas modernas usan **GQA — Grouped-Query Attention**, con menos `kv_heads` que `q_heads`, reduciendo el KV-cache entre 4x y 8x).*

> **Error clásico en producción:** ver que un modelo 8B en 4-bit ocupa 5 GB, meterlo en una GPU de 8 GB y descubrir que colapsa en cuanto entran 10 usuarios simultáneos con contextos de 16 000 tokens porque **el KV-cache agotó la VRAM**.

---

## 3. Cuantización: reducir memoria y acelerar *decode*

La **cuantización** almacena los pesos con menos bits (por ejemplo, pasando de `float16` a `int8` o `int4`). Como la fase *decode* está limitada por el ancho de banda de memoria, leer pesos 4 veces más pequeños no solo ahorra VRAM, sino que **acelera la generación hasta 2–3x**.

| Formato | Bits | Uso típico | Pérdida de calidad |
|---|---|---|---|
| **BF16 / FP16** | 16 bits | Referencia estándar en GPUs modernas. | Ninguna (base). |
| **FP8** | 8 bits | Producción en GPUs Hopper/Ada (H100, L40S): casi sin pérdida y muy rápido. | Prácticamente nula. |
| **AWQ / GPTQ (INT4)** | 4 bits | Serving en GPU con **vLLM** para maximizar concurrencia y reducir GPUs necesarias. | Muy pequeña si se calibra bien. |
| **GGUF (Q4_K_M, Q5_K_M, Q8_0)** | 4–8 bits | Ejecución local en CPU / Apple Silicon / GPU doméstica (**llama.cpp**, **Ollama**). | Muy baja en `Q4_K_M` / `Q5_K_M`. |

---

## 4. Motores de Serving: Ollama vs. vLLM

No uses un servidor local de desarrollo para atender tráfico concurrente de producción:

- **Ollama / llama.cpp:** fantásticos para **desarrollo local, privacidad en portátil y prototipos de 1–3 usuarios**. Instalación en 1 minuto, soporta GGUF y expone API compatible con OpenAI.
- **vLLM / SGLang / TensorRT-LLM:** diseñados para **producción multi-usuario en GPU**. Incorporan tres optimizaciones críticas:
  1. **Continuous Batching (batching dinámico):** en lugar de esperar a que terminen todas las respuestas de un lote para empezar las siguientes, inserta nuevas peticiones en cuanto una termina (incrementando el *throughput* 5–10x).
  2. **PagedAttention:** gestiona el KV-cache en bloques paginados (como la memoria virtual de un sistema operativo), eliminando la fragmentación de VRAM y permitiendo muchos más usuarios concurrentes.
  3. **Prefix Caching automático:** reutiliza el KV-cache del `system_prompt` compartido entre distintos usuarios.

---

## 5. Cuándo autohospedar vs. usar APIs comerciales

| Factor | API comercial (OpenAI / Anthropic / Gemini / Groq) | Self-hosting (vLLM en GPUs propias/cloud) |
|---|---|---|
| **Tráfico bajo o impredecible** | Mucho más barato (pagas por token). | Caro (pagas GPU encendida 24/7 aunque nadie la use). |
| **Volumen alto y constante** | El costo mensual escala linealmente. | Puede ser 3–5x más barato con buena utilización. |
| **Privacidad / regulación estricta** | Depende de contratos ZDR (Zero Data Retention). | Control total: los datos nunca salen de tu red. |
| **Capacidad máxima (razonamiento complejo)** | Modelos frontera siguen liderando en tareas muy abiertas. | Modelos open-weight (especialmente afinados) compiten excelente en tareas específicas. |

Una arquitectura madura suele ser **híbrida**: modelos open-weight en vLLM (o APIs rápidas baratas) para el 80 % del tráfico repetitivo, y un modelo frontera para el 20 % más complejo.

---

## Cómo sabes que dominas este tema

- Explicas la diferencia entre *prefill* (*compute-bound*) y *decode* (*memory-bound*) y qué métrica afecta cada uno.
- Calculas la VRAM necesaria sumando pesos cuantizados, KV-cache y concurrencia.
- Eliges el formato de cuantización (FP8, AWQ, GGUF) y el motor adecuado (Ollama vs. vLLM) según el escenario.
- Justificas con números cuándo conviene usar una API externa frente a desplegar modelos propios.
