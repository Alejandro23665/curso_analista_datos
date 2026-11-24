# Demos técnicas (estilo SE / FDE) y propuestas ejecutivas

Una mala demo mata una buena venta. El error más común de los ingenieros al mostrar su trabajo es el **"tour de puerto"**: abrir la aplicación desde la pantalla de login, explicar cada botón del menú lateral, hablar 15 minutos sobre la arquitectura interna de Docker y dejar lo realmente útil para los últimos 3 minutos, cuando el comprador ya está mirando su correo.

Este capítulo enseña cómo dar **demos técnicas que cierran** (como un *Sales Engineer* o *Forward Deployed Engineer* senior) y cómo estructurar y presentar propuestas ejecutivas junto a un **Mutual Action Plan**.

---

## 1. La regla de oro de la demo técnica: empieza por el final

La atención del comprador está al 100 % en los primeros 5 minutos y cae en picado después del minuto 15. Por eso una demo profesional invierte el orden tradicional:

```text
[Mal]  Login → Configuración → Base de datos → Arquitectura → ... → Resultado (minuto 25)
[Bien] Recapitulación del dolor (2 min) → El resultado resuelto con SUS datos (5 min) → Cómo funciona por debajo (solo lo que pregunten) → Próximos pasos (5 min)
```

### Estructura de una demo de 25 minutos (modelo Tell–Show–Tell)
1. **Recapitular el Discovery (2–3 min):** *"En nuestra última llamada me contaste que hoy pierden ~15 horas semanales buscando cláusulas en contratos y respondiendo cotizaciones. Hoy te voy a mostrar exactamente cómo resolvemos esos dos puntos."*
2. **Mostrar primero el momento "ajá" (5–8 min):** usa **datos reales o muy parecidos a los del cliente** (sus propios PDFs públicos, sus nombres de productos, un caso real que mencionaron). Ejecuta el flujo y muestra el resultado final con citas verificables o la acción ejecutada.
3. **Pausar y comprobar (*Check-ins*):** cada 3–4 minutos detente y pregunta: *"¿Cómo encaja esto con lo que hace hoy tu equipo?"* o *"¿Qué tendría que cambiar aquí para que lo usaran todos los días?"*. Una demo es una conversación, no un monólogo.
4. **Capa técnica a demanda:** si hay un CTO o ingeniero en la sala, dedica 5 minutos a seguridad, privacidad de datos, latencia y mantenimiento (sin aburrir al director comercial con detalles irrelevantes).
5. **Acordar próximos pasos (5 min):** nunca termines una demo con *"bueno, ahí lo tienes, me avisas"*.

---

## 2. Propuesta ejecutiva: breve, clara y centrada en el cliente

Una propuesta B2B profesional **no es una tesis de 25 páginas sobre tu biografía**. Es un documento de **2 a 4 páginas** que un *Economic Buyer* puede leer en 3 minutos y entender de inmediato por qué aprobarlo.

### Las 6 secciones de una propuesta que cierra
1. **Resumen ejecutivo (el problema en SUS palabras):** repite el dolor exacto que te contaron en *Discovery* y el costo actual de no resolverlo.
2. **Resultados esperados y métricas de éxito:** qué va a cambiar y cómo se medirá (p. ej. `Recall@5 >= 90 %`, tiempo de respuesta `< 1 min`).
3. **Alcance y qué queda explícitamente FUERA:** listar lo que **no** incluye evita malentendidos y *scope creep* después de firmar.
4. **Opciones de inversión (3 opciones):** tabla clara con precio, entregables y condiciones de pago.
5. **Mutual Action Plan (MAP):** cronograma compartido con fechas y responsables **de ambos lados** (tu entrega depende de que el cliente te entregue accesos y datos en la semana 1).
6. **Siguientes pasos y vigencia:** validez de la propuesta (p. ej. 15 días) y cómo aprobarla.

---

## 3. El Mutual Action Plan (MAP)

Un **Mutual Action Plan** es una tabla simple de 5–8 hitos acordada **con el cliente** que convierte un "veremos" en un compromiso mutuo real:

| Semana / Fecha | Hito | Responsable | Estado |
|---|---|---|---|
| Semana 1 (Lun) | Aprobación de propuesta y pago inicial | Cliente (Economic Buyer) | Pendiente |
| Semana 1 (Mié) | Entrega de 30 documentos reales + acceso sandbox API | Cliente (IT / Champion) | Pendiente |
| Semana 2 | Despliegue de v1 en staging + revisión con 3 usuarios | Tú (FDE / AI Engineer) | Pendiente |
| Semana 3 | Ejecución de suite de 30 evals y ajustes finales | Tú + Champion | Pendiente |
| Semana 4 | Paso a producción + capacitación de 45 min al equipo | Ambos | Pendiente |

Si el cliente se resiste a poner fechas o responsables en el MAP, acabas de descubrir (antes de perder tiempo) que el proyecto no es prioridad real todavía.

---

## 4. La regla innegociable: presenta la propuesta en vivo

**Nunca envíes una propuesta por correo sin una reunión agendada para revisarla juntos.**
Cuando solo mandas un PDF por email:
- El cliente baja directo al número del precio sin leer el valor ni el ROI.
- Le surgen 3 dudas que nunca te pregunta y el trato entra en silencio eterno.

Di al terminar la demo: *"Con esto preparo la propuesta y el plan de 4 semanas. Agendemos 20 minutos el jueves a las 10:00 para revisarla juntos, resolver dudas en el momento y ajustar lo que haga falta."*

---

## Cómo sabes que dominas este tema

- Conduces una demo técnica empezando por el dolor y el resultado con datos realistas, con pausas activas (*check-ins*).
- Redactas propuestas ejecutivas de 2–4 páginas con alcance claro, exclusiones, 3 opciones y *Business Case*.
- Usas un *Mutual Action Plan* con responsables de ambos lados y presentas siempre la propuesta en vivo.
