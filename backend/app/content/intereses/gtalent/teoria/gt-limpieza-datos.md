# Limpieza y transformación de datos (ETL práctico)

Cuando una empresa te pide un **script de extracción y limpieza de datos** en una prueba de 2 a 3 horas, está evaluando algo muy concreto: **¿puedes tomar datos reales del mundo (incompletos, repetidos y mal formateados) y convertirlos en un dataset confiable sin que tu programa falle ni pierda trazabilidad?**

En ingeniería de datos este flujo se llama **ETL** (*Extract, Transform, Load*):
1. **Extract (Extraer):** leer los datos desde su origen (CSV, Excel, JSON o API).
2. **Transform (Transformar / Limpiar):** aplicar reglas de calidad, formatos estándar, validaciones y agregaciones.
3. **Load (Cargar / Exportar):** guardar el resultado limpio (CSV, JSON, SQLite/PostgreSQL) junto con un reporte de lo que ocurrió.

---

## 1. Diagnóstico primero: nunca limpies a ciegas

El error más frecuente en una prueba técnica es empezar a borrar filas antes de entender qué tan sucios están los datos. Dedica los primeros 3 minutos a **inspeccionar** el archivo:

```python
import pandas as pd

df = pd.read_csv("inscripciones_sucias.csv")

print("Dimensiones (filas, columnas):", df.shape)
print("\nTipos y nulos:")
print(df.info())
print("\nConteo exacto de nulos por columna:")
print(df.isna().sum())
print("\nPrimeras 5 filas:")
print(df.head())
```

Qué debes buscar en esa inspección inicial:
* ¿Hay columnas con espacios en el nombre, como `" email "` en vez de `"email"`? → `df.columns = df.columns.str.strip().str.lower()`
* ¿Una columna numérica como `monto` aparece con tipo `object` (texto)? Señal segura de que trae símbolos (`$`, `,`) o textos como `"N/A"`.
* ¿Qué columnas son **obligatorias** para el negocio (ej. `email`, `curso`, `monto`) y cuáles son **opcionales** (ej. `telefono`, `pais`)?

---

## 2. Las 6 operaciones de limpieza que salen en casi todas las pruebas

### 1) Normalización de texto
Dos filas con `"Ana@GTalent.com "` y `"ana@gtalent.net"` o `"  FastAPI "` y `"FastAPI"` se comportan como valores distintos si no las normalizas primero.

* **En Pandas:**
  ```python
  df["email"] = df["email"].fillna("").astype(str).str.strip().str.lower()
  df["curso"] = df["curso"].fillna("").astype(str).str.strip()
  ```
* **En Python puro:**
  ```python
  email = str(fila.get("email") or "").strip().lower()
  curso = " ".join(str(fila.get("curso") or "").split())
  ```

### 2) Limpieza de precios y números sucios
En archivos exportados de CRMs o pasarelas de pago es común encontrar `"$1,250.50"`, `"USD 49.90"`, `" 120 "`, `"gratis"`, `"-10"` o `"N/A"`.

La estrategia paso a paso:
1. Detectar casos especiales de negocio (ej. `"gratis"` / `"free"` → `0.0`).
2. Quitar símbolos de moneda (`$`, `USD`, `€`) y separadores de miles (`,`).
3. Convertir a `float` con tolerancia a errores:
   * En Pandas: `pd.to_numeric(serie, errors="coerce")` convierte lo imposible en `NaN`.
   * En Python puro: `try: float(x) except ValueError: return None`.
4. Validar rango de negocio (ej. un precio negativo no es válido y debe marcarse como inválido/rechazado).

```python
df["monto"] = (
    df["monto"]
    .astype(str)
    .str.lower()
    .replace({"gratis": "0", "free": "0"})
    .str.replace("usd", "", regex=False)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
```

### 3) Parseo seguro de fechas
Las fechas suelen venir mezcladas (`"2026-05-01"`, `"01/05/2026"`, `"fecha invalida"`, `""`). Si intentas convertir sin protección, el script se cae en la primera fila rota.

```python
# En Pandas: lo que no se puede parsear queda como NaT (nulo de fecha)
df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce", format="mixed")

# Formato estándar ISO para exportar limpio: "2026-05-01"
df["fecha_iso"] = df["fecha"].dt.strftime("%Y-%m-%d")
```

