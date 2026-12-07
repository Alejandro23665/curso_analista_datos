# FastAPI profesional: CRUD completo, APIRouter, Depends y Base de Datos

Construir un archivo `main.py` con dos rutas es un gran primer paso, pero en proyectos reales (y en pruebas técnicas más completas) necesitas pasar al siguiente nivel: **CRUD completo (`PUT`/`PATCH`/`DELETE`)**, **protección de salidas con `response_model`**, **organización modular con `APIRouter`**, **inyección de dependencias (`Depends`)** y **persistencia en base de datos con SQLAlchemy**.

---

## 1. CRUD completo: `PUT` vs `PATCH` y `DELETE`

Todo recurso REST completo soporta cinco operaciones estándar:

| Verbo HTTP | Ruta | Código éxito | Comportamiento esperado |
|---|---|---|---|
| `GET` | `/cursos` | `200 OK` | Lista paginada con filtros opcionales |
| `GET` | `/cursos/{id}` | `200 OK` | Devuelve un recurso o lanza `404` |
| `POST` | `/cursos` | `201 Created` | Crea un recurso y lo devuelve con su `id` |
| `PUT` | `/cursos/{id}` | `200 OK` | **Reemplaza** el recurso completo (todos los campos) |
| `PATCH` | `/cursos/{id}` | `200 OK` | **Actualiza parcialmente** solo los campos enviados |
| `DELETE` | `/cursos/{id}` | `204 No Content` | Elimina el recurso sin cuerpo (`return None`) |

### Cómo diseñar tus esquemas Pydantic sin repetir código
Un patrón limpio y profesional es crear una base común y heredar de ella:

```python
from pydantic import BaseModel, ConfigDict, Field

class CursoBase(BaseModel):
    titulo: str = Field(..., min_length=3, max_length=120)
    precio: float = Field(..., ge=0)
    nivel: str = Field(default="basico")

class CursoCreate(CursoBase):
    pass

class CursoUpdate(BaseModel):
    # En PATCH todos los campos son opcionales
    titulo: str | None = Field(default=None, min_length=3, max_length=120)
    precio: float | None = Field(default=None, ge=0)
    nivel: str | None = None

class CursoOut(CursoBase):
    # from_attributes=True permite leer directamente objetos SQLAlchemy
    model_config = ConfigDict(from_attributes=True)
    id: int
```

### Por qué `response_model` es obligatorio en APIs reales
Imagina una tabla `usuarios` con columnas `id`, `email`, `nombre`, `password_hash`, `es_admin`. Si devuelves el objeto de base de datos sin `response_model`, **fugas `password_hash` en el JSON**.

Al declarar:
```python
@router.get("/{usuario_id}", response_model=UsuarioOut)
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    ...
```
FastAPI **filtra y valida la respuesta** automáticamente: solo saldrán los campos definidos en `UsuarioOut`, aunque el objeto original tenga 20 columnas más.

### El truco de `PATCH` con `exclude_unset=True`
En una actualización parcial, el cliente puede mandar solo `{"precio": 39.9}`. Si iteras sobre `payload.model_dump(exclude_unset=True)`, modificas **únicamente** lo que vino en el JSON y dejas intactos `titulo` y `nivel`:

```python
cambios = payload.model_dump(exclude_unset=True)
for campo, valor in cambios.items():
    setattr(curso_db, campo, valor)
```

---

## 2. Modularizar tu API con `APIRouter`

Cuando pasas de 4 endpoints a 15 o 30, tener todo en `main.py` vuelve imposible encontrar nada. FastAPI resuelve esto con **`APIRouter`**, que funciona exactamente como una mini-aplicación que luego conectas a `main.py`.

Estructura profesional recomendada:

```text
app/
├── main.py             # Punto de entrada: instancia FastAPI e incluye routers
├── database.py         # Conexión SQLAlchemy, SessionLocal y get_db()
├── models.py           # Modelos de tablas (SQLAlchemy ORM)
├── schemas.py          # Contratos HTTP (Pydantic)
└── routers/
    ├── __init__.py
    ├── cursos.py       # APIRouter(prefix="/cursos", tags=["Cursos"])
    └── usuarios.py     # APIRouter(prefix="/usuarios", tags=["Usuarios"])
```

