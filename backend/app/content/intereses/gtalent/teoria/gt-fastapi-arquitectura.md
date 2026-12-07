# FastAPI profesional: CRUD completo, APIRouter, Depends y Base de Datos

Una vez que sabes levantar un `main.py` básico con `GET` y `POST`, el siguiente salto es pasar de un prototipo de un solo archivo a una **API real y mantenible**. Aquí cubrimos exactamente las piezas que separan un tutorial básico de un backend profesional: **CRUD completo (`PUT`/`PATCH`/`DELETE`)**, **`response_model`**, **`APIRouter`**, **inyección de dependencias (`Depends`)** y **persistencia con SQLAlchemy**.

---

## 1. CRUD completo y `response_model`

Un recurso completo soporta 5 operaciones estándar:

| Verbo | Ruta | Código éxito | Uso |
|---|---|---|---|
| `GET` | `/cursos` | `200` | Listar con filtros y paginación |
| `GET` | `/cursos/{id}` | `200` | Obtener un recurso (`404` si no existe) |
| `POST` | `/cursos` | `201` | Crear nuevo recurso |
| `PATCH` | `/cursos/{id}` | `200` | Actualizar **solo** los campos enviados |
| `DELETE` | `/cursos/{id}` | `204` | Eliminar recurso (sin cuerpo de respuesta) |

### Separar esquemas de entrada, actualización y salida
Con Pydantic conviene definir tres modelos claros:

```python
from pydantic import BaseModel, ConfigDict, Field

class CursoCreate(BaseModel):
    titulo: str = Field(..., min_length=3)
    precio: float = Field(..., ge=0)
    nivel: str = "basico"

class CursoUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=3)
    precio: float | None = Field(default=None, ge=0)
    nivel: str | None = None

class CursoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # permite leer objetos SQLAlchemy
    id: int
    titulo: str
    precio: float
    nivel: str
```

Cuando añades `response_model=CursoOut` al decorador (`@router.get("/{id}", response_model=CursoOut)`), FastAPI **filtra automáticamente la salida** y evita fugar columnas privadas (como `password_hash` o `costo_interno`).

En un `PATCH`, usa `payload.model_dump(exclude_unset=True)` para modificar únicamente los campos que el cliente sí envió.

---

## 2. Organizar el proyecto con `APIRouter`

Cuando una API crece, poner todo en `main.py` se vuelve inmanejable. Usa **`APIRouter`** para dividir por recurso:

```text
app/
├── main.py           # Crea FastAPI() e incluye los routers
├── database.py       # Motor SQLAlchemy y dependencia get_db()
├── models.py         # Tablas reales (SQLAlchemy ORM)
├── schemas.py        # Contratos HTTP (Pydantic)
└── routers/
    ├── cursos.py     # APIRouter(prefix="/cursos", tags=["Cursos"])
    └── usuarios.py   # APIRouter(prefix="/usuarios", tags=["Usuarios"])
```

En `routers/cursos.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, status

router = APIRouter(prefix="/cursos", tags=["Cursos"])

@router.delete("/{curso_id}", status_code=status.HTTP_204_NO_CONTENT)
def borrar_curso(curso_id: int):
    # lógica de borrado...
    return None
```

Y en `main.py`:

```python
from fastapi import FastAPI
from routers import cursos

app = FastAPI(title="G-Talent API")
app.include_router(cursos.router)
```

---

## 3. Inyección de dependencias (`Depends`) y SQLAlchemy

`Depends` es una de las funciones más potentes de FastAPI: te permite reutilizar lógica común (abrir/cerrar una sesión de base de datos, validar un token o compartir parámetros de paginación) sin repetir código en cada endpoint.

El patrón estándar para conectar **SQLAlchemy** (funciona igual con SQLite en local o PostgreSQL en producción):

```python
from sqlalchemy import create_engine, Integer, String, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

engine = create_engine("sqlite:///./app.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

class CursoDB(Base):
    __tablename__ = "cursos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    titulo: Mapped[str] = mapped_column(String(120), nullable=False)
    precio: Mapped[float] = mapped_column(Float, nullable=False)
    nivel: Mapped[str] = mapped_column(String(30), default="basico")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Luego cualquier endpoint recibe la sesión automáticamente:

```python
@router.post("/", response_model=CursoOut, status_code=201)
def crear_curso(payload: CursoCreate, db: Session = Depends(get_db)):
    nuevo = CursoDB(**payload.model_dump())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo
```

Con `try / yield / finally`, FastAPI garantiza que la conexión a la base de datos siempre se cierre al finalizar la petición, incluso si ocurre un error dentro del endpoint.

Pasa a **Práctica** para afianzar `PATCH`/`DELETE`, `response_model` y el generador `get_db()`.
