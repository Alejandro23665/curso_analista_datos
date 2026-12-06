# Extracción de datos desde APIs externas (HTTP y JSON)

Muchos scripts de extracción no empiezan leyendo un CSV local, sino **consultando una API REST** (de cursos, pagos, CRM o un servicio público), transformando ese JSON anidado en registros planos y guardándolos limpios.

---

## 1. Lo mínimo de HTTP que debes dominar

Cuando tu script llama a una API, envía una **petición** (request) y recibe una **respuesta** (response) con un **código de estado** y un cuerpo (casi siempre JSON):

| Código | Qué significa | Qué debe hacer tu script |
|---|---|---|
| `200 OK` / `201 Created` | Todo salió bien | Leer `resp.json()` y procesar |
| `400 Bad Request` | Enviaste parámetros mal formados | Revisar query params o payload |
| `401 Unauthorized` / `403 Forbidden` | Falta token o no tienes permisos | Revisar header `Authorization` o API key en `.env` |
| `404 Not Found` | El recurso o URL no existe | Manejar el caso sin romper todo el proceso |
| `429 Too Many Requests` | Límite de peticiones alcanzado | Esperar unos segundos (*backoff*) y reintentar |
| `500` / `502` / `503` | Error del servidor externo | Registrar el error y reintentar con límite |

---

## 2. Cómo consumir una API de forma segura con `requests`

Nunca hagas un `requests.get(url).json()` sin protección. Este es el patrón profesional mínimo:

```python
import requests

def obtener_usuarios(url: str, timeout: int = 10) -> list[dict]:
    try:
        resp = requests.get(
            url,
            headers={"Accept": "application/json"},
            timeout=timeout,
        )
        resp.raise_for_status()  # lanza error si el código es 4xx o 5xx
        return resp.json()
    except requests.Timeout:
        raise RuntimeError("La API tardó demasiado en responder")
    except requests.RequestException as exc:
        raise RuntimeError(f"Error al consultar la API: {exc}") from exc
```

**Detalles que los evaluadores notan enseguida:**
* Siempre incluir `timeout=10` (evita que el script se quede colgado indefinidamente).
* Llamar a `resp.raise_for_status()` antes de `resp.json()`.
* Leer tokens o claves desde variables de entorno (`os.getenv("API_KEY")`), nunca escritos fijos en el código.

---

## 3. Aplanar JSON anidado sin `KeyError` ni `AttributeError`

Las APIs suelen devolver objetos dentro de objetos, y algunos campos opcionales llegan como `null` (`None` en Python):

```python
# Ejemplo real de respuesta
usuario = {
    "id": 7,
    "profile": {"name": "Ana", "email": "ana@gtalent.net"},
    "company": None,  # ¡cuidado! la clave existe pero vale None
}
```

Si haces `usuario.get("company", {}).get("name")`, fallará con `AttributeError` porque `.get("company", {})` devuelve `None` cuando la clave existe con valor `None`. La forma segura es:

```python
company = usuario.get("company") or {}
nombre_empresa = company.get("name", "")
```

---

## 4. Paginación segura

Cuando una API tiene miles de registros, los entrega por páginas (`?page=1&limit=50`). Para evitar bucles infinitos si la API se comporta raro, pon siempre un **límite máximo de páginas** (`max_paginas`) y detente cuando la página venga vacía o `has_more` sea `False`:

```python
pagina = 1
todos = []
while pagina <= 20:
    resp = requests.get(url, params={"page": pagina, "limit": 50}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    items = data.get("items") or []
    if not items:
        break
    todos.extend(items)
    if not data.get("has_more"):
        break
    pagina += 1
```

Pasa a **Práctica** para aplanar JSON anidado y construir un extractor paginado seguro.
