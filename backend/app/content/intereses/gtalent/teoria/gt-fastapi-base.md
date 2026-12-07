# FastAPI desde cero: rutas, Pydantic y manejo de errores

FastAPI se ha convertido en el estándar moderno de Python para crear APIs y microservicios de datos e IA. Su éxito en pruebas técnicas de 2 a 3 horas se debe a tres razones muy concretas:

1. **Usa *type hints* estándar de Python** (`curso_id: int`, `precio: float`) para convertir y validar automáticamente todo lo que llega por HTTP.
2. **Usa Pydantic por debajo:** si un cliente envía un dato mal formado, FastAPI responde solo con un `422` detallado antes de que se ejecute una sola línea de tu función.
3. **Genera documentación interactiva automática en `/docs`** (Swagger UI), así que puedes probar y demostrar tu API sin perder tiempo configurando Postman.

---

## 1. Qué pasa por dentro cuando llega una petición

Antes de memorizar decoradores, visualiza el viaje completo de una petición HTTP en FastAPI:

```text
Cliente (Navegador / Frontend / curl)
   │  POST /cursos  {"titulo": "FastAPI Pro", "precio": 49.9}
   ▼
Uvicorn (servidor ASGI que escucha en el puerto 8000)
   │
   ▼
FastAPI (enrutador + validación Pydantic)
   ├─ ¿El JSON cumple CursoCreate?
   │    ├─ NO  → Devuelve 422 Unprocessable Entity automáticamente
   │    └─ SÍ  → Llama a tu función crear_curso(payload)
   ▼
Tu función devuelve un dict o modelo Pydantic
   │
   ▼
FastAPI lo convierte a JSON y responde con el status_code (ej. 201)
```

Entender este flujo te quita el miedo a la "magia": FastAPI no hace nada misterioso; simplemente **valida la entrada**, **ejecuta tu función Python normal** y **serializa la salida a JSON**.

---

## 2. Tu primera API completa paso a paso

Crea un archivo `main.py` y revisa cada bloque con calma:

```python
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(
    title="API de Cursos G-Talent",
    version="1.0.0",
)

# Almacenamiento temporal en memoria (útil para prototipos rápidos)
CURSOS_DB: dict[int, dict] = {
    1: {"id": 1, "titulo": "Python desde Cero", "precio": 29.0, "nivel": "basico"},
    2: {"id": 2, "titulo": "FastAPI Practico", "precio": 49.0, "nivel": "intermedio"},
}


class CursoCreate(BaseModel):
    titulo: str = Field(..., min_length=3, max_length=120, description="Nombre del curso")
    precio: float = Field(..., ge=0, description="Precio en USD (>= 0)")
    nivel: str = Field(default="basico", pattern="^(basico|intermedio|avanzado)$")


@app.get("/health", tags=["Sistema"])
def health():
    return {"status": "ok"}


@app.get("/cursos", tags=["Cursos"])
def listar_cursos(
    nivel: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    cursos = list(CURSOS_DB.values())
    if nivel:
        cursos = [c for c in cursos if c["nivel"] == nivel.lower()]
    return {
        "total": len(cursos),
        "items": cursos[offset : offset + limit],
    }


@app.get("/cursos/{curso_id}", tags=["Cursos"])
def obtener_curso(curso_id: int):
    if curso_id not in CURSOS_DB:
        raise HTTPException(status_code=404, detail=f"Curso {curso_id} no encontrado")
    return CURSOS_DB[curso_id]


@app.post("/cursos", status_code=status.HTTP_201_CREATED, tags=["Cursos"])
def crear_curso(payload: CursoCreate):
    nuevo_id = max(CURSOS_DB.keys(), default=0) + 1
    curso = {"id": nuevo_id, **payload.model_dump()}
    CURSOS_DB[nuevo_id] = curso
    return curso
```

Para arrancarlo en tu terminal (dentro del entorno virtual `.venv`):

```powershell
uvicorn main:app --reload
```

* `main` es el nombre del archivo (`main.py`).
* `app` es el nombre de la variable `app = FastAPI(...)`.
* `--reload` reinicia el servidor automáticamente cada vez que guardas cambios.

Abre **http://127.0.0.1:8000/docs** y prueba cada ruta con el botón *Try it out*.

