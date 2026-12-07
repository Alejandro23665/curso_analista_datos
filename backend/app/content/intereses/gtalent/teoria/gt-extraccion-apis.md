# Extracción de datos desde APIs externas (HTTP y JSON)

En una empresa moderna como G-Talent, los datos casi nunca están esperando en un único CSV perfecto: viven en servicios externos (pasarelas de pago como Stripe, plataformas de cursos, CRMs como HubSpot o APIs internas). Por eso, un script de extracción suele empezar haciendo **peticiones HTTP** a una API REST, manejando paginación y errores de red, y **aplanando JSON anidado** para poder analizarlo o guardarlo en tablas.

---

## 1. Anatomía de una petición HTTP (lo esencial, sin rodeos)

Cada vez que tu script consulta una API, intervienen 4 elementos:

1. **Método (verbo):**
   * `GET` → leer o consultar datos (el 95 % de los scripts de extracción).
   * `POST` → enviar datos para crear algo o hacer una consulta compleja.
2. **URL + Query parameters:**
   * `https://api.ejemplo.com/v1/usuarios?page=2&limit=50&activo=true`
   * En Python **nunca** construyas esos `?page=...` concatenando strings a mano; pásalos como diccionario en `params={"page": 2, "limit": 50}` para que `requests` codifique bien espacios y caracteres especiales.
3. **Headers (cabeceras):**
   * Metadatos de la petición, como el formato aceptado (`Accept: application/json`) o la autenticación (`Authorization: Bearer <TOKEN>` o `X-API-Key: <KEY>`).
4. **Código de estado de la respuesta:**

| Familia | Códigos clave | Significado práctico | Qué debe hacer tu extractor |
|---|---|---|---|
| `2xx` | `200 OK`, `201 Created` | Éxito | Parsear `resp.json()` y continuar |
| `4xx` | `400`, `404` | Error en tu petición o recurso inexistente | Revisar parámetros/URL; no reintentar a ciegas |
| `4xx` | `401`, `403` | Token faltante, vencido o sin permisos | Detener y avisar claramente del error de credenciales |
| `4xx` | `429 Too Many Requests` | Límite de peticiones por minuto (*rate limit*) | Leer header `Retry-After` o pausar unos segundos antes de reintentar |
| `5xx` | `500`, `502`, `503` | Falla temporal del servidor externo | Reintentar 2–3 veces con espera creciente (*backoff*) |

---

## 2. Patrón profesional de extracción con `requests`

Compara una llamada amateur frente a una llamada lista para producción o prueba técnica:

```python
# ❌ Amateur: si la API se cuelga o devuelve 500, no sabes qué pasó
datos = requests.get(url).json()
```

```python
# ✅ Profesional: timeout, headers, raise_for_status y errores claros
import os
import requests

def consultar_api(url: str, params: dict | None = None, timeout: int = 10) -> dict | list:
    headers = {"Accept": "application/json"}
    token = os.getenv("API_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except requests.Timeout as exc:
        raise RuntimeError(f"Timeout tras {timeout}s al consultar {url}") from exc
    except requests.HTTPError as exc:
        raise RuntimeError(f"Error HTTP {resp.status_code} en {url}: {resp.text[:200]}") from exc
    except requests.RequestException as exc:
        raise RuntimeError(f"Error de red al consultar {url}: {exc}") from exc
    except ValueError as exc:
        raise RuntimeError("La API no devolvió un JSON válido") from exc
```

Observa **cuatro buenas prácticas** en esas pocas líneas:
1. **`timeout=10` siempre:** sin él, un servidor caído puede dejar tu proceso congelado indefinidamente.
2. **`resp.raise_for_status()`:** convierte cualquier `4xx` o `5xx` en una excepción clara antes de intentar leer `.json()`.
3. **Credenciales desde `os.getenv(...)`:** jamás pongas un token fijo en el código que vas a subir a GitHub.
4. **Captura de `ValueError`:** a veces una API con problemas devuelve una página HTML de error con código 200; `resp.json()` lanzará `ValueError`.

### Reintentos sencillos (*retry con backoff*)
Si una API externa es inestable o devuelve `429`/`503`, puedes reintentar un número acotado de veces:

```python
import time
import requests

def get_con_reintentos(url: str, intentos: int = 3, timeout: int = 10):
    for intento in range(1, intentos + 1):
        resp = requests.get(url, timeout=timeout)
        if resp.status_code in (429, 500, 502, 503, 504) and intento < intentos:
            espera = 2 ** intento  # 2s, 4s...
            time.sleep(espera)
            continue
        resp.raise_for_status()
        return resp.json()
```

---

## 3. Aplanar JSON anidado sin que explote por campos `null`

Una tabla CSV o SQL es **plana** (filas y columnas), pero las APIs casi siempre devuelven JSON **anidado**:

```json
{
  "data": [
    {
      "id": 101,
      "profile": {"name": "Ana", "email": "ana@gtalent.net"},
      "company": {"name": "G-Talent", "country": "VE"}
    },
    {
      "id": 102,
      "profile": {"name": "Luis"},
      "company": null
    }
  ]
}
```

Mira la trampa clásica en el registro `102`: `"company"` **sí existe** en el diccionario, pero su valor es `None`.
* `item.get("company", {}).get("name")` → **FALLA** con `AttributeError: 'NoneType' object has no attribute 'get'`.
* `(item.get("company") or {}).get("name", "")` → **FUNCIONA SIEMPRE**, tanto si falta la clave como si vale `None`.

```python
def aplanar_usuarios(payload: dict) -> list[dict]:
    filas = []
    for item in payload.get("data") or []:
        profile = item.get("profile") or {}
        company = item.get("company") or {}
        filas.append({
            "id": item.get("id"),
            "nombre": profile.get("name", ""),
            "email": profile.get("email", ""),
            "empresa": company.get("name", ""),
        })
    return filas
```

*(Nota: en Pandas también existe `pd.json_normalize(payload["data"])` para aplanar rápido, aunque escribir una función explícita te da control total sobre los nombres de columna y valores por defecto).*

---

## 4. Paginación segura (evitar bucles infinitos)

Las APIs reales no devuelven 100.000 registros en una sola respuesta; los dividen en páginas. Existen dos estilos comunes:
* **Por número de página:** `?page=1&limit=50` + un campo `has_more: true/false` o `next`.
* **Por cursor:** `?cursor=abc123` + un campo `next_cursor`.

En ambos casos, aplica **siempre tres condiciones de parada**:
1. `has_more` es `False` (o `next_cursor` es `None`).
2. La lista de `items` de la página viene vacía (`not items`).
3. Un techo de seguridad (`max_paginas`) para que un bug en la API externa nunca convierta tu script en un bucle infinito.

```python
def extraer_paginado(url: str, max_paginas: int = 20) -> list[dict]:
    todos = []
    for pagina in range(1, max_paginas + 1):
        data = consultar_api(url, params={"page": pagina, "limit": 50})
        items = data.get("items") or []
        if not items:
            break
        todos.extend(items)
        if not data.get("has_more"):
            break
    return todos
```

Pasa ahora a **Práctica** para implementar un aplanador de JSON resistente a `None` y un extractor paginado seguro.
