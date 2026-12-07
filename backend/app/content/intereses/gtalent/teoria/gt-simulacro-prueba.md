# Calidad de entrega y 2 Simulacros Cronometrados (2.5 h)

Llegar al día de la prueba sabiendo Python y FastAPI es solo la mitad del partido. La otra mitad —donde muchos candidatos con buen nivel reprueban— es **cómo gestionas el reloj, cómo priorizas y cómo entregas tu código**. En una prueba técnica de 2 a 3 horas **nunca gana quien construye el sistema más ambicioso**, sino quien entrega una solución **limpia, ejecutable a la primera, bien probada y fácil de leer**.

---

## 1. Qué miran realmente los evaluadores (la rúbrica oculta)

Cuando un ingeniero de G-Talent abre tu repositorio o ZIP para corregir tu prueba, suele dedicarle entre **10 y 15 minutos**. En ese tiempo busca exactamente cinco señales:

1. **¿Arranca a la primera?** Si sigue los 3 comandos de tu `README.md` y el código corre sin errores de imports ni librerías faltantes, ya tienes medio aprobado en el bolsillo.
2. **¿Resuelve el requisito principal?** Antes de añadir adornos, ¿cumple todos los requisitos obligatorios del enunciado?
3. **¿Maneja la realidad (datos sucios y casos borde)?** ¿Qué pasa si llega un archivo vacío, un precio negativo, un correo sin `@` o un ID inexistente?
4. **¿El código es legible y modular?** Funciones cortas, nombres descriptivos, separación entre rutas (`main.py`) y lógica (`cleaner.py`), sin código muerto ni contraseñas quemadas.
5. **¿Demuestra criterio de ingeniería?** 3 a 5 tests con `pytest`, un `requirements.txt` limpio y un `README.md` que explica tus decisiones y qué mejorarías con más tiempo.

---

## 2. Plan minuto a minuto para 2.5 horas (150 minutos)

| Bloque | Minutos | Qué haces exactamente | Regla anti-bloqueo |
|---|---|---|---|
| **1. Leer y diseñar** | `0 – 15` | Lee el enunciado dos veces. Haz una lista de **Obligatorio** vs **Deseable**. Crea carpeta, `venv`, `git init` y la estructura de 3 archivos. | No escribas lógica todavía; 10 min de claridad ahorran 40 min de reescritura. |
| **2. MVP de punta a punta** | `15 – 100` | Construye el camino feliz completo lo más simple posible (leer → limpiar → devolver/guardar). Haz tu primer commit en cuanto funcione. | Si te atascas más de **10 minutos** en un detalle menor, simplifícalo, anótalo como supuesto y sigue adelante. |
| **3. Casos borde + Tests** | `100 – 130` | Protege nulos, duplicados, entradas vacías y códigos HTTP (`400`/`404`). Escribe 3–5 tests con `pytest`. | No persigas 100 % de cobertura; prueba 1 caso feliz, 1 dato sucio y 1 error (`400`/`404`). |
| **4. Pulido y entrega** | `130 – 150` | Borra `print()` de depuración, revisa `git status` (nada de `.venv` ni `.env`), redacta `README.md` y prueba correr todo desde cero. | **Nunca hagas cambios grandes en los últimos 10 minutos.** |

---

## 3. Chuleta completa de `pytest` y `TestClient`

Escribir 4 tests te toma menos de 15 minutos y te coloca automáticamente en el 20 % superior de candidatos.

### A. Probar funciones de limpieza (`tests/test_cleaner.py`)
```python
import pytest
from cleaner import limpiar_precio, procesar_csv_texto

def test_limpiar_precio_formatos():
    assert limpiar_precio("$1,250.50") == 1250.5
    assert limpiar_precio("gratis") == 0.0
    assert limpiar_precio("N/A") is None
    assert limpiar_precio(-10) is None

def test_csv_sin_columnas_lanza_error():
    with pytest.raises(ValueError, match="columnas"):
        procesar_csv_texto("email,curso\nana@mail.com,Python\n")
```

### B. Probar endpoints FastAPI y subida de CSV (`tests/test_api.py`)
`TestClient` ejecuta tu app FastAPI en memoria **sin necesidad de levantar `uvicorn`**:

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}

def test_crear_y_consultar_curso():
    resp = client.post("/cursos", json={"titulo": "FastAPI Pro", "precio": 49.0, "nivel": "intermedio"})
    assert resp.status_code == 201
    curso_id = resp.json()["id"]

    resp_get = client.get(f"/cursos/{curso_id}")
    assert resp_get.status_code == 200
    assert resp_get.json()["titulo"] == "FastAPI Pro"

def test_curso_inexistente_devuelve_404():
    resp = client.get("/cursos/9999")
    assert resp.status_code == 404

