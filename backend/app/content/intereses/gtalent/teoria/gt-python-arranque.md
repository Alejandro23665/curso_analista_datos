# Arranque rápido en Python: listas, diccionarios, funciones y errores

Si hace mucho tiempo que no escribes código, el primer obstáculo no es la dificultad de FastAPI ni de Pandas: es **quitarse el óxido con Python** y recordar cómo pensar un problema paso a paso. La buena noticia es que no necesitas memorizar toda la documentación de Python para aprobar una prueba técnica de 2 a 3 horas.

En el 90 % de las pruebas prácticas (tanto de APIs como de limpieza de datos) vas a repetir exactamente el mismo núcleo: **leer datos**, **recorrer listas de diccionarios**, **limpiar textos y números**, **manejar errores sin que el programa se rompa** y **devolver o guardar un resultado limpio**. Este capítulo repasa ese núcleo desde cero, con ejemplos línea por línea y los errores típicos que suelen trabar a cualquiera que retoma la programación.

---

## 1. Preparar tu entorno local sin dolores de cabeza

Un error clásico al volver a programar es instalar paquetes globalmente en Windows y después no saber qué versión tienes ni qué poner en `requirements.txt`. Por eso, **antes de escribir una sola línea de código**, acostúmbrate a crear un entorno virtual (`venv`) por proyecto:

```powershell
# 1. Crear carpeta y entrar
mkdir prueba_gtalent
cd prueba_gtalent

# 2. Crear el entorno virtual llamado .venv
python -m venv .venv

# 3. Activar el entorno en PowerShell
.venv\Scripts\activate

# 4. Instalar las librerías del reto
pip install fastapi uvicorn pydantic pandas requests pytest python-multipart
```

¿Cómo sabes que funcionó? En tu terminal aparecerá `(.venv)` al principio de la línea. A partir de ese momento, todo lo que instales con `pip` vive aislado en esa carpeta.

> **Si PowerShell bloquea la activación** con un error de política de ejecución (*running scripts is disabled*), ejecuta una sola vez:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

Para guardar tus dependencias al final de la prueba, usa:
```powershell
pip freeze > requirements.txt
```
*(Mejor aún: en pruebas cortas, escribe tú mismo en `requirements.txt` solo las 4 o 5 librerías principales que instalaste, como `fastapi`, `uvicorn`, `pandas`, `requests`, `pytest` — queda mucho más limpio).*

---

## 2. Cómo piensa Python los datos: tipos, listas y diccionarios

Cuando lees un archivo JSON, recibes una petición en FastAPI o recorres un CSV con `csv.DictReader`, los datos casi siempre llegan con esta forma: **una lista de diccionarios**.

```python
estudiantes = [
    {"id": 1, "nombre": "  ana   perez ", "correo": "Ana@GTalent.NET", "progreso": 85, "activo": True},
    {"id": 2, "nombre": "Luis Gomez", "correo": "luis@mail.com", "progreso": None, "activo": True},
    {"id": 3, "nombre": "Sofia", "correo": "sin-arroba", "progreso": 40, "activo": False},
]
```

Entender cada pieza de esa estructura te ahorra horas:
* **Lista (`[...]`):** una colección ordenada de elementos. La recorres con `for est in estudiantes:`.
* **Diccionario (`{clave: valor}`):** representa **una fila** o **un objeto**. Cada clave es el nombre de una columna o campo.
* **`None`:** representa la ausencia de valor (en JSON llega como `null`, en SQL como `NULL`, en Excel como celda vacía).
* **`bool` (`True` / `False`):** banderas de estado. Ojo en Python: `isinstance(True, int)` devuelve `True` porque internamente `bool` hereda de `int`. Si alguna vez validas números estrictamente, descarta `isinstance(x, bool)`.

### La trampa número 1 con `.get()`
Muchos saben que `est["progreso"]` falla con `KeyError` si la clave no existe, así que usan `est.get("progreso", 0)`. Pero mira qué pasa con el estudiante 2 (`"progreso": None`):

```python
est = {"nombre": "Luis", "progreso": None}

est.get("progreso", 0)   # Devuelve None (¡NO 0!), porque la clave SÍ existe
```

Si intentas hacer `None >= 50`, Python lanza `TypeError: '>=' not supported between instances of 'NoneType' and 'int'`.

**Solución segura y explícita:**
```python
progreso = est.get("progreso")
if progreso is None:
    progreso = 0
```
*(Evita escribir `est.get("progreso") or 0` cuando `0` o `False` sea un valor válido distinto de vacío, aunque para números positivos funciona. Comparar con `is None` siempre es más claro).*

---

## 3. Operaciones de texto, conjuntos y conteos que usarás a diario

En pruebas técnicas de datos, el 60 % de la limpieza son strings y diccionarios. Memoriza estos 5 patrones:

