# Modelos de razonamiento

Hasta hace poco todos los LLMs respondían de golpe, token tras token, dedicando casi el mismo cómputo a *"¿Cuál es la capital de Perú?"* que a *"Encuentra el fallo de concurrencia en este sistema distribuido"*. Los **modelos de razonamiento** (*reasoning models*, entrenados con aprendizaje por refuerzo para "pensar" antes de responder) cambiaron las reglas: generan **tokens de pensamiento** internos (*thinking / reasoning tokens*) antes de emitir la respuesta final o llamar a una herramienta.

Saber cuándo usarlos — y cuándo **no** — es clave para diseñar agentes rápidos, precisos y rentables.

---

## 1. Cómo funcionan y qué es el *test-time compute*

Un modelo tradicional escala su capacidad durante el **entrenamiento** (más parámetros y más datos). Un modelo de razonamiento además escala en **tiempo de inferencia** (*test-time compute*): cuanto más difícil es el problema, más tokens de razonamiento puede invertir para descomponer el problema, probar hipótesis, detectar contradicciones y corregirse antes de responder.

En la API esto suele controlarse con un parámetro de **esfuerzo de razonamiento** (`reasoning_effort`: `low` / `medium` / `high`, o un `thinking_budget` en tokens):

| Nivel de esfuerzo | Latencia típica | Costo en tokens | Uso recomendado |
|---|---|---|---|
| **Sin razonamiento / `none`** | < 1–2 s | Muy bajo | Clasificación simple, extracción directa, chat rápido |
| **Bajo (`low`)** | 2–5 s | Moderado | Tool calling con varios parámetros, enrutamiento con matices |
| **Medio (`medium`)** | 5–15 s | Medio-alto | Planificación de agente, generación de código, análisis de documentos |
| **Alto (`high`)** | 15–60+ s | Alto | Depuración profunda, arquitectura, matemáticas/lógica compleja, auditoría |

**Detalle crítico de facturación:** los tokens de pensamiento suelen cobrarse **como tokens de salida** (los más caros), aunque el usuario final no los vea completos. Un turno con 4.000 tokens de pensamiento y 150 tokens de respuesta cuesta 4.150 tokens de salida.

---

## 2. Cómo cambia la forma de escribir prompts

Los trucos clásicos de *prompt engineering* para modelos estándar pueden ser **contraproducentes** con modelos de razonamiento:

| En modelos estándar | En modelos de razonamiento |
|---|---|
| Pedir *"piensa paso a paso"* (*Chain-of-Thought* manual) | **No hace falta** (y a veces empeora o duplica el pensamiento interno) |
| Dar 8 ejemplos *few-shot* muy rígidos | Preferir instrucciones claras de **objetivo, restricciones y formato de salida** |
| Micro-gestionar cada paso lógico | Describir el **qué** y los **criterios de éxito**, dejando que el modelo planifique el **cómo** |
| Meter contexto desordenado | Dar contexto limpio y delimitado; el ruido induce sobre-pensamiento |

---

## 3. Modelos de razonamiento dentro de un agente

El patrón más rentable en producción es el **enrutamiento híbrido** (combinar modelos de razonamiento con modelos rápidos):

1. **Planificador / Evaluador = modelo de razonamiento:** decide el plan inicial, revisa si el resultado cumple las restricciones o diagnostica por qué falló una herramienta.
2. **Ejecutor / Extractor = modelo rápido sin razonamiento:** formatea JSON, resume fragmentos de RAG o responde turnos simples en menos de 1 segundo.

### Razonamiento intercalado con herramientas (*Interleaved Thinking*)

Los agentes modernos pueden razonar **entre llamadas a herramientas**: piensan → llaman a `buscar_logs` → leen el resultado → vuelven a razonar para descartar una hipótesis → llaman a `leer_archivo` → dan la solución. Esto dispara la precisión en depuración e investigación, pero requiere poner un **presupuesto máximo de tokens y pasos** para que un problema ambiguo no consuma 50.000 tokens de pensamiento.

---

## 4. Cuándo NO usar un modelo de razonamiento

- **Chat en tiempo real o voz:** esperar 12 segundos a que empiece a hablar destruye la experiencia.
- **Tareas mecánicas repetitivas:** extraer nombre y fecha de 10.000 facturas con un modelo de razonamiento multiplica el costo 10× sin mejorar la precisión.
- **Clasificación binaria simple:** un modelo ligero bien evaluado logra >98% en 200 ms.

---

## 5. Errores frecuentes

| Error | Por qué falla | Solución |
|---|---|---|
| Usar `reasoning_effort="high"` para todos los turnos | Latencia brutal y factura disparada | Ajustar esfuerzo dinámicamente según la complejidad de la tarea |
| Ignorar los tokens de pensamiento en el cálculo de costos | El presupuesto real sale 5× mayor al estimado | Medir `reasoning_tokens` / `thinking_tokens` en cada traza |
| Escribir prompts llenos de *"piensa paso a paso"* | Infla tokens y a veces confunde al razonador interno | Dar objetivo claro, restricciones y criterios de verificación |
| No fijar un `max_output_tokens` suficiente | El modelo gasta todo el límite pensando y se corta antes de responder | Reservar presupuesto explícito para pensamiento + respuesta final |