def test_subir_csv_valido():
    csv_bytes = b"email,curso,monto\nAna@Mail.com,Python,$50\nmalo,SQL,20\n"
    resp = client.post(
        "/limpiar-csv",
        files={"file": ("datos.csv", csv_bytes, "text/csv")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["reporte"]["validos"] == 1
    assert data["reporte"]["descartados"] == 1
```

Ejecuta todas las pruebas desde la raíz con:
```powershell
pytest -v
```

---

## 4. Plantilla de `README.md` ganador

Copia esta estructura y llénala en los últimos 10 minutos de tu prueba:

```markdown
# Prueba Técnica · [Nombre del reto]

Solución en Python / FastAPI para [resumen en 1 línea].

## Requisitos
- Python 3.11+

## Instalación y ejecución local
```bash
python -m venv .venv
.venv\Scripts\activate      # En Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload   # o: python etl.py datos.csv
```
Documentación interactiva disponible en `http://127.0.0.1:8000/docs`.

## Ejecutar pruebas
```bash
pytest -v
```

## Decisiones técnicas y supuestos
- Se separó la lógica de limpieza (`cleaner.py`) de la capa HTTP (`main.py`) para facilitar pruebas unitarias y reutilización.
- Los correos se normalizan a minúsculas antes de deduplicar por `(email, curso)`.
- Las filas inválidas no detienen el proceso: se contabilizan y reportan aparte.

## Qué mejoraría con más tiempo
- Persistencia en PostgreSQL con migraciones Alembic.
- Procesamiento por lotes (*chunks*) y tareas en segundo plano para archivos grandes.
- Autenticación JWT y observabilidad con logs estructurados.
```

---

## 5. Dos simulacros cronometrados reales (hazlos antes de la prueba)

Pon un cronómetro de **2 horas y 30 minutos** en tu computadora. No uses IA para escribir la solución completa: consulta solo documentación oficial o errores puntuales, exactamente como el día real.

### Simulacro 1 · Script ETL de inscripciones (enfoque Datos)
Crea un archivo `inscripciones_raw.csv` con estos datos sucios (cópialos tal cual):

```csv
id,nombre,email,curso,monto,fecha
1,  Ana   Perez ,Ana@GTalent.NET, Python desde Cero ,$49.90,2026-05-01
1,Ana Perez,ana@gtalent.net,Python desde Cero,$49.90,2026-05-01
2,Luis Gomez,luis@mail.com,FastAPI Practico,"1,200.00",02/05/2026
3,Sofia,correo-malo,SQL Basico,35,2026-05-03
4,Pedro,pedro@mail.com,,50,2026-05-04
5,Marta,marta@mail.com,Pandas Pro,-20,2026-05-05
6,Diego,diego@mail.com,Python desde Cero,gratis,fecha-rota
7,Elena,ELENA@mail.com,FastAPI Practico,USD 75.50,2026-05-06
```

**Tu entregable en 2.5 horas:**
1. Un módulo `cleaner.py` y un ejecutable `etl.py` que lea `inscripciones_raw.csv`, limpie nombres, correos, precios y fechas, elimine duplicados por `(email, curso)` y separe válidos de rechazados.
2. Exportar `inscripciones_limpias.csv`, `inscripciones_rechazadas.csv` y `resumen.json` (con `total_entrada`, `validos`, `rechazados`, `ingresos_totales` e `ingresos_por_curso`).
3. Al menos 3 tests con `pytest` + `requirements.txt` + `README.md`.

### Simulacro 2 · Mini API FastAPI de catálogo y limpieza CSV (enfoque Backend)
**Tu entregable en 2.5 horas:**
1. Estructura modular: `main.py`, `schemas.py`, `cleaner.py` y `routers/cursos.py`.
2. Endpoints:
   * `GET /health` → `{"status": "ok"}`.
   * CRUD completo de cursos (`GET /cursos?nivel=...`, `GET /cursos/{id}`, `POST /cursos` con Pydantic y `201`, `PATCH /cursos/{id}`, `DELETE /cursos/{id}` con `204`).
   * `POST /inscripciones/limpiar-csv` que reciba `UploadFile`, valide extensión `.csv` y columnas obligatorias (`email`, `curso`, `monto`), devuelva `datos_limpios` + `reporte` y responda `400` ante archivo inválido.
3. Al menos 4 tests con `TestClient` + `requirements.txt` + `README.md`.

---

## 6. Cómo defender tu prueba si hay entrevista técnica posterior

Al terminar cada simulacro, tómate 3 minutos para responder en voz alta estas 3 preguntas (son las más repetidas en revisiones de código):
1. *"¿Por qué separaste el código en estos archivos?"*
2. *"¿Qué pasa si mañana te llegan 500.000 filas en el CSV en vez de 30?"* (Respuesta: leer por *chunks*, procesar en segundo plano con `BackgroundTasks`/cola y guardar en BD en lotes).
3. *"¿Qué fue lo más difícil o qué mejorarías si tuvieras un día más?"*

Completa ahora los ejercicios de **Práctica** y marca cada ítem de la checklist final cuando completes tus simulacros.
