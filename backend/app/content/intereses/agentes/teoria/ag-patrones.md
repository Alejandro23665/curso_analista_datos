# Patrones de diseño de agentes

Cuando la gente oye "agente de IA", suele imaginar un único bucle autónomo donde el modelo decide absolutamente todo. En producción, ese enfoque falla más de lo que funciona: es caro, lento, impredecible y difícil de depurar. Los equipos con experiencia construyen sistemas de IA combinando **patrones de diseño bien definidos** — muchos de ellos flujos controlados (*workflows*) — y solo dan autonomía abierta donde de verdad aporta valor.

Este capítulo organiza los patrones que se usan hoy en ingeniería de agentes, cómo elegir entre ellos y cómo reconocer cuándo **no** necesitas un agente.

---

## 1. El espectro: de flujo fijo a agente autónomo

No todo problema necesita el mismo grado de libertad para el modelo. Conviene pensar en un continuo:

| Nivel | Quién controla los pasos | Ejemplo típico | Costo y predictibilidad |
|---|---|---|---|
| **1. Llamada única aumentada** | Tu código (1 llamada + RAG/tools) | Responder una pregunta sobre documentación | Muy barato, muy predecible |
| **2. Flujo fijo (*Workflow*)** | Tu código define el grafo de pasos | Clasificar ticket → buscar datos → redactar respuesta | Predecible, fácil de medir |
| **3. Flujo con decisiones del LLM** | Tu código define ramas; el LLM elige cuál tomar | Router de soporte + subflujos especializados | Buen equilibrio entre control y flexibilidad |
| **4. Agente autónomo (bucle)** | El LLM decide qué herramienta usar y cuántas veces | Depurar un bug en un repositorio desconocido | Flexible, pero caro y más variable |

**Regla de oro:** empieza siempre por el nivel más bajo que resuelva el problema. Añade autonomía solo cuando el número de pasos o la ruta **no se puedan conocer de antemano**.

---

## 2. Los seis patrones fundamentales

### 2.1 Encadenamiento de prompts (*Prompt Chaining*)

Divides una tarea compleja en pasos secuenciales donde la salida de un paso es la entrada del siguiente. Entre cada paso puedes poner **validaciones deterministas** (comprobar JSON, longitud, reglas de negocio).

```
Entrada ─► [Paso 1: Extraer requisitos] ─► (Validar JSON) ─► [Paso 2: Generar borrador] ─► [Paso 3: Revisar tono] ─► Salida
```

- **Cuándo usarlo:** la tarea se descompone limpiamente en subtareas fijas (generar informe, traducir y verificar, extraer datos y formatearlos).
- **Ventaja:** cada prompt es corto, especializado y fácil de evaluar por separado.

### 2.2 Enrutamiento (*Routing*)

Un paso ligero (a menudo un modelo rápido y barato, o incluso un clasificador) analiza la entrada y la dirige a un flujo, prompt o modelo especializado.

```
                ┌─► [Ruta A: Facturación (modelo barato + API pagos)]
Entrada ─► [Router] ─┼─► [Ruta B: Soporte técnico (RAG docs)]
                └─► [Ruta C: Caso complejo (modelo de razonamiento)]
```

- **Cuándo usarlo:** llegan peticiones de tipos muy distintos y mezclar todas las instrucciones en un solo prompt degrada la calidad.
- **Ventaja:** reduce drásticamente el costo (no usas el modelo más caro para un saludo o una pregunta trivial) y evita prompts gigantes.

### 2.3 Paralelización (*Sectioning* y *Voting*)

Ejecutas varias llamadas al LLM a la vez con `asyncio.gather` y luego combinas sus resultados. Tiene dos variantes:
- **Sectioning (dividir el trabajo):** por ejemplo, un modelo analiza seguridad de un PR, otro revisa rendimiento y otro revisa estilo; al final se juntan los tres informes.
- **Voting (votación / consenso):** ejecutas el mismo análisis 3 veces (o con 3 modelos distintos) para decisiones de alto impacto (moderación, clasificación crítica) y decides por mayoría.

### 2.4 Plan-and-Execute (Planificar y ejecutar)

En lugar de decidir paso a paso sobre la marcha (como ReAct), un modelo **planificador** crea primero una lista explícita de pasos, un **ejecutor** (frecuentemente más barato) resuelve cada paso con herramientas, y tras cada paso el planificador puede **replanificar** si encontró algo inesperado.

