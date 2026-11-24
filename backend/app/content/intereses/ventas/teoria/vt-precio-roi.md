# Estrategia de precios, Business Case y anclaje de valor

El precio es donde muchos ingenieros pierden más dinero por pura incomodidad. Como piensan en "cuántas horas me toma programarlo", cobran tarifas que parecen baratas para el cliente pero en realidad **generan desconfianza** (un precio sospechosamente bajo en B2B suena a amateur) y castigan tu propia eficiencia.

Este capítulo explica cómo fijar precios por valor, cómo estructurar pilotos pagados y *retainers*, cómo presentar 3 opciones y cómo armar un *Business Case* simple de ROI.

---

## 1. Por qué cobrar por hora te castiga

Imagina que hace un año tardabas 40 horas en montar un sistema RAG de producción y cobrabas \$40/h (\$1 600). Hoy, gracias a tu experiencia y tus plantillas, lo dejas mejor hecho y más seguro en 15 horas.
Si cobras por hora, **ganas menos cuanto mejor ingeniero eres** (\$600), y tus incentivos están al revés que los del cliente (el cliente quiere resultados rápidos; cobrar por hora premia tardar más).

### Los 4 modelos de precios en servicios tech e IA

| Modelo | Cómo funciona | Cuándo usarlo |
|---|---|---|
| **Piloto / PoC pagado (precio fijo)** | Alcance acotado de 2–4 semanas, métricas de éxito acordadas, precio fijo (p. ej. \$2 500–\$6 000). | **Ideal para clientes nuevos o proyectos de IA:** reduce el riesgo del comprador y evita trabajar gratis. |
| **Proyecto llave en mano (por valor)** | Precio fijo basado en el impacto de negocio + hitos claros (50 % inicio, 30 % entrega en staging, 20 % producción). | Cuando el alcance está completamente claro y cuantificado. |
| **Retainer mensual (soporte + mejora)** | Cuota fija mensual (p. ej. \$1 000–\$4 000/mes) por monitoreo, evals, ajustes de prompts/herramientas y nuevas automatizaciones. | Después del despliegue inicial: te da ingresos recurrentes predecibles y al cliente continuidad real. |
| **SaaS / Licencia + implementación** | Cuota inicial de despliegue (*setup fee*) + suscripción mensual por uso/asientos. | Cuando conviertes una solución repetida en producto propio. |

> **Regla sobre pilotos gratuitos:** nunca hagas un PoC gratis "a ver si después compran". Si el problema no vale ni siquiera un piloto pagado pequeño, el cliente no tiene dolor real ni compromiso para darte acceso a sus datos y su equipo.

---

## 2. El Business Case de ROI en 5 líneas

El *Champion* que habló contigo tiene que convencer al CFO o al CEO. Dale un **Business Case** tan simple y conservador que nadie pueda rebatirlo:

```text
1. Situación actual (datos del cliente):
   4 agentes dedican 2 horas/día a buscar políticas y redactar respuestas repetitivas
   = 160 horas/mes × $18/hora = $2,880/mes ($34,560/año).

2. Impacto conservador (asumiendo solo 50 % de reducción, no 90 %):
   Ahorro estimado = $1,440/mes ($17,280/año).

3. Inversión:
   Implementación: $4,500 (pago único) + operación/API/mantenimiento: $400/mes.

4. Payback (recuperación de la inversión):
   $4,500 / ($1,440 - $400) = 4.3 meses.

5. Retorno neto en el año 1:
   $17,280 - ($4,500 + $4,800) = +$7,980 netos (ROI de +86 % el primer año).
```

Observa dos claves psicológicas:
- **Usa siempre estimaciones conservadoras (50 %, no 95 %):** si prometes "ahorrar 99 %", el CFO te deja de creer; si usas números prudentes validados por ellos, el caso se vuelve irrefutable.
- **El *Payback* (meses para recuperar la inversión)** suele pesar más en PYMEs que el ROI porcentual: recuperar la inversión en 3–5 meses hace muy fácil aprobar el gasto.

---

## 3. Arquitectura de precios en 3 opciones (*Good / Better / Best*)

Cuando entregas un solo precio, la pregunta en la cabeza del comprador es: **"¿Compro o no compro?"**.
Cuando presentas **3 opciones bien diferenciadas**, la pregunta cambia a: **"¿Cuál de estas opciones encaja mejor con nosotros?"**.

| Opción | Enfoque | Ejemplo (Agente de soporte con RAG) | Precio |
|---|---|---|---|
| **Opción 1 · Piloto acotado** | Resolver el dolor mínimo con el menor riesgo. | RAG sobre 1 fuente documental + interfaz interna para el equipo + 20 evals base. | \$3 000 |
| **Opción 2 · Producción completa (Recomendada)** | La solución real que resuelve el problema de punta a punta. | Todo lo anterior + búsqueda híbrida/reranking + integración con CRM + observabilidad + capacitación. | \$6 500 |
| **Opción 3 · Enterprise / Expansión** | Ancla alta: máxima velocidad, seguridad y cobertura. | Todo lo anterior + 2 canales (web + WhatsApp) + SSO/permisos + 3 meses de optimización y evals continuos. | \$12 000 |

La **Opción 3** actúa como **ancla de valor**: hace que la Opción 2 se perciba razonable y equilibrada, y ocasionalmente un cliente con presupuesto y prisa elige directamente la Opción 3.

---

## 4. Cómo hablar de dinero sin incomodidad

- **Valida rango de presupuesto antes de escribir una propuesta:** *"Proyectos de este alcance suelen moverse entre \$5 000 y \$8 000 según integraciones. ¿Eso entra dentro del rango que tenían previsto para resolver este problema?"*
- **Di el precio y cállate:** el error clásico es decir *"Son \$6 000... aunque si te parece mucho podríamos ver un descuento"*. Di el número con calma y deja que el cliente reaccione primero.

---

## Cómo sabes que dominas este tema

- Calculas *Payback* y ROI anual conservador usando cifras confirmadas por el cliente.
- Estructuras precios por valor (piloto pagado, proyecto, *retainer*) en 3 opciones claras.
- Validas expectativas de presupuesto antes de redactar propuestas y defiendes tu tarifa sin disculparte.
