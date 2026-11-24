# Proyecto Capstone 1: Sistema RAG empresarial con evals y citas

Este primer proyecto integrador reúne todo lo que has trabajado hasta el módulo 5 (Python asíncrono, FastAPI, PostgreSQL, SDK de LLMs, Structured Outputs, Context Engineering, RAG de producción y multimodalidad) en **una pieza real de portafolio**.

Un reclutador o cliente técnico ve decenas de demos de "sube un PDF y pregúntale cosas" que fallan a la tercera pregunta. Lo que marca la diferencia profesional es construir un sistema que:
1. **Recupera bien** (ingesta limpia, chunking contextual, búsqueda híbrida BM25 + vectorial + RRF y *reranking*).
2. **Cita sus fuentes de forma verificable** y se niega a inventar cuando no hay evidencia.
3. **Demuestra su calidad con números** mediante una suite reproducible de evaluación antes y después de cada mejora.

La guía está dividida en **6 fases** con entregables concretos y una rúbrica al final. Planifica entre **16 y 20 horas** (unos 4–5 días de trabajo enfocado).

---

## Fase 0: elegir el corpus documental y definir el alcance (2 h)

No uses un único PDF de ejemplo ni texto inventado por un LLM: un RAG se prueba con **documentos reales que tengan tablas, secciones largas, códigos y preguntas ambiguas**.

### Buenos candidatos de corpus (20–50 documentos)
- Documentación técnica real de un producto open-source (por ejemplo, 30 páginas Markdown de FastAPI, PostgreSQL o Stripe).
- Manuales públicos de políticas, preguntas frecuentes y términos de un sector concreto (e-commerce, banca, logística o salud).
- Normativa laboral, fiscal o procedimientos operativos internos (si tienes documentos reales sin datos privados de terceros).

### Qué entra y qué queda fuera

| En el alcance del Capstone 1 | Fuera de alcance (para después) |
|---|---|
| Ingesta de Markdown y PDFs (incluyendo tablas) | Conectores en vivo a Google Drive / Notion |
| PostgreSQL con `pgvector` + `tsvector` (BM25/FTS) | Clúster distribuido de Elasticsearch |
| Búsqueda híbrida + RRF + reranker | Fine-tuning del modelo de embeddings |
| API FastAPI + interfaz web sencilla con citas clicables | Gestión compleja de roles multi-empresa |
| Golden dataset (30+ preguntas) + script de evals | Dashboard BI de analítica histórica |

**Entregable de Fase 0:** Un `README.md` inicial o `ADR.md` de una página que especifique el corpus elegido, el tipo de usuario final, las 5 clases de preguntas que debe responder (hechos simples, códigos/términos exactos, tablas, comparaciones y preguntas sin respuesta) y el stack exacto.

---

## Fase 1: ingesta estructurada y chunking contextual (3 h)

La calidad de tu RAG queda limitada para siempre por lo que metas en la base de datos. Si cortas un documento cada 500 caracteres sin mirar encabezados ni tablas, ningún modelo posterior arreglará el desastre.

### Estructura recomendada del proyecto

```text
rag-empresarial/
  app/
    main.py            # endpoints /ingest, /query, /health
    config.py          # variables de entorno con pydantic-settings
    db.py              # conexión PostgreSQL + creación de tablas/índices
    ingest/
      parser.py        # extracción limpia de PDF / Markdown preservando títulos y tablas
      chunker.py       # división por secciones + prefijo contextual + metadatos
    retrieval/
      hybrid.py        # búsqueda léxica (tsvector) + vectorial (pgvector) + RRF
      reranker.py      # segunda etapa con cross-encoder
    generation/
      answer.py        # prompt con citas estrictas + Structured Outputs + verificador
  evals/
    golden_set.jsonl   # >= 30 casos reales con doc_ids esperados y respuesta de referencia
    run_evals.py       # calcula Recall@5, MRR, precisión de citas y resistencia a alucinación
  tests/               # pruebas unitarias (chunker, RRF, verificador de citas)
  docker-compose.yml   # PostgreSQL con imagen pgvector/pgvector:pg16
  .env.example
  README.md
```

