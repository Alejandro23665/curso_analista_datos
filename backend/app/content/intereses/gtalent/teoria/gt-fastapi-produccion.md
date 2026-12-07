# FastAPI en producción: Auth (JWT / API Key), CORS, Async y BackgroundTasks

Cuando una API pasa de ser un ejercicio local a un servicio real conectado a un frontend, usuarios o servicios externos, aparecen cuatro preguntas inevitables: **¿cómo protejo mis rutas?**, **¿por qué el navegador bloquea mis peticiones?**, **¿cuándo debo usar `async def`?** y **¿cómo evito que tareas lentas hagan esperar al usuario?** Este capítulo resuelve las cuatro con patrones claros y listos para usar.

---

## 1. Autenticación y autorización (`401` vs `403`)

Primero, distingue bien dos conceptos que suelen confundirse en entrevistas:
* **Autenticación (`401 Unauthorized`):** *"¿Quién eres?"* — Falta el token, está mal formado, expiró o la firma es inválida.
* **Autorización (`403 Forbidden`):** *"Sé quién eres, pero no tienes permiso"* — El usuario inició sesión correctamente, pero tiene rol `estudiante` e intenta acceder a una ruta de `admin`.

En FastAPI ambas se implementan con **`Depends()`**, lo que además añade el candado interactivo **Authorize** en `/docs`.

### Nivel 1: Protección con API Key (rápida y muy común en microservicios/pruebas)
```python
import os
from fastapi import Depends, Header, HTTPException

API_KEY = os.getenv("API_KEY", "dev-secret-key")

def verificar_api_key(x_api_key: str = Header(..., alias="X-API-Key")):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="API Key inválida")
    return x_api_key

@app.post("/admin/limpiar", dependencies=[Depends(verificar_api_key)])
def limpiar_datos():
    return {"status": "ejecutado"}
```

### Nivel 2: OAuth2 + Bearer Token (JWT)
Cuando tu aplicación tiene usuarios con cuentas propias, el flujo estándar es:
1. **Registro:** nunca guardes contraseñas en texto plano. Usa un hash lento y seguro (`passlib` / `bcrypt` o `argon2`).
2. **Login (`POST /login`):** verificas el hash y devuelves un **JWT** (*JSON Web Token*) firmado con una clave secreta y fecha de expiración (`exp`).
3. **Peticiones autenticadas:** el cliente envía el encabezado `Authorization: Bearer <token>`.
4. **Dependencia `get_current_user`:** extrae el token tras `"Bearer "`, verifica firma y expiración, y devuelve el usuario actual al endpoint.

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

security = HTTPBearer()

def get_current_user(cred: HTTPAuthorizationCredentials = Depends(security)):
    token = cred.credentials
    usuario = decodificar_y_validar_jwt(token)  # lanza error si expiró o es falso
    if not usuario:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    return usuario

def solo_admin(usuario: dict = Depends(get_current_user)):
    if usuario.get("rol") != "admin":
        raise HTTPException(status_code=403, detail="Requiere rol de administrador")
    return usuario
```

Fíjate en lo elegante de encadenar dependencias: `solo_admin` depende de `get_current_user`, así que cualquier ruta con `Depends(solo_admin)` valida primero la sesión (`401`) y luego el rol (`403`).

---

## 2. CORS y Middlewares

### Por qué el navegador bloquea tu API sin CORS
Si tu frontend corre en `http://localhost:5173` (o `https://miapp.vercel.app`) y tu backend FastAPI en `http://localhost:8000`, son **orígenes distintos** (distinto puerto o dominio). Por seguridad, el navegador bloquea la respuesta a menos que el backend declare explícitamente qué orígenes están permitidos:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://miapp.vercel.app"],
    allow_credentials=True,   # necesario si usas cookies de sesión
    allow_methods=["*"],
    allow_headers=["*"],
)
```

> **Advertencia de seguridad:** nunca combines `allow_origins=["*"]` con `allow_credentials=True` en producción. Lista siempre tus dominios explícitamente (leídos desde una variable de entorno `CORS_ORIGINS`).

### Middlewares personalizados (logging de latencia)
Un middleware intercepta **todas** las peticiones antes y después del endpoint. Muy útil para medir tiempos de respuesta:

```python
import time
from fastapi import Request

