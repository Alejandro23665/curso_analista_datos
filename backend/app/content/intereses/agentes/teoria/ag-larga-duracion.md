# Agentes de larga duración

La mayoría de los tutoriales muestran agentes que responden en 5 segundos dentro de una petición HTTP. Pero los agentes más valiosos en el mundo real trabajan durante **minutos, horas o días**: investigan 40 fuentes, migran un módulo entero de código, procesan un lote de 500 documentos o esperan a que un gerente apruebe un gasto al día siguiente.

Si corres ese agente dentro de un endpoint normal de FastAPI en memoria, **cualquier reinicio del servidor, timeout de red o caída de la API del LLM pierde todo el trabajo hecho**. Para resolverlo necesitas **ejecución durable** (*durable execution*).

---

## 1. Por qué fallan los agentes largos hechos de forma ingenua

Imagina un agente que lleva 12 pasos hechos (ha gastado \$1,50 en tokens y ya envió un correo) y en el paso 13 la API del LLM devuelve `503 Service Unavailable` o tu contenedor se reinicia por un despliegue:
- **Sin persistencia:** pierdes el historial, el plan y los resultados de los 12 pasos.
- **Si reintentas desde el principio sin idempotencia:** vuelves a pagar los 12 pasos **y envías el correo dos veces**.

---

## 2. Los cuatro pilares de un agente de larga duración

### 2.1 Puntos de guardado (*Checkpointing*) tras cada paso

El estado completo del agente (plan actual, historial de mensajes, paso en curso, resultados de herramientas, tokens consumidos) se guarda en base de datos (**PostgreSQL / Redis**) después de **cada paso**. Si el proceso muere, otro *worker* lee el último checkpoint y retoma exactamente en el paso 13.

```
[Paso 1] ─► guardar(cp_1) ─► [Paso 2] ─► guardar(cp_2) ─► 💥 caída del worker
                                                               │
Nuevo worker lee cp_2 ─────────────────────────────────────────▼─► [Paso 3] ─► guardar(cp_3)
```

### 2.2 Ejecución en segundo plano: API + Cola + Worker

Una petición HTTP **no espera** 20 minutos a que termine el agente:
1. `POST /runs` crea un registro de ejecución (`status="queued"`), mete el `run_id` en una cola y responde `202 Accepted` en 50 ms.
2. Un **worker** independiente ejecuta los pasos del agente y actualiza el estado.
3. El cliente consulta el progreso vía `GET /runs/{id}`, SSE o recibe un webhook al finalizar.

### 2.3 Idempotencia en herramientas con efectos secundarios

Si un worker se cae justo después de crear un ticket o cobrar una factura, pero antes de guardar el checkpoint, al reintentar volverá a llamar a esa herramienta. Toda herramienta de escritura debe recibir una **clave de idempotencia** (`idempotency_key = f"{run_id}:{step_index}"`): si el sistema externo ya procesó esa clave, devuelve el resultado anterior en lugar de duplicar la acción.

### 2.4 Pausas largas y aprobación humana (*Human-in-the-Loop*)

Cuando el agente llega a una acción sensible (ej. *"Publicar cambios"* o *"Aprobar reembolso de \$500"*):
1. Guarda el checkpoint con `status = "waiting_approval"` y la acción pendiente.
2. **Libera completamente el worker** (no consume RAM ni CPU mientras espera).
3. Notifica a un humano (Slack, correo, panel web).
4. Cuando el humano aprueba o rechaza — aunque hayan pasado **14 horas** — un endpoint `POST /runs/{id}/approve` encola de nuevo el `run_id` y el agente retoma exactamente donde se quedó.

---

## 3. Herramientas para ejecución durable en producción

| Herramienta | Cómo funciona | Cuándo elegirla |
|---|---|---|
| **LangGraph Checkpointers** (`PostgresSaver`) | Persiste el estado del grafo en PostgreSQL en cada nodo y soporta `interrupt()` | Ya usas LangGraph y quieres persistencia + *human-in-the-loop* integrados |
| **Temporal / Restate / Inngest** | Motores de ejecución durable: guardan el historial de cada actividad (llamada a LLM o tool) y reproducen el estado ante fallos | Sistemas críticos en producción con cientos de agentes largos, cron jobs y reintentos complejos |
| **Cola propia (Celery / RQ / Dramatiq) + PostgreSQL** | Tú guardas el estado JSON por paso en Postgres y reencolas el siguiente paso | Quieres control total con pocas dependencias externas |

---

## 4. Gestión de contexto en tareas largas (evitar la degradación)

En un agente que da 40 pasos, el historial crece sin control y la calidad se degrada (*context rot*). Técnicas esenciales:
- **Compactación periódica:** cada $N$ pasos, resumir los pasos antiguos completados en un bloque de "estado consolidado" y descartar salidas crudas viejas de herramientas.
- **Memoria en archivos / artefactos externos:** guardar resultados intermedios en disco o base de datos y pasar al LLM solo las rutas o resúmenes, leyendo el detalle únicamente cuando lo necesite.
- **Presupuestos estrictos:** fijar `max_steps`, `max_tokens_total`, `max_cost_usd` y `max_wall_time` por ejecución.

---

## 5. Errores frecuentes

| Error | Consecuencia | Solución |
|---|---|---|
| Mantener un agente largo dentro de una petición HTTP abierta | Timeouts del navegador/proxy y pérdida total del trabajo | Patrón `202 Accepted` + cola + worker |
| Hacer `time.sleep()` esperando aprobación humana | Bloquea workers y se pierde si reinicias el contenedor | Persistir estado `waiting_approval`, liberar worker y reanudar por evento |
| Reintentar pasos con efectos secundarios sin `idempotency_key` | Correos, pagos o tickets duplicados | Clave determinista `run_id:step` en cada acción de escritura |
| No compactar el historial tras 20+ pasos | Explota el costo y el modelo pierde el objetivo original | Compactación + memoria externa + presupuesto máximo de costo |
