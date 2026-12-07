# FastAPI en producción: Auth (JWT / API Key), CORS, Async y BackgroundTasks

Cuando tu API deja de ser solo local y se conecta con un frontend, usuarios reales o servicios externos (como una API de IA o un correo), necesitas cuatro piezas de producción: **seguridad**, **CORS/middlewares**, **uso correcto de `async`** y **tareas en segundo plano**.

---

## 1. Autenticación con API Key o Bearer Token (JWT)

En FastAPI la autenticación se implementa como una **dependencia (`Depends`)** que revisa las cabeceras HTTP antes de ejecutar el endpoint.

### Opción A: API Key sencilla (ideal para microservicios o pruebas técnicas)
```python
import os
from fastapi import Depends, Header, HTTPException

API_KEY_ESPERADA = os.getenv("API_KEY", "dev-secret-key")

def verificar_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY_ESPERADA:
        raise HTTPException(status_code=401, detail="API key inválida")
    return x_api_key

@app.post("/protegido", dependencies=[Depends(verificar_api_key)])
def crear_recurso():
    return {"ok": True}
```

### Opción B: OAuth2 + JWT (`Authorization: Bearer <token>`)
Cuando hay usuarios con roles:
1. El cliente envía usuario/contraseña a `POST /login` (las contraseñas siempre se guardan **hasheadas** con `bcrypt`/`argon2`, nunca en texto plano).
2. El servidor devuelve un **JWT** firmado con fecha de expiración (`exp`).
3. En las siguientes peticiones el cliente manda el header `Authorization: Bearer <token>`.
4. Una dependencia `get_current_user` valida la firma del JWT:
   * Si falta el token o está vencido/inválido → **`401 Unauthorized`**.
   * Si el token es válido pero el usuario no tiene permisos (ej. no es `admin`) → **`403 Forbidden`**.

---

## 2. CORS y Middlewares

Si un frontend en React (`http://localhost:5173`) llama a tu FastAPI (`http://localhost:8000`), el navegador bloqueará la petición salvo que configures **CORS**:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # en producción usa tu dominio real
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Los middlewares también sirven para medir latencia de cada petición, agregar IDs de trazabilidad o registrar logs estructurados.

---

## 3. `async def` vs `def`: la regla que evita congelar tu servidor

Muchos principiantes ponen `async def` en todos los endpoints pensando que así es más rápido. **Error peligroso:**

* Usa **`async def`** solo cuando dentro hagas operaciones **realmente asíncronas con `await`** (por ejemplo `await httpx.AsyncClient().get(...)`, `await file.read()`, o un driver de BD asíncrono).
* Usa **`def` normal** si dentro llamas a código **síncrono bloqueante** (`requests.get`, `pandas.read_csv`, SQLAlchemy síncrono o `time.sleep`). FastAPI ejecuta automáticamente los endpoints `def` en un *threadpool* separado para que no bloqueen el *event loop*.

```python
import httpx

# Correcto: async def + httpx asíncrono (ideal para llamar APIs externas o LLMs)
@app.get("/externo")
async def consultar_externo():
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get("https://jsonplaceholder.typicode.com/users/1")
        resp.raise_for_status()
        return resp.json()
```

---

## 4. `BackgroundTasks` e integraciones lentas (correos, webhooks, IA)

Si un endpoint debe disparar algo lento que el usuario no necesita esperar (enviar un correo de bienvenida, guardar un reporte pesado o notificar a un webhook), usa **`BackgroundTasks`**:

```python
from fastapi import BackgroundTasks

def enviar_correo(email: str):
    # tarea lenta ejecutada después de responder
    print(f"Enviando correo a {email}")

@app.post("/inscripciones", status_code=202)
def inscribir(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(enviar_correo, email)
    return {"mensaje": "Inscripción recibida; te enviaremos confirmación por correo"}
```

El cliente recibe respuesta en milisegundos (`202 Accepted`) y FastAPI ejecuta la tarea justo después.

---

## 5. Variables de entorno limpias

Nunca escribas contraseñas, API keys ni `DATABASE_URL` directo en el código. Usa un archivo `.env` (excluido en `.gitignore`) y léelo con `os.getenv(...)` o `pydantic-settings` (`BaseSettings`), que además valida al arrancar que no falte ninguna variable obligatoria.

Pasa a **Práctica** para implementar validación de Bearer tokens y un ejecutor seguro de tareas en segundo plano.
