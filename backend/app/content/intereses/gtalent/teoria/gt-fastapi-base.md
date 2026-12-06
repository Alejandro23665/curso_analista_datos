# FastAPI desde cero: rutas, Pydantic y manejo de errores

FastAPI es uno de los frameworks más amigables para pruebas técnicas cortas porque **valida los datos automáticamente** usando *type hints* de Python y **genera documentación interactiva (`/docs`)** sin que tengas que instalar Postman.

---

## 1. Tu primera API en 15 líneas

Crea un archivo `main.py` y escribe esto:

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="API de Cursos")

# Base de datos temporal en memoria (útil para prototipos rápidos)
CURSOS_DB: dict[int, dict] = {}


class CursoCreate(BaseModel):
    titulo: str = Field(..., min_length=3, max_length=120)
    precio: float = Field(..., ge=0)
    nivel: str = Field(default="basico")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/cursos")
def listar_cursos(nivel: str | None = None, limit: int = 10):
    cursos = list(CURSOS_DB.values())
    if nivel:
        cursos = [c for c in cursos if c["nivel"] == nivel]
    return {"total": len(cursos), "items": cursos[:limit]}


@app.get("/cursos/{curso_id}")
def obtener_curso(curso_id: int):
    if curso_id not in CURSOS_DB:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    return CURSOS_DB[curso_id]


@app.post("/cursos", status_code=201)
def crear_curso(payload: CursoCreate):
    nuevo_id = len(CURSOS_DB) + 1
    curso = {"id": nuevo_id, **payload.model_dump()}
    CURSOS_DB[nuevo_id] = curso
    return curso
```

Arráncalo en tu terminal con:

```powershell
uvicorn main:app --reload
```

Abre **http://127.0.0.1:8000/docs** en tu navegador: verás todos tus endpoints listos para probar con un clic (*Try it out*).

---

## 2. Los 4 conceptos que te evaluarán en FastAPI

### A. Path parameters vs. Query parameters
* **Path parameter:** `/cursos/{curso_id}` → identifica un recurso específico (obligatorio).
* **Query parameter:** `/cursos?nivel=basico&limit=10` → filtra, ordena o pagina (normalmente con valor por defecto).

### B. Validación automática con Pydantic (`BaseModel`)
Cuando recibes un `POST` o `PUT`, nunca recibas un `dict` crudo. Define un modelo Pydantic:
* Si falta un campo obligatorio o el tipo está mal (ej. `precio: "gratis"` en vez de número), FastAPI responde automáticamente **`422 Unprocessable Entity`** con un mensaje claro.
* `Field(..., ge=0, min_length=3)` aplica reglas de negocio en una sola línea.

### C. Códigos HTTP y `HTTPException`
No devuelvas `200 OK` para todo ni dejes que un `KeyError` cause un `500`:

| Situación | Código HTTP | Cómo hacerlo en FastAPI |
|---|---|---|
| Lectura exitosa | `200` | Por defecto en `@app.get` |
| Recurso creado | `201` | `@app.post("/cursos", status_code=201)` |
| Dato o archivo inválido | `400` | `raise HTTPException(status_code=400, detail="...")` |
| No encontrado | `404` | `raise HTTPException(status_code=404, detail="...")` |
| Recurso duplicado | `409` | `raise HTTPException(status_code=409, detail="...")` |
| Error de esquema Pydantic | `422` | Automático de FastAPI |

### D. Separar archivos cuando crece un poco
En una prueba de 2–3 horas, esta estructura de 3 archivos se ve limpia y profesional sin sobrecomplicar:

```text
proyecto/
├── main.py        # Rutas FastAPI (capa HTTP)
├── schemas.py     # Modelos Pydantic (entrada/salida)
├── services.py    # Lógica de negocio / limpieza de datos
├── tests/
│   └── test_api.py
├── requirements.txt
└── README.md
```

Pasa a **Práctica** para afianzar validación de payloads, códigos HTTP y lógica de filtros.