En `routers/cursos.py`:
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import CursoDB
from schemas import CursoCreate, CursoOut, CursoUpdate

router = APIRouter(prefix="/cursos", tags=["Cursos"])

@router.get("/", response_model=list[CursoOut])
def listar(offset: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return db.query(CursoDB).offset(offset).limit(limit).all()

@router.patch("/{curso_id}", response_model=CursoOut)
def actualizar(curso_id: int, payload: CursoUpdate, db: Session = Depends(get_db)):
    curso = db.get(CursoDB, curso_id)
    if not curso:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    for campo, valor in payload.model_dump(exclude_unset=True).items():
        setattr(curso, campo, valor)
    db.commit()
    db.refresh(curso)
    return curso

@router.delete("/{curso_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(curso_id: int, db: Session = Depends(get_db)):
    curso = db.get(CursoDB, curso_id)
    if not curso:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    db.delete(curso)
    db.commit()
    return None
```

Y en `main.py`:
```python
from fastapi import FastAPI
from routers import cursos

app = FastAPI(title="Plataforma G-Talent")
app.include_router(cursos.router)
```

Además de mantener el código ordenado, `tags=["Cursos"]` agrupa todos esos endpoints bajo una sección colapsable en `/docs`.

---

## 3. Inyección de dependencias (`Depends`): cómo funciona por dentro

`Depends(...)` significa: *"antes de ejecutar este endpoint, FastAPI, ejecuta esta función auxiliar y pásame su resultado como argumento"*.

Tiene tres usos estrella en cualquier API real:
1. **Abrir y cerrar conexiones a base de datos** (`db: Session = Depends(get_db)`).
2. **Autenticación y permisos** (`usuario = Depends(get_current_user)`).
3. **Parámetros compartidos** (por ejemplo, paginación `offset`/`limit` reutilizada en 10 endpoints).

### El patrón `try / yield / finally` para sesiones de base de datos
Mira lo que hace este generador en `database.py`:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# En local puedes usar SQLite sin instalar servidor; en producción solo cambias la URL a PostgreSQL
DATABASE_URL = "sqlite:///./app.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # solo necesario en SQLite
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db        # 1. Entrega la sesión al endpoint
    finally:
        db.close()      # 2. Siempre se ejecuta al terminar, haya error o no
```

¿Por qué `yield` y no `return`? Porque si usaras `return db`, nunca podrías cerrar la conexión después de que el endpoint responda, y en pocas horas agotarías el límite de conexiones de PostgreSQL.

---

## 4. Modelo SQLAlchemy vs. Esquema Pydantic (no los confundas)

Al principio confunde ver dos clases casi iguales (`CursoDB` y `CursoOut`), pero cumplen papeles completamente distintos:

| Característica | Modelo SQLAlchemy (`models.py`) | Esquema Pydantic (`schemas.py`) |
|---|---|---|
| **Qué representa** | Una **tabla** en la base de datos | Un **JSON** que entra o sale por HTTP |
| **Dónde vive** | Capa de persistencia (SQL) | Capa de API / validación |
| **Ejemplo** | `CursoDB` con `id`, `costo_interno`, `creado_en` | `CursoCreate` (entrada), `CursoOut` (salida pública) |

Y en `models.py` (sintaxis moderna de SQLAlchemy 2.0):

```python
from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class CursoDB(Base):
    __tablename__ = "cursos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    titulo: Mapped[str] = mapped_column(String(120), nullable=False)
    precio: Mapped[float] = mapped_column(Float, nullable=False)
    nivel: Mapped[str] = mapped_column(String(30), default="basico")
```

Para crear las tablas automáticamente al arrancar en desarrollo o en una prueba técnica, añade en `main.py`: `Base.metadata.create_all(bind=engine)`. (En producción con datos existentes se usan migraciones con **Alembic**).

Pasa a **Práctica** para implementar `PATCH`/`DELETE`, un filtro `response_model` y el generador `get_db()`.