@app.middleware("http")
async def medir_latencia(request: Request, call_next):
    inicio = time.perf_counter()
    response = await call_next(request)
    duracion_ms = round((time.perf_counter() - inicio) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(duracion_ms)
    return response
```

---

## 3. `async def` vs `def`: el error que congela servidores FastAPI

FastAPI soporta funciones síncronas (`def`) y asíncronas (`async def`), pero **las ejecuta de forma muy diferente**:

* **`async def`:** se ejecuta directamente en el **event loop principal** de Python (un solo hilo). Mientras espera un `await` (por ejemplo, una llamada HTTP asíncrona con `httpx`), Python aprovecha ese tiempo libre para atender otras 500 peticiones.
* **`def` normal:** FastAPI la envía automáticamente a un **pool de hilos (threadpool)** externo para que no bloquee el event loop principal.

### La regla de oro
| Qué hace tu endpoint | Qué debes escribir | Por qué |
|---|---|---|
| Usa `await httpx.AsyncClient()`, `await file.read()` o drivers async (`asyncpg`) | **`async def`** | Aprovecha la concurrencia real sin bloquear |
| Usa `requests.get()`, `pandas.read_csv()`, `time.sleep()` o SQLAlchemy síncrono | **`def`** | FastAPI lo corre en un hilo aparte y **no congela** otras peticiones |
| Pone `async def` y adentro llama a `requests.get()` | **❌ NUNCA** | Congela todo el servidor mientras dura la petición externa |

Ejemplo correcto para consultar APIs externas o LLMs desde un endpoint `async`:

```python
import httpx

@app.get("/clima/{ciudad}")
async def obtener_clima(ciudad: str):
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(f"https://api.ejemplo.com/clima/{ciudad}")
        resp.raise_for_status()
        return resp.json()
```

---

## 4. `BackgroundTasks`: responder rápido y procesar después

Imagina un endpoint `POST /reportes/generar` que limpia un CSV grande y envía un correo con el resumen. Si haces todo antes del `return`, el usuario espera 8 segundos mirando una pantalla congelada (o la petición da timeout).

Con **`BackgroundTasks`** respondes al instante con **`202 Accepted`** y FastAPI ejecuta la tarea pesada justo después de entregar la respuesta:

```python
from fastapi import BackgroundTasks, FastAPI

app = FastAPI()

def enviar_resumen_correo(email: str, total: int):
    try:
        # lógica lenta: SMTP, webhook o escritura de auditoría
        print(f"Resumen enviado a {email} ({total} registros)")
    except Exception as exc:
        # ¡Importante! Captura y registra errores porque el cliente ya recibió 202
        print(f"Error en tarea de fondo: {exc}")

@app.post("/inscripciones/notificar", status_code=202)
def notificar(email: str, total: int, background_tasks: BackgroundTasks):
    background_tasks.add_task(enviar_resumen_correo, email, total)
    return {"mensaje": "Notificación encolada"}
```

*(Si necesitas tareas muy pesadas, reintentos garantizados o persistencia si el servidor se reinicia, el siguiente paso profesional es una cola real como Celery, Dramatiq o Redis Queue — mencionarlo en una entrevista demuestra mucho criterio).*

---

## 5. Configuración limpia con variables de entorno

Nunca subas claves a Git. Mantén un `.env` local (en `.gitignore`) y un `.env.example` sin secretos en el repositorio. En proyectos medianos, `pydantic-settings` valida tu configuración al arrancar:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite:///./app.db"
    api_key: str
    cors_origins: str = "http://localhost:5173"

    class Config:
        env_file = ".env"

settings = Settings()  # Falla inmediatamente al arrancar si falta API_KEY
```

Pasa ahora a **Práctica** para implementar la validación de `Authorization: Bearer` y un ejecutor seguro de tareas en segundo plano.