---

## 3. Path parameters vs. Query parameters vs. Request Body

Una confusión habitual al empezar es dónde va cada dato en una petición HTTP:

| Tipo | Dónde aparece | Ejemplo en FastAPI | Cuándo usarlo |
|---|---|---|---|
| **Path parameter** | Dentro de la ruta `/cursos/42` | `def obtener(curso_id: int):` | Identificar **un recurso concreto** (obligatorio) |
| **Query parameter** | Tras `?` en `/cursos?nivel=basico&limit=5` | `def listar(nivel: str \| None = None, limit: int = 10):` | **Filtros, búsquedas, orden y paginación** (normalmente opcionales) |
| **Request Body** | En el cuerpo JSON de `POST`/`PUT`/`PATCH` | `def crear(payload: CursoCreate):` | Enviar **objetos complejos** o datos nuevos a guardar |

**Ojo con el orden de las rutas:** si defines `@app.get("/cursos/{curso_id}")` **antes** que `@app.get("/cursos/destacados")`, FastAPI intentará convertir `"destacados"` a `int` y fallará. Regla: **las rutas fijas siempre van antes que las rutas con `{parametro}`**.

---

## 4. Validación con Pydantic: tu mejor aliado

En FastAPI nunca recibas un `dict` crudo en un `POST`. Define siempre un modelo heredando de `BaseModel`:

```python
from pydantic import BaseModel, Field, field_validator

class EstudianteCreate(BaseModel):
    nombre: str = Field(..., min_length=2)
    email: str
    edad: int = Field(..., ge=13, le=120)

    @field_validator("email")
    @classmethod
    def validar_email(cls, v: str) -> str:
        limpio = v.strip().lower()
        if "@" not in limpio:
            raise ValueError("El correo debe contener '@'")
        return limpio
```

Mira lo que ganas gratis con esto:
* `Field(..., ge=13)` significa *"obligatorio (`...`) y mayor o igual a 13 (`ge` = greater or equal)"*. También existen `gt` (`>`), `le` (`<=`), `lt` (`<`), `min_length`, `max_length`.
* `@field_validator` te permite **limpiar y normalizar** datos al vuelo (quitar espacios, pasar correo a minúsculas) antes de que lleguen a tu lógica.
* `payload.model_dump()` convierte el objeto Pydantic en un diccionario estándar de Python (en Pydantic v1 era `.dict()`, pero en Pydantic v2 el método correcto es `.model_dump()`).

---

## 5. Manejo de errores y códigos HTTP correctos

Devolver `200 OK` con `{"error": "no existe"}` es una mala práctica que los evaluadores penalizan. Usa siempre **`HTTPException`** con el código semántico adecuado:

| Situación real | Código | Ejemplo |
|---|---|---|
| Consulta exitosa | `200 OK` | Por defecto en `@app.get` |
| Recurso creado | `201 Created` | `@app.post("/cursos", status_code=201)` |
| Recurso eliminado sin cuerpo | `204 No Content` | `@app.delete("/cursos/{id}", status_code=204)` |
| Error de negocio o archivo malo | `400 Bad Request` | `raise HTTPException(status_code=400, detail="CSV vacío")` |
| Recurso inexistente | `404 Not Found` | `raise HTTPException(status_code=404, detail="Curso no encontrado")` |
| Conflicto / duplicado | `409 Conflict` | `raise HTTPException(status_code=409, detail="Email ya registrado")` |
| JSON no cumple Pydantic | `422 Unprocessable Entity` | Lo lanza FastAPI automáticamente |

---

## 6. Estructura limpia para una prueba técnica

Aunque sea un reto de 2–3 horas, separar tu código en 3 archivos pequeños transmite inmediatamente orden profesional:

```text
proyecto/
├── main.py          # Solo rutas HTTP y traducción de errores a HTTPException
├── schemas.py       # Modelos Pydantic (CursoCreate, CursoOut)
├── services.py      # Lógica pura (crear, buscar, limpiar) fácil de testear
├── tests/
│   └── test_api.py  # 3–5 tests con TestClient
├── requirements.txt
└── README.md
```

Pasa ahora a **Práctica** para construir validadores estilo Pydantic, lógica CRUD con códigos HTTP y filtros paginados.