### A. Limpiar espacios externos e internos
```python
raw = "   ana   MARIA   lopez  "
limpio = " ".join(raw.split()).title()
# Resultado: "Ana Maria Lopez"
```
¿Por qué `" ".join(raw.split())` es mejor que `.strip()`? Porque `.strip()` solo quita los espacios de los bordes, mientras que `.split()` sin argumentos parte por cualquier cantidad de espacios/saltos de línea y `" ".join(...)` vuelve a unir con exactamente un espacio.

### B. Normalizar correos o identificadores
```python
correo = "  Ana@GTalent.NET \n"
correo_limpio = correo.strip().lower()
# Resultado: "ana@gtalent.net"
```

### C. Contar frecuencias con un diccionario
```python
cursos = ["python", "sql", "python", "fastapi", "sql", "python"]
conteo = {}
for c in cursos:
    conteo[c] = conteo.get(c, 0) + 1
# Resultado: {"python": 3, "sql": 2, "fastapi": 1}
```

### D. Detectar duplicados en tiempo constante con `set`
Si tienes 50.000 filas y haces `if id not in lista_vistos:`, tu programa se vuelve lentísimo ($O(n^2)$). Con un `set` es instantáneo ($O(1)$):
```python
vistos = set()
unicos = []
for fila in filas:
    clave = fila["id"]
    if clave not in vistos:
        vistos.add(clave)
        unicos.append(fila)
```

### E. Comprensiones de listas (cuando la regla es corta)
```python
# Equivalente limpio a un bucle for + if + append
activos = [e["nombre"] for e in estudiantes if e.get("activo") is True]
```
Si la lógica tiene más de 2 condiciones o requiere `try/except`, **no la metas en una comprensión**: un bucle `for` normal es mucho más fácil de leer y depurar bajo presión.

---

## 4. Funciones limpias, *type hints* y cómo leer errores

En una prueba técnica, evita escribir un bloque gigante de código suelto. Divide el problema en **funciones pequeñas** que reciban argumentos y devuelvan un resultado con `return` (no solo `print`):

```python
def normalizar_usuario(nombre: str, correo: str) -> dict[str, str]:
    """Limpia nombre y correo; lanza ValueError si el correo no es válido."""
    nombre_limpio = " ".join(nombre.split()).title()
    correo_limpio = correo.strip().lower()
    if not correo_limpio or "@" not in correo_limpio:
        raise ValueError("correo invalido")
    return {"nombre": nombre_limpio, "correo": correo_limpio}
```

¿Por qué importa separar en funciones con `return`?
1. Puedes probar cada función por separado con `pytest`.
2. Puedes reutilizar la misma función en un script CLI **y** dentro de un endpoint FastAPI.
3. El evaluador entiende tu lógica en 10 segundos.

### `try / except` bien usado
En datos reales, un registro roto no debe tumbar todo el proceso:

```python
def a_float_positivo(valor) -> float | None:
    try:
        num = float(valor)
    except (ValueError, TypeError):
        return None
    return num if num >= 0 else None
```

* **`ValueError`:** el tipo es correcto (un `str`), pero el contenido no sirve (`float("N/A")`).
* **`TypeError`:** el tipo no sirve (`float(None)`).
* **Nunca** escribas `except:` solo sin tipo de excepción, porque también ocultaría errores de escritura (`NameError`) y te volvería loco depurando.

### Cómo leer un Traceback sin entrar en pánico
Cuando Python falla, **lee siempre de abajo hacia arriba**:
1. **Última línea:** el tipo de error y el mensaje exacto (ej. `KeyError: 'email'`).
2. **Penúltima línea:** el archivo y el número exacto de línea en *tu* código donde explotó.

---

## 5. Lectura y escritura de CSV y JSON con la librería estándar

Antes de depender de Pandas, recuerda que Python ya trae `csv` y `json` listos para usar:

```python
import csv
import json

# Leer JSON desde archivo
with open("entrada.json", "r", encoding="utf-8") as f:
    datos = json.load(f)

# Guardar JSON legible (con tildes intactas)
with open("salida.json", "w", encoding="utf-8") as f:
    json.dump(datos, f, ensure_ascii=False, indent=2)

# Leer CSV como lista de diccionarios (usa la primera fila como claves)
with open("datos.csv", "r", encoding="utf-8-sig", newline="") as f:
    filas = list(csv.DictReader(f))
```

> **Truco profesional:** usar `encoding="utf-8-sig"` al leer CSVs generados por Excel elimina el carácter invisible BOM (`\ufeff`) que a veces arruina el nombre de la primera columna.

Con esto ya tienes la base real de Python reactivada. Pasa ahora a la pestaña **Práctica** y resuelve los ejercicios escribiendo cada función desde cero.
