# Protocolo A2A: comunicación entre agentes

Ya conoces **MCP**, que resuelve cómo un agente se conecta a **herramientas y datos** (una base de datos, GitHub, un CRM). Pero cuando las empresas construyen múltiples agentes en equipos distintos — o con frameworks distintos (uno en LangGraph, otro en Google ADK, otro de un proveedor externo) — aparece un problema diferente: **¿cómo se descubren, negocian y delegan tareas dos agentes entre sí sin compartir código interno ni memoria?**

Para eso existe **A2A (*Agent-to-Agent Protocol*)**, un estándar abierto impulsado originalmente por Google junto con decenas de empresas y donado a la Linux Foundation.

---

## 1. MCP vs. A2A: no compiten, se complementan

Es la confusión más común al empezar: pensar que A2A reemplaza a MCP. En realidad viven en capas distintas:

| Dimensión | MCP (Model Context Protocol) | A2A (Agent-to-Agent Protocol) |
|---|---|---|
| **Conecta...** | Un **agente** con **herramientas y recursos** | Un **agente cliente** con otro **agente remoto** |
| **Tipo de interacción** | Llamada estructurada a función (`buscar_pedido(id)`) | Delegación de **tareas** que pueden ser largas, conversacionales o multi-paso |
| **Opacidad** | El cliente conoce el esquema exacto de la herramienta | El agente remoto es una **caja negra**: no expone sus prompts, ni su modelo, ni sus herramientas internas |
| **Analogía** | Darle herramientas a un empleado | Contratar a otro especialista para que resuelva un encargo completo |

En un sistema real usas **ambos**: un agente coordinador delega una tarea al agente de finanzas por **A2A**, y ese agente de finanzas usa **MCP** por dentro para consultar el ERP y generar el informe.

---

## 2. Las piezas fundamentales de A2A

### 2.1 Agent Card (`/.well-known/agent.json`)

Cada agente A2A publica una **tarjeta de presentación** en JSON en una URL estándar (`/.well-known/agent.json` o `/.well-known/agent-card.json`) para que otros agentes descubran qué sabe hacer y cómo hablarle:

```json
{
  "name": "AgenteAnalisisFinanciero",
  "description": "Analiza reportes trimestrales y calcula ratios financieros.",
  "url": "https://finanzas.ejemplo.com/a2a",
  "version": "1.2.0",
  "capabilities": { "streaming": true, "pushNotifications": true },
  "authentication": { "schemes": ["Bearer"] },
  "skills": [
    {
      "id": "resumen_trimestral",
      "name": "Resumen trimestral",
      "description": "Extrae ingresos, margen y riesgos a partir de un PDF financiero."
    }
  ]
}
```

### 2.2 Ciclo de vida de una Tarea (*Task*)

A diferencia de una simple llamada RPC que responde en 200 ms, una tarea A2A tiene **estado explícito**:

```
submitted ─► working ─► completed   (entrega Artifacts finales)
                │
                ├─► input-required  (el agente remoto necesita un dato o confirmación)
                ├─► failed          (error controlado)
                └─► canceled        (cancelada por el cliente)
```

### 2.3 Mensajes, Partes y Artefactos (*Artifacts*)

- **Messages & Parts:** la comunicación puede mezclar texto (`TextPart`), archivos/PDFs/imágenes (`FilePart`) y JSON estructurado (`DataPart`).
- **Artifacts:** los entregables producidos por la tarea (por ejemplo, un reporte JSON, un CSV o un documento generado).
- **Streaming (SSE) y Push Notifications (Webhooks):** si la tarea dura 5 segundos, el cliente escucha actualizaciones en streaming por SSE; si dura 30 minutos, registra un webhook para que el agente remoto le avise al terminar.

---

## 3. Autenticación y confianza entre agentes

Como A2A cruza fronteras entre equipos o empresas, la seguridad no puede basarse en "confianza implícita":
- El `Agent Card` declara los esquemas de autenticación soportados (**OAuth 2.0 / Bearer**, API keys, mTLS).
- Las credenciales viajan en las cabeceras HTTP, **nunca** dentro del texto del mensaje al LLM.
- **Trazabilidad propagada (`traceparent`):** el agente cliente propaga el ID de traza para poder seguir una petición a través de varios agentes remotos.
- **Límite de delegación:** hay que evitar bucles de delegación infinita (Agente A delega en B, B delega en A) usando un contador de profundidad (`max_hops`) y presupuestos de tiempo/costo.

---

## 4. Cuándo usar A2A y cuándo NO

| Usa A2A cuando... | NO uses A2A cuando... |
|---|---|
| Integras agentes creados por **equipos distintos**, en lenguajes o frameworks diferentes | Son subagentes internos dentro del **mismo servicio Python** (una llamada de función o nodo de LangGraph es mucho más rápida y simple) |
| Necesitas ocultar la lógica interna/prompts de un agente especializado como servicio | Solo quieres leer una base de datos o llamar a una API (usa **MCP** o REST directo) |
| Quieres interoperar con agentes de proveedores externos | Estás haciendo un MVP pequeño de un solo agente |

---

## 5. Errores frecuentes

| Error | Por qué falla | Solución |
|---|---|---|
| Usar A2A para llamar a una API simple | Sobrecarga innecesaria de protocolo y latencia | Usar MCP o una herramienta HTTP directa |
| No manejar el estado `input-required` | La tarea se queda colgada esperando datos | Implementar manejo explícito de turnos intermedios o timeouts |
| Delegación circular (A → B → A) | Quema presupuesto infinito en segundos | Propagar `hop_count` y cortar al superar el límite |
| Confiar ciegamente en los artefactos devueltos | Un agente externo puede devolver datos malformados o con prompt injection | Validar esquemas de entrada/salida y tratar texto externo como datos no confiables |
