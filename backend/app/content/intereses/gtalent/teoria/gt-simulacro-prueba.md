# Calidad de entrega y 2 Simulacros Cronometrados (2.5 h)

En una prueba técnica de 2 a 3 horas **no gana quien escribe el código más complejo**, sino quien entrega una solución que **funciona a la primera, está limpia, maneja errores y se entiende en 30 segundos**.

---

## 1. Cómo administrar el reloj (plan minuto a minuto)

Para una prueba de **2.5 horas (150 minutos)**:

| Bloque | Tiempo | Qué hacer |
|---|---|---|
| **1. Leer y diseñar** | `0–15 min` | Lee el enunciado dos veces. Separa **requisitos obligatorios** de extras. Define tus 2 o 3 archivos y crea el `venv`. |
| **2. MVP funcional** | `15–100 min` | Construye el flujo completo de principio a fin lo más simple posible. Verifica que corre de punta a punta antes de pulir. |
| **3. Casos borde + Tests** | `100–130 min` | Protege nulos, duplicados, entradas vacías y errores HTTP. Escribe 3 tests con `pytest`. |
| **4. Limpieza y README** | `130–150 min` | Limpia `print` de depuración, genera `requirements.txt`, escribe el `README.md` y prueba ejecutar todo desde cero. |

---

## 2. Chuleta rápida de `pytest` (toma 10 minutos y suma muchísimo)

Para probar una función de limpieza (`tests/test_cleaner.py`):

```python
from cleaner import limpiar_precio

def test_limpiar_precio_valido():
    assert limpiar_precio("$1,200.50") == 1200.5

def test_limpiar_precio_invalido():
    assert limpiar_precio("N/A") is None
```

Para probar un endpoint FastAPI sin levantar servidor (`tests/test_api.py`):

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}

def test_curso_no_encontrado():
    resp = client.get("/cursos/999")
    assert resp.status_code == 404
```

Ejecútalo con `pytest -v`.

---

## 3. Plantilla de `README.md` ganador (copia y adapta)

```markdown
# Prueba Técnica · [Nombre del proyecto]

## Cómo ejecutar en local
1. Crear y activar entorno virtual:
   python -m venv .venv
   .venv\Scripts\activate
2. Instalar dependencias:
   pip install -r requirements.txt
3. Ejecutar:
   uvicorn main:app --reload   # o: python limpiar.py datos.csv

## Cómo correr las pruebas
pytest -v

## Decisiones y supuestos
- Los correos se normalizan a minúsculas para deduplicar.
- Los registros inválidos no detienen el proceso; se contabilizan en el reporte.

## Qué mejoraría con más tiempo
- Persistencia en PostgreSQL con migraciones.
- Procesamiento por lotes (chunks) para archivos de gran tamaño.
```

---

## 4. Dos simulacros cronometrados (hazlos antes de la prueba real)

Pon un cronómetro de **2 horas y 30 minutos** y hazlos en tu computadora sin saltar pasos:

### Simulacro 1 · Script ETL de inscripciones (enfoque Datos)
* **Contexto:** G-Talent exporta un archivo `inscripciones_raw.csv` con 30 filas que contienen: nombres con espacios extra, correos en mayúsculas o sin `@`, cursos vacíos, montos con `$` o negativos, fechas mezcladas (`2026-05-01`, `01/05/2026`, `invalida`) y registros repetidos.
* **Entregable:**
  1. Un script `etl.py` que lea el CSV, limpie y normalice los datos, elimine duplicados por `(email, curso)` y guarde `inscripciones_limpias.csv` y `rechazadas.csv`.
  2. Un archivo `resumen.json` con `total_entrada`, `validos`, `rechazados`, `ingresos_totales` e `ingresos_por_curso`.
  3. 3 tests en `pytest` y un `README.md`.

### Simulacro 2 · Mini API de catálogo y carga masiva (enfoque FastAPI)
* **Contexto:** Construir un microservicio en FastAPI para gestionar cursos y cargar inscripciones desde CSV.
* **Entregable:**
  1. `GET /health` → `{"status": "ok"}`.
  2. `POST /cursos` (validado con Pydantic, `201`) y `GET /cursos?nivel=...` (con filtro opcional).
  3. `POST /inscripciones/limpiar-csv` que reciba un `UploadFile`, valide columnas obligatorias (`email`, `curso`, `monto`), limpie las filas y devuelva `datos_limpios` + `reporte` de calidad (`400` si el archivo o columnas son inválidas).
  4. 3 tests con `TestClient` + `README.md`.

Completa los ejercicios de **Práctica** y la checklist final antes de agendar tu prueba con G-Talent.
