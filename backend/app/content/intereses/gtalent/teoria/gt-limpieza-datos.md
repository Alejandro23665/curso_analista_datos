# Limpieza y transformación de datos (ETL práctico)

Si en la prueba técnica de G-Talent te toca un **script de extracción y limpieza de datos**, el patrón casi siempre es el mismo: recibes datos sucios (un CSV, un JSON o una respuesta de API), aplicas reglas de limpieza y negocio, y entregas datos confiables junto con un pequeño **reporte de calidad**.

---

## 1. Las 6 tareas clásicas de limpieza

Sin importar el sector (cursos, ventas, usuarios, leads), casi todas las pruebas técnicas ponen a prueba estas seis operaciones:

1. **Inspeccionar antes de tocar:** ver nombres de columnas, tipos de datos, cuántos nulos hay y muestras reales.
2. **Normalizar texto:** quitar espacios sobrantes, unificar mayúsculas/minúsculas (`email`, `pais`, `categoria`).
3. **Limpiar números sucios:** convertir `"$1,250.50"`, `"USD 49.90"` o `"gratis"` a `float`, descartando negativos si no tienen sentido.
4. **Parsear fechas sin romper el script:** pasar fechas en distintos formatos a un estándar ISO (`YYYY-MM-DD`).
5. **Manejar nulos y duplicados con criterio:** decidir qué columnas son obligatorias (si faltan, se descarta la fila) y cuál es la clave única para deduplicar (por ejemplo, `id` o `email`).
6. **Reportar calidad:** nunca borres filas en silencio. Indica cuántas entraron, cuántas quedaron limpias y cuántas se descartaron.

---

## 2. Cómo se hace en Pandas (guía rápida para tu PC)

Si trabajas en local con `pandas`, este es el esqueleto estándar que resuelve el 80 % de los retos ETL:

```python
import pandas as pd

# 1. Extraer
df = pd.read_csv("inscripciones_sucias.csv")
print("Filas iniciales:", len(df))
print(df.isna().sum())

# 2. Normalizar columnas de texto
df["email"] = df["email"].astype(str).str.strip().str.lower()
df["curso"] = df["curso"].astype(str).str.strip()

# 3. Limpiar precios con símbolos y pasar a número
df["monto"] = (
    df["monto"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["monto"] = pd.to_numeric(df["monto"], errors="coerce")

# 4. Parsear fechas sin detener el script
df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

# 5. Separar registros válidos e inválidos
es_valido = (
    df["email"].str.contains("@", na=False)
    & df["curso"].ne("")
    & df["monto"].notna()
    & (df["monto"] >= 0)
    & df["fecha"].notna()
)

df_validos = df[es_valido].copy()
df_rechazados = df[~es_valido].copy()

# 6. Eliminar duplicados conservando la fecha más reciente
df_validos = (
    df_validos
    .sort_values("fecha")
    .drop_duplicates(subset=["email", "curso"], keep="last")
)

# 7. Exportar y reportar
df_validos.to_csv("inscripciones_limpias.csv", index=False)
df_rechazados.to_csv("inscripciones_rechazadas.csv", index=False)

print({
    "total_entrada": len(df),
    "validos": len(df_validos),
    "rechazados": len(df_rechazados),
    "ingresos_totales": round(float(df_validos["monto"].sum()), 2),
})
```

---

## 3. ¿Pandas o Python puro?

| Cuándo usar Pandas | Cuándo usar Python puro (`csv` / `json`) |
|---|---|
| Archivos CSV/Excel tabulares medianos o grandes | JSON anidado que llega directo a un endpoint FastAPI |
| Necesitas `groupby`, fechas masivas o cruces (`merge`) | Validación fila por fila con reglas personalizadas |
| El enunciado menciona explícitamente Pandas | Quieres un script ligero sin dependencias pesadas |

Lo ideal es dominar la **lógica** (validar, normalizar, deduplicar, resumir), porque en cuanto la entiendes en Python puro, trasladarla a Pandas es casi inmediato.

---

## 4. Errores que te hacen perder puntos en una prueba ETL

* **Usar `df.dropna()` a ciegas:** puede borrar filas válidas solo porque una columna opcional (como `telefono`) venía vacía. Filtra solo por las columnas realmente obligatorias.
* **Olvidar `index=False` en `to_csv()`:** agrega una columna basura `Unnamed: 0` al archivo de salida.
* **No documentar supuestos:** si decides quedarte con el registro más reciente en caso de duplicado, escríbelo en una línea del `README.md`.

Pasa a **Práctica** para construir tus primeras funciones de limpieza, deduplicación y reporte de calidad.