```
Objetivo ─► [Planificador] ─► Plan [p1, p2, p3]
                                 │
            ┌────────────────────▼────────────────────┐
            │  Ejecutor resuelve p_i con herramientas │
            │  ¿Hace falta ajustar el plan restante?  │
            └────────────────────┬────────────────────┘
                                 ▼
                         Respuesta final
```

- **Cuándo usarlo:** tareas de varios pasos donde improvisar paso a paso hace perder el foco (investigación profunda, migraciones de código, reportes complejos).
- **Ventaja:** ahorra tokens porque el modelo caro solo planifica y replanifica; el modelo ligero ejecuta.

### 2.5 Reflexión (*Evaluator-Optimizer*)

Un modelo **generador** produce una solución y un modelo **evaluador** (o una herramienta real como un compilador, linter o suite de tests) la critica con criterios claros. El generador corrige usando esa crítica hasta aprobar o alcanzar un máximo de rondas (`max_iters`, normalmente 2–3).

- **Cuándo usarlo:** cuando tienes **criterios de evaluación objetivos** (tests que pasan/fallan, esquema SQL válido, rúbrica clara) y la calidad mejora notablemente en una segunda pasada.
- **Cuidado:** si el evaluador no tiene criterios claros o feedback externo real, entra en bucles de cambios cosméticos que solo queman tokens.

### 2.6 Supervisor y trabajadores (*Orchestrator-Workers*)

Un agente **supervisor** recibe una tarea abierta, la descompone dinámicamente en subtareas, las delega a **subagentes especializados** (cada uno con su propio contexto limpio y sus propias herramientas) y sintetiza el resultado final.

- **Por qué funciona:** aísla el contexto. Si un subagente de búsqueda lee 15 páginas web, su ruido no contamina la ventana de contexto del supervisor; solo devuelve un resumen estructurado.
- **Cuándo evitarlo:** cuando las subtareas son siempre las mismas (usa paralelización fija) o cuando la latencia es crítica (cada capa de delegación añade segundos).

---

## 3. Matriz de decisión rápida

| Situación | Patrón recomendado | Por qué |
|---|---|---|
| Pasos conocidos y orden fijo | Prompt Chaining | Máximo control y depuración simple |
| Entradas muy heterogéneas | Routing | Menos costo y prompts más limpios |
| Subtareas independientes que pueden correr a la vez | Paralelización | Baja latencia total |
| Necesitas mejorar calidad con tests o rúbrica | Reflexión (Evaluator-Optimizer) | Iteración guiada con límite claro |
| Tarea larga de múltiples pasos que puede cambiar | Plan-and-Execute | Evita perder el rumbo y separa costos |
| Investigación amplia o varios dominios con herramientas distintas | Supervisor-Workers | Aísla contexto y permisos por subagente |

---

## 4. Cuándo NO usar un agente

Un agente autónomo suele ser la **peor** opción cuando:
1. **El flujo es determinista:** si siempre hay que hacer paso A → B → C, escribir código normal es 100 veces más rápido, barato y fiable.
2. **La latencia debe ser menor a 1–2 segundos:** cada vuelta del bucle de agente suma otra llamada de red al LLM.
3. **El costo de equivocarse es irreversible y no hay verificación:** transferencias, borrados o decisiones legales sin aprobación humana.
4. **Los datos de entrada están sucios o no existen herramientas confiables:** un agente no arregla una API rota ni una base de conocimiento desactualizada.

---

## 5. Errores frecuentes

| Error | Por qué falla | Solución |
|---|---|---|
| Meter un agente multi-agente para todo | Latencia alta, 5× más costo y fallos difíciles de rastrear | Empezar con flujo fijo y subir complejidad solo con datos |
| Reflexión sin criterio medible ni `max_iters` | Bucle eterno puliendo texto sin mejorar | Poner máximo 2–3 rondas y evaluar contra tests o rúbrica explícita |
| Un solo agente con 30 herramientas y 10 páginas de prompt | Confunde herramientas y olvida reglas del medio | Dividir con Router o Supervisor con 4–8 herramientas por rol |
| No separar el modelo planificador del ejecutor | Factura enorme haciendo tareas mecánicas con modelo frontier | Modelo potente para planificar/evaluar; modelo rápido para ejecutar |