En Python puro, cuando las fechas ya están en formato ISO `'YYYY-MM-DD'`, tienen una gran ventaja: **el orden alfabético coincide exactamente con el orden cronológico**, así que `"2026-03-15" > "2026-01-10"` es `True`.

### 4) Manejo de valores nulos con criterio de negocio
**Nunca hagas `df.dropna()` sobre todo el DataFrame sin pensar.** Si la columna `notas_opcionales` está vacía en el 90 % de las filas, `df.dropna()` te borraría casi todo el dataset.

Regla clara:
* **Columna obligatoria nula** (`email`, `monto`, `curso`): separar la fila a *rechazados*.
* **Columna opcional nula** (`pais`, `cupon`): rellenar con un valor explícito (`df["pais"] = df["pais"].fillna("Desconocido")`).

### 5) Eliminación de duplicados con regla explícita
Antes de eliminar duplicados, hazte dos preguntas:
1. **¿Qué define un duplicado?** ¿Un mismo `id`, un mismo `email`, o la pareja `(email, curso)`?
2. **¿Con cuál copia nos quedamos?** ¿La primera que llegó (`keep="first"`) o la más reciente por fecha (`sort_values("fecha")` + `keep="last"`)?

```python
# Quedarse con el registro más reciente de cada (email, curso)
df_validos = (
    df_validos
    .sort_values("fecha")
    .drop_duplicates(subset=["email", "curso"], keep="last")
)
```

En Python puro, el patrón equivalente usa un diccionario indexado por la clave única:
```python
unicos = {}
for reg in registros:
    clave = reg["correo"]
    if clave not in unicos or reg["fecha"] > unicos[clave]["fecha"]:
        unicos[clave] = reg
```

### 6) Separar rechazados y emitir un reporte de calidad
Este detalle distingue inmediatamente a un buen ingeniero de datos: **nunca borres datos en silencio**.

```python
es_valido = (
    df["email"].str.contains("@", na=False)
    & df["curso"].ne("")
    & df["monto"].notna()
    & (df["monto"] >= 0)
)

df_validos = df[es_valido].copy()
df_rechazados = df[~es_valido].copy()

df_validos.to_csv("inscripciones_limpias.csv", index=False)
df_rechazados.to_csv("inscripciones_rechazadas.csv", index=False)
```

Y genera un pequeño diccionario o JSON de métricas:
```python
reporte = {
    "total_entrada": len(df),
    "validos": len(df_validos),
    "rechazados": len(df_rechazados),
    "tasa_validez_pct": round(len(df_validos) / len(df) * 100, 2) if len(df) else 0.0,
    "ingresos_totales": round(float(df_validos["monto"].sum()), 2),
}
```

---

## 3. Agregaciones rápidas (lo que suelen pedir al final del ETL)

Después de limpiar, casi siempre piden un resumen por categoría, curso o mes:

```python
resumen_cursos = (
    df_validos
    .groupby("curso", as_index=False)
    .agg(
        inscripciones=("email", "count"),
        ingresos=("monto", "sum"),
        ticket_promedio=("monto", "mean"),
    )
    .sort_values("ingresos", ascending=False)
)
```

---

## 4. Errores típicos que debes evitar el día de la prueba

| Error frecuente | Consecuencia | Cómo evitarlo |
|---|---|---|
| Olvidar `index=False` en `to_csv()` | Genera una columna basura `Unnamed: 0` | Siempre escribe `df.to_csv("salida.csv", index=False)` |
| Modificar un slice sin `.copy()` | Advertencia `SettingWithCopyWarning` | Usa `.copy()` al filtrar `df_validos = df[mask].copy()` |
| Usar `round()` solo al final o no redondear | Flotantes como `199.99000000000001` en JSON | Redondea importes monetarios con `round(valor, 2)` |
| No manejar archivo vacío (`len(df) == 0`) | `ZeroDivisionError` al calcular porcentajes | Protege siempre el denominador antes de dividir |

Ahora pasa a **Práctica** y programa desde cero la limpieza de precios, la deduplicación por fecha y un pipeline completo con reporte de calidad.
