# El reto combinado: Endpoint FastAPI + Limpieza de CSV/JSON

Uno de los enunciados favoritos en pruebas técnicas de 2 a 3 horas para roles de datos/backend es **combinar FastAPI con limpieza de datos**. Por ejemplo:

> *"Crea un endpoint en FastAPI que reciba un archivo CSV (o un lote JSON) con registros sucios de ventas/inscripciones, valide las columnas, limpie y deduplice los datos, y devuelva los registros válidos junto con un resumen de métricas y el conteo de filas descartadas."*

Este tema te enseña a resolver ese reto de forma limpia, modular y a prueba de casos borde.

---

## 1. La arquitectura de 2 capas que evita el caos

Cuando el reloj corre, la tentación es abrir `main.py` y meter `csv.DictReader`, `pandas`, `if`, `try/except` y `HTTPException` todo mezclado dentro de una función gigante de 90 líneas. **No lo hagas.** En cuanto algo falle, te costará el doble depurarlo y no podrás escribir tests unitarios rápidos.

En su lugar, divide el problema en **dos capas con fronteras clarísimas**:

1. **`cleaner.py` (capa de datos / lógica pura):**
   * Recibe un `str` con el texto CSV (o una lista de `dict`).
   * **No importa FastAPI ni sabe nada de HTTP.**
   * Si falta una columna obligatoria o el archivo no sirve, lanza `ValueError("mensaje claro")`.
   * Devuelve un diccionario limpio con `validos`, `descartados` y `resumen`.
2. **`main.py` (capa HTTP / FastAPI):**
   * Recibe el archivo (`UploadFile`) o el lote JSON.
   * Valida que el archivo sea `.csv`, no esté vacío y sea UTF-8.
   * Llama a `cleaner.py`.
   * Captura `ValueError` y lo traduce a `HTTPException(status_code=400, detail=str(exc))`.

Con esta separación, `cleaner.py` funciona **exactamente igual** si te piden un script por consola o un endpoint HTTP.

---

## 2. Cómo recibir y leer un archivo CSV en FastAPI (`UploadFile`)

**Requisito que muchos olvidan el día de la prueba:** FastAPI necesita el paquete `python-multipart` instalado para aceptar archivos o formularios:

```powershell
pip install python-multipart
```

Ahora mira cómo se escribe `cleaner.py` (usando solo librería estándar `csv` + `io`, o con `pandas` si lo prefieres):

```python
# cleaner.py
import csv
import io

COLUMNAS_REQUERIDAS = {"email", "curso", "monto"}


def procesar_csv_texto(texto_csv: str) -> dict:
    # io.StringIO convierte un string en un "archivo en memoria" para DictReader
    reader = csv.DictReader(io.StringIO(texto_csv.strip()))
    columnas = {c.strip().lower() for c in (reader.fieldnames or [])}

    faltantes = COLUMNAS_REQUERIDAS - columnas
    if faltantes:
        raise ValueError(f"Columnas obligatorias faltantes: {', '.join(sorted(faltantes))}")

    validos = []
    descartados = 0
    vistos = set()

    for fila in reader:
        # Normalizar nombres de columnas por si venían con espacios o mayúsculas
        f = {(k or "").strip().lower(): (v or "") for k, v in fila.items()}

        email = f.get("email", "").strip().lower()
        curso = " ".join(f.get("curso", "").split())
        monto_raw = f.get("monto", "").replace("$", "").replace(",", "").strip()

        try:
            monto = float(monto_raw)
        except ValueError:
            descartados += 1
            continue

        if "@" not in email or not curso or monto < 0:
            descartados += 1
            continue

        clave = (email, curso)
        if clave in vistos:
            descartados += 1
            continue
        vistos.add(clave)

        validos.append({"email": email, "curso": curso, "monto": round(monto, 2)})

    return {"validos": validos, "descartados": descartados}
```

Y ahora mira qué corto y limpio queda `main.py`:

```python
# main.py
from fastapi import FastAPI, File, HTTPException, UploadFile
from cleaner import procesar_csv_texto

app = FastAPI(title="API de Limpieza CSV")


@app.post("/limpiar-csv")
async def limpiar_csv(file: UploadFile = File(...)):
    # 1. Validar extensión
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="El archivo debe tener extensión .csv")

    # 2. Leer bytes y comprobar que no venga vacío
    contenido_bytes = await file.read()
    if not contenido_bytes.strip():
        raise HTTPException(status_code=400, detail="El archivo CSV está vacío")

    # 3. Decodificar con utf-8-sig (elimina BOM de Excel si existe)
    try:
        texto_csv = contenido_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="El archivo debe estar en codificación UTF-8")

    # 4. Ejecutar lógica pura y traducir errores de validación a 400
    try:
        resultado = procesar_csv_texto(texto_csv)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    validos = resultado["validos"]
    total = len(validos) + resultado["descartados"]
    return {
        "reporte": {
            "total_filas": total,
            "validos": len(validos),
            "descartados": resultado["descartados"],
            "ingresos_totales": round(sum(r["monto"] for r in validos), 2),
        },
        "datos_limpios": validos,
    }
```

> **¿Cómo leerlo con Pandas en vez de `csv.DictReader`?**
> Exactamente igual de fácil: `df = pd.read_csv(io.BytesIO(contenido_bytes))`. Envuelve esa línea en `try / except Exception` por si el CSV viene corrupto.

---

## 3. Variante B: Recibir un lote JSON por `POST`

A veces el enunciado no pide subir un archivo, sino enviar directamente un JSON con una lista de registros sucios:

```python
from pydantic import BaseModel, Field

class LoteInscripciones(BaseModel):
    registros: list[dict] = Field(..., min_length=1)

@app.post("/limpiar-lote")
def limpiar_lote(payload: LoteInscripciones):
    # Llama a tu función de limpieza en cleaner.py
    return limpiar_inscripciones(payload.registros)
```

Fíjate en el detalle `list[dict]`: como los registros vienen **sucios a propósito** (con precios tipo `"$50"` o emails rotos), aquí sí tiene sentido recibir `list[dict]` para que Pydantic valide que llega una lista no vacía (`min_length=1`), y luego tu `cleaner.py` separa los registros buenos de los malos sin rechazar todo el lote con un `422`.

---

## 4. Casos borde que los evaluadores suelen probar

Antes de entregar un endpoint combinado, prueba estos 5 escenarios desde `/docs` o con `TestClient`:

1. **Archivo con extensión `.txt` o `.png`** → debe devolver `400`, no `500`.
2. **CSV completamente vacío (0 bytes)** → debe devolver `400`.
3. **CSV solo con encabezados y 0 filas** → debe devolver `200` con `validos: []` y sin `ZeroDivisionError`.
4. **CSV al que le falta una columna obligatoria** → debe devolver `400` indicando qué columna falta.
5. **CSV guardado desde Excel en Windows** → usar `decode("utf-8-sig")` evita que la primera columna se llame `"\ufeffemail"` y falle la validación.

Pasa a **Práctica** para programar el parser de CSV en memoria con validación de columnas y el agrupador de ingresos por curso.
