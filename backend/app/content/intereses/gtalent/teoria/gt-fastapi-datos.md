# El reto combinado: Endpoint FastAPI + Limpieza de CSV/JSON

Un formato muy frecuente en pruebas técnicas de 2 a 3 horas es **unir los dos mundos**: construir un endpoint en FastAPI que reciba datos sucios (un archivo CSV subido por el usuario o un lote JSON), ejecute tu función de limpieza y devuelva los registros limpios junto con métricas de calidad.

---

## 1. Arquitectura en 2 capas (la clave para no enredarte)

El error más común bajo presión es meter toda la lógica de `pandas`/`csv` dentro de la función `@app.post(...)`. En lugar de eso, separa el problema en dos archivos:

1. **`cleaner.py` (lógica pura):** recibe texto CSV o una lista de diccionarios y devuelve datos limpios + métricas. No sabe nada de HTTP. Si faltan columnas obligatorias, lanza `ValueError`.
2. **`main.py` (capa FastAPI):** recibe el archivo (`UploadFile`) o JSON, valida el formato del archivo, llama a `cleaner.py` y traduce cualquier `ValueError` en un `HTTPException(status_code=400)`.

Así puedes probar `cleaner.py` en segundos y tu endpoint queda cortísimo y muy legible.

---

## 2. Cómo recibir un archivo CSV en FastAPI (`UploadFile`)

Primero asegúrate de tener instalado `python-multipart` (`pip install python-multipart`), que FastAPI exige para formularios y subida de archivos.

```python
from fastapi import FastAPI, File, HTTPException, UploadFile
from cleaner import procesar_csv_texto, resumen_por_curso

app = FastAPI(title="API de Limpieza de Datos")


@app.post("/limpiar-csv")
async def limpiar_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="El archivo debe tener extensión .csv")

    contenido_bytes = await file.read()
    if not contenido_bytes.strip():
        raise HTTPException(status_code=400, detail="El archivo CSV está vacío")

    try:
        texto_csv = contenido_bytes.decode("utf-8")
        resultado = procesar_csv_texto(texto_csv)
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="El archivo debe estar codificado en UTF-8")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    validos = resultado["validos"]
    return {
        "reporte": {
            "validos": len(validos),
            "descartados": resultado["descartados"],
        },
        "resumen_por_curso": resumen_por_curso(validos),
        "datos_limpios": validos,
    }
```

---

## 3. Cómo recibir un lote JSON en vez de archivo

Si en vez de CSV el enunciado pide enviar un arreglo JSON por `POST /limpiar-lote`:

```python
from pydantic import BaseModel

class LoteEntrada(BaseModel):
    registros: list[dict]

@app.post("/limpiar-lote")
def limpiar_lote(payload: LoteEntrada):
    if not payload.registros:
        raise HTTPException(status_code=400, detail="La lista de registros está vacía")
    return limpiar_inscripciones(payload.registros)
```

---

## 4. Casos borde que debes prever en el reto combinado

* **Archivo vacío o sin filas de datos:** devolver `400 Bad Request` o un reporte con `0` filas sin lanzar `ZeroDivisionError`.
* **Columna obligatoria faltante:** validar `{"email", "curso", "monto"}.issubset(columnas)` antes de recorrer el archivo.
* **Encoding:** usar `.decode("utf-8-sig")` si el CSV viene de Excel (elimina el carácter invisible BOM al inicio de la primera columna).
* **Archivos muy grandes:** en el `README.md` menciona como mejora futura procesar en *chunks* o en segundo plano (*BackgroundTasks*).

Pasa a **Práctica** para programar el parser de CSV con validación de columnas y el agrupador de métricas por curso.