### Esquema mínimo en PostgreSQL

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE documents (
    id          TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    source_url  TEXT,
    updated_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE chunks (
    id          BIGSERIAL PRIMARY KEY,
    doc_id      TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    section     TEXT NOT NULL,
    position    INT NOT NULL,
    content     TEXT NOT NULL,          -- texto limpio con prefijo contextual
    metadata    JSONB DEFAULT '{}'::jsonb,
    embedding   VECTOR(1536),           -- ajusta a la dimensión de tu modelo de embeddings
    fts         TSVECTOR GENERATED ALWAYS AS (to_tsvector('spanish', content)) STORED
);

CREATE INDEX idx_chunks_fts ON chunks USING GIN (fts);
CREATE INDEX idx_chunks_embedding ON chunks USING HNSW (embedding vector_cosine_ops);
```

### Reglas de ingesta obligatorias
1. **Idempotencia:** si re-ejecutas la ingesta del mismo documento (por ejemplo tras actualizarlo), reemplaza sus chunks sin crear duplicados.
2. **Prefijo contextual:** cada chunk empieza con su jerarquía (`Documento: Política de Envíos | Sección: Devoluciones Internacionales\n...`) antes de calcular su embedding y su `tsvector`.
3. **Tablas intactas:** no partas una tabla Markdown a mitad de fila; si una tabla es muy larga, repite la fila de encabezados en cada fragmento.

**Entregable de Fase 1:** Comando reproducible `python -m app.ingest.run ./data` que carga todo el corpus en PostgreSQL y reporta documentos procesados, chunks generados y tamaño promedio en tokens.

---

## Fase 2: línea base (baseline) y suite de evaluación (3 h)

Antes de construir búsqueda híbrida ni reranking, **construye el evaluador y mide una línea base simple** (solo búsqueda vectorial). Sin línea base, no puedes demostrar que tus mejoras técnicas sirvieron para algo.

### Diseñar el *golden dataset* (`evals/golden_set.jsonl`)
Crea al menos **30 casos reales** revisados a mano, repartidos así:
- **10 preguntas directas** cuya respuesta está en un párrafo concreto.
- **6 preguntas con códigos, siglas o términos exactos** (donde la búsqueda vectorial pura suele fallar y BM25 brilla).
- **5 preguntas sobre cifras o tablas** (precios, límites, plazos).
- **4 preguntas de síntesis/comparación** que requieren 2 fragmentos distintos.
- **5 preguntas fuera de dominio / sin respuesta en el corpus** (para medir si el sistema sabe decir *"No tengo información suficiente en los documentos"* en lugar de inventar).

Cada línea del archivo guarda:

```json
{
  "id": "q-07",
  "category": "codigo_exacto",
  "question": "¿Qué significa el código de error ERR-4092 al sincronizar?",
  "expected_doc_ids": ["guia-errores-api"],
  "unanswerable": false,
  "reference_answer": "Indica expiración del token de refresco; requiere reautenticación OAuth."
}
```

### Métricas que imprime `evals/run_evals.py`
1. **`Recall@5`** sobre las preguntas contestables.
2. **`MRR`** (*Mean Reciprocal Rank*) del primer documento esperado.
3. **`Citation Validity`:** porcentaje de respuestas donde **todas** las citas `[n]` existen en los fragmentos entregados y al menos una cita acompaña cada afirmación clave.
4. **`Abstention Accuracy`:** porcentaje de las 5 preguntas sin respuesta donde el sistema se abstuvo correctamente sin alucinar.
5. **Latencia p50 / p95 y costo total** de correr la suite completa.

**Entregable de Fase 2:** Primera fila de tu tabla de experimentos (**v1 — Baseline vectorial**) con los números reales guardados en `evals/results_v1.json`.

---

## Fase 3: búsqueda híbrida (BM25 + vectorial + RRF) y reranking (4 h)

Ahora mejora el *retrieval* de forma sistemática, midiendo después de **cada** cambio:

1. **Iteración v2 — Chunking contextual:** si en v1 probaste con chunking simple, mide cuánto sube `Recall@5` al añadir el prefijo de documento y sección.
2. **Iteración v3 — Búsqueda híbrida con RRF:**
   - Ejecuta en paralelo (`asyncio.gather` o una sola consulta SQL CTE) el top-25 por `fts` (`ts_rank_cd`) y el top-25 por similitud coseno (`embedding <=> $1`).
   - Fusiona ambos rankings con **Reciprocal Rank Fusion** (`k = 60`).
   - Verifica especialmente cuánto mejora la categoría `codigo_exacto`.
3. **Iteración v4 — Reranking en segunda etapa:**
   - Toma el top-20 resultante de RRF y pásalo por un *cross-encoder* (API de reranking o modelo local ligero) para quedarte con el **top-5 final**.
   - Registra el impacto tanto en `MRR` como en la latencia p95.
4. **Filtros de metadatos:** soporta un filtro opcional (por ejemplo `categoria` o `doc_id`) aplicado en la cláusula `WHERE` de PostgreSQL antes del ranking.

**Entregable de Fase 3:** Tabla real de 4 iteraciones (v1 → v4) con los números obtenidos en tu corpus, demostrando con datos qué aportó cada técnica.

---

## Fase 4: generación fiel, citas verificables e interfaz (3 h)

Con un *retrieval* sólido, construye la capa de respuesta:

1. **Prompt estricto + Structured Output:** pide al modelo devolver un esquema validado con:
   - `answer`: texto con citas explícitas `[1]`, `[2]` referidas a los fragmentos entregados.
   - `cited_indices`: lista de enteros citados.
   - `sufficient_evidence`: booleano (`false` si el contexto no basta).
2. **Verificador determinista en código:** antes de devolver la respuesta al cliente, comprueba que ningún índice citado esté fuera de rango (`1..len(chunks)`). Si `sufficient_evidence == false`, fuerza un mensaje claro de abstención sin citas inventadas.
3. **Trazabilidad mínima:** cada llamada a `POST /query` registra en logs estructurados (o en una tabla `query_logs`) la consulta, IDs recuperados, latencia de retrieval, latencia del LLM, tokens y costo estimado.
4. **Interfaz web limpia:** un buscador sencillo donde el usuario escribe una pregunta, ve la respuesta y puede hacer clic en `[1]`, `[2]` para inspeccionar el fragmento original y el título del documento.

**Entregable de Fase 4:** API `POST /query` + interfaz funcional en local con citas clicables y verificación automática.

---

## Fase 5: pruebas, empaquetado y documentación de portafolio (2 h)

1. **Pruebas unitarias (`pytest`):** al menos pruebas para el chunker, la fusión RRF, el verificador de citas y el endpoint `/health`.
2. **Arranque en un comando:** `docker compose up --build` levanta PostgreSQL (`pgvector`) + backend y deja la app usable sin pasos mágicos.
3. **README de nivel profesional:** incluye diagrama de arquitectura, cómo correr ingesta y evals, **la tabla real de experimentos v1–v4**, y un apartado breve de *"Qué falló y cómo lo diagnostiqué"* con 2 casos reales de tu corpus.

---

## Rúbrica de autoevaluación

| Criterio | Insuficiente | Sólido (listo para portafolio) | Sobresaliente |
|---|---|---|---|
| **Ingesta y datos** | Trocea cada N caracteres rompiendo tablas y encabezados; duplica al re-ingerir. | Chunking por secciones con prefijo contextual, metadatos e ingesta idempotente. | Incluye PDFs complejos con tablas limpias y filtros de metadatos en SQL. |
| **Retrieval** | Solo búsqueda vectorial simple sin medir. | Búsqueda híbrida (BM25 + vectorial + RRF) + reranker en dos etapas. | Añade reescritura de consultas conversacionales y demuestra mejora medible en `MRR`. |
| **Fidelidad y citas** | Citas en texto libre sin validar; inventa respuestas cuando no hay datos. | Structured Output + verificador automático de citas + abstención controlada. | Enlaza cada cita al fragmento exacto en la UI y logra >= 80 % en preguntas sin respuesta. |
| **Evaluación** | Probó 3 preguntas a mano en el navegador. | Golden dataset de >= 30 casos + script reproducible + tabla comparativa v1–v4. | Evalúa también regresiones en CI y reporta latencia p95 y costo por consulta. |
| **Ingeniería** | Scripts sueltos con claves hardcodeadas. | Estructura modular, `.env.example`, Docker Compose y pruebas unitarias en verde. | Desplegado públicamente con demo en vivo o vídeo corto de 2 minutos. |

## Errores típicos que debes evitar

- **Optimizar el prompt antes de medir el retrieval:** si el documento correcto no llega en el top-5, ningún prompt del mundo hará que el LLM acierte.
- **Evaluar con preguntas inventadas después de ver los chunks:** escribe primero preguntas naturales como las haría un usuario real; si no, tus métricas estarán infladas artificialmente.
- **Dejar un RAG sin casos "sin respuesta":** el mayor miedo de cualquier empresa con IA son las alucinaciones; demostrar que tu sistema sabe callarse cuando falta evidencia vale oro en entrevistas.
