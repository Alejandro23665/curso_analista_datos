# Arranque rápido en Python: listas, diccionarios, funciones y errores

Si hace mucho tiempo que no escribes código, **no necesitas estudiar un libro entero de Python** para aprobar una prueba técnica de 2 a 3 horas. En la práctica, el 80 % de lo que escribirás tanto en un script de datos como en un endpoint de FastAPI se apoya en cinco piezas concretas.

> **Regla de oro de este plan:** 80 % escribir código con tus manos, 20 % leer. Cada vez que veas un ejemplo abajo, intenta reescribirlo sin mirar o resuelve enseguida los ejercicios de la pestaña *Práctica*.

---

## 1. Tu entorno local en 3 comandos

Antes de escribir una sola línea de una prueba técnica, crea una carpeta limpia y un **entorno virtual** (`venv`). Así evitas conflictos entre versiones de librerías y puedes generar un `requirements.txt` exacto.

```powershell
mkdir prueba_gtalent
cd prueba_gtalent
python -m venv .venv
.venv\Scripts\activate
pip install fastapi uvicorn pydantic pandas requests pytest python-multipart
```

Para comprobar que todo funciona, crea `hola.py` con `print("Listo")` y ejecútalo con `python hola.py`.

---

## 2. Listas y diccionarios: cómo viajan los datos reales

Casi toda API (JSON) y casi todo CSV leído fila por fila se representa en Python como una **lista de diccionarios**:

```python
estudiantes = [
    {"id": 1, "nombre": "Ana", "progreso": 80, "activo": True},
    {"id": 2, "nombre": "Luis", "progreso": None, "activo": False},
]
```

Las operaciones que usarás todo el tiempo:

| Operación | Código seguro | Por qué importa |
|---|---|---|
| Leer una clave que puede faltar | `est.get("progreso", 0)` | Evita `KeyError` si la clave no viene en el JSON |
| Limpiar texto | `" ".join(texto.split())` | Quita espacios extremos y espacios dobles internos |
| Normalizar correo | `correo.strip().lower()` | Permite comparar y deduplicar sin fallos |
| Contar ocurrencias | `conteo[k] = conteo.get(k, 0) + 1` | Patrón clásico para métricas y resúmenes |
| Detectar duplicados rápido | `vistos = set()` | Buscar en un `set` es instantáneo ($O(1)$) |

**Trampa frecuente con `.get()`:** si la clave existe pero su valor es `None` (como `"progreso": None`), `est.get("progreso", 0)` devuelve `None`, **no** `0`. Cuando un campo puede venir nulo, escribe:

```python
progreso = est.get("progreso")
if progreso is None:
    progreso = 0
```

---

## 3. Funciones limpias con *type hints*

En una prueba técnica nunca pongas toda la lógica suelta en un solo archivo de 150 líneas. Divide el trabajo en funciones cortas que hagan **una sola cosa** y devuelvan un resultado claro:

```python
def normalizar_correo(correo: str) -> str:
    limpio = correo.strip().lower()
    if "@" not in limpio:
        raise ValueError(f"Correo inválido: {correo!r}")
    return limpio
```

Los *type hints* (`correo: str`, `-> str`) hacen tu código más legible para el evaluador y son obligatorios en FastAPI y Pydantic.

---

## 4. `try / except`: evita que un dato sucio rompa todo el programa

En los datos del mundo real siempre llega un precio que dice `"N/A"`, un campo vacío o un `None`. En vez de dejar que el programa se detenga, envuelve la conversión riesgosa en un `try / except` específico:

```python
def a_numero(valor) -> float | None:
    try:
        num = float(valor)
    except (ValueError, TypeError):
        return None
    return num if num >= 0 else None
```

**Regla:** captura excepciones concretas (`ValueError`, `TypeError`, `KeyError`) y nunca uses un `except:` vacío que oculte errores de programación reales.

---

## 5. Leer y escribir JSON y CSV con la librería estándar

Incluso sin instalar nada, Python trae `json` y `csv`:

```python
import csv
import json

# Leer JSON
with open("entrada.json", "r", encoding="utf-8") as f:
    datos = json.load(f)

# Guardar JSON bonito
with open("salida.json", "w", encoding="utf-8") as f:
    json.dump(datos, f, ensure_ascii=False, indent=2)

# Leer CSV como diccionarios
with open("datos.csv", "r", encoding="utf-8", newline="") as f:
    filas = list(csv.DictReader(f))
```

Ahora pasa a la pestaña **Práctica** y resuelve los ejercicios de este tema sin prisa pero escribiendo cada línea tú mismo.
