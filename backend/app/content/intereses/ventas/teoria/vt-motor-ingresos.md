# El motor de ingresos: MQL vs. SQL, Sales Enablement y Sales Ops vs. RevOps

Cuando trabajas con empresas de tecnología o entras a un equipo comercial como **Forward Deployed Engineer**, **Sales Engineer** o fundador, vas a escuchar estos términos todos los días: **MQL, SQL, Sales Enablement, Sales Ops y RevOps**.

No son palabras de moda vacías: describen cómo una empresa convierte atención en ingresos predecibles. Entender el sistema completo te permite hablar de tú a tú con directores comerciales y detectar dónde está el verdadero cuello de botella de un negocio.

---

## 1. El embudo de ingresos y la diferencia entre Lead, MQL, SAL y SQL

En B2B no todos los contactos están listos para comprar. Mezclar curiosos con compradores reales destruye la productividad del equipo de ventas. Por eso el embudo separa etapas con **criterios objetivos**:

```text
Visitante / Contacto ──▶ Lead ──▶ MQL ──▶ SAL ──▶ SQL ──▶ Oportunidad (Pipeline) ──▶ Cliente
```

| Etapa | Significado | Qué ha ocurrido realmente | Dueño |
|---|---|---|---|
| **Lead** | Contacto básico | Alguien dejó su correo o está en tu lista de prospección. No sabes si encaja ni si tiene interés real. | Marketing / SDR |
| **MQL** *(Marketing Qualified Lead)* | Lead calificado por marketing | Encaja con tu ICP **y** mostró intención de interés (descargó una guía técnica, asistió a un webinar, visitó la página de precios varias veces, pidió una demo). | Marketing |
| **SAL** *(Sales Accepted Lead)* | Aceptado por ventas | Un SDR/AE revisó el MQL, confirmó que los datos son reales y aceptó trabajarlo activamente (acuerdo *SLA* entre Marketing y Ventas). | SDR / Ventas |
| **SQL** *(Sales Qualified Lead)* | Lead calificado por ventas | Ya hubo una conversación real y se verificó que tiene **dolor concreto, encaje técnico/negocio y voluntad de explorar una solución** (pasa a oportunidad en el pipeline). | AE / Ventas |

### El fallo más común entre Marketing y Ventas
Marketing celebra haber generado 300 MQLs descargando un PDF gratuito, y Ventas se queja de que "ninguno sirve".
La solución profesional es un **SLA (acuerdo de nivel de servicio)** explícito:
- Marketing se compromete a pasar MQLs que cumplan criterios de **encaje (ICP)** + **intención**.
- Ventas se compromete a contactar cada MQL en menos de X horas (por ejemplo, < 2 h en leads de "pedir demo") y registrar en el CRM el motivo exacto si lo descarta.

---

## 2. Qué es Sales Enablement

**Sales Enablement** es la función (y el conjunto de procesos, contenidos y herramientas) dedicada a **darle al equipo comercial todo lo necesario para vender mejor y más rápido**.

En lugar de que cada vendedor improvise sus respuestas y presentaciones desde cero, Sales Enablement construye activos reutilizables basados en lo que realmente cierra ventas:

- **Playbooks de venta:** guías paso a paso por ICP o producto (preguntas de *discovery*, objeciones frecuentes, casos de uso).
- **Battlecards (tarjetas de batalla):** hojas de 1 página para competir contra rivales concretos (dónde ganamos nosotros, dónde son fuertes ellos, trampas que evitar y preguntas que exponen sus debilidades).
- **Casos de éxito cuantificados:** historias cortas de clientes reales (*Problema → Solución → Métrica lograda*).
- **Plantillas y calculadoras de ROI:** correos probados, estructuras de propuesta, demos grabadas y calculadoras de retorno.
- **Formación y *onboarding*:** entrenar a nuevos vendedores (y a equipos comerciales cuando se lanza una nueva función de IA) para reducir el tiempo hasta su primera venta (*ramp time*).

> **Si eres FDE o fundador:** documentar tus 3 mejores casos de éxito, una calculadora de ROI y tus respuestas a las 5 objeciones típicas **es tu propio Sales Enablement**.

---

## 3. Sales Ops vs. Revenue Ops (RevOps)

A medida que una empresa crece, el equipo comercial necesita infraestructura, datos limpios, CRM bien configurado y pronósticos fiables. Aquí aparecen **Sales Ops** y **RevOps**:

| Dimensión | Sales Ops *(Sales Operations)* | Revenue Ops *(RevOps)* |
|---|---|---|
| **Alcance** | Solo el departamento de **Ventas**. | Todo el ciclo de ingresos: **Marketing + Ventas + Customer Success**. |
| **Qué gestiona** | CRM (etapas, campos), asignación de territorios/cuentas, cálculo de comisiones, pronósticos (*forecasting*) y automatización comercial. | Arquitectura unificada de datos (de primer clic hasta renovación), herramientas conectadas, atribución real, embudo único y métricas globales de ingresos. |
| **Problema que evita** | Que los vendedores pierdan horas en tareas administrativas o trabajen con un CRM caótico. | **Los silos:** que Marketing use unas métricas, Ventas otras y Customer Success otras, perdiendo contexto del cliente en cada traspaso. |
| **Mentalidad** | Optimizar la eficiencia del equipo de ventas. | Optimizar la **eficiencia de todo el motor de ingresos** (CAC, LTV, conversión punta a punta y retención). |

Un AI Engineer que entiende RevOps puede construir automatizaciones de altísimo valor para empresas B2B (enriquecimiento automático de leads, resumen de llamadas hacia el CRM, alertas de riesgo de *churn*), porque habla el idioma exacto de sus métricas.

---

## 4. Métricas esenciales del pipeline que debes saber calcular

1. **Tasa de conversión por etapa:** `% MQL → SQL` y `% SQL → Cerrado ganado` (*Win Rate*). Te dice exactamente dónde se rompe el embudo.
2. **Valor ponderado del pipeline (*Weighted Pipeline*):** cada oportunidad se multiplica por la probabilidad real de su etapa (p. ej. Discovery 20 %, Propuesta 50 %, Negociación 80 %).
3. **Cobertura de pipeline (*Pipeline Coverage*):** `Pipeline abierto / Meta de ventas`. Si tu *Win Rate* es 25 %, necesitas al menos **4x** de cobertura en pipeline para cumplir tu meta.
4. **Velocidad de ventas (*Sales Velocity*):**
   $$\text{Velocidad} = \frac{\text{Oportunidades} \times \text{Ticket promedio} \times \text{Win Rate}}{\text{Ciclo de venta (días)}}$$
   Esta ecuación te muestra las **únicas 4 palancas** para facturar más rápido: más oportunidades calificadas, ticket promedio más alto, mayor *win rate* o ciclo de venta más corto.

---

## Cómo sabes que dominas este tema

- Explicas sin dudar la diferencia entre Lead, MQL, SAL y SQL y cómo se evita el conflicto entre Marketing y Ventas.
- Sabes qué construye **Sales Enablement** (*playbooks*, *battlecards*, casos de éxito) y cómo crear tu versión mínima como independiente o FDE.
- Distingues **Sales Ops** de **Revenue Ops (RevOps)** y calculas cobertura de pipeline, valor ponderado y velocidad de ventas.
