# Despliegue en la nube para aplicaciones de IA

Ya desplegaste una demo: un frontend, una función de Python y poco más. Un sistema de IA **para un cliente** es otra cosa: respuestas
que tardan medio minuto, documentos que se procesan durante varios minutos, una clave de API que cuesta dinero cada vez que se usa y un
dueño de negocio que espera que funcione el lunes a las 8 sin que tú estés mirando.

Este capítulo te enseña a **elegir dónde y cómo desplegar** un sistema así y a **operarlo**. Se apoya en lo que ya sabes de Docker,
de colas y de CI/CD, logs y copias de seguridad (*Pruebas, CI/CD y operación*): aquí no se repiten, se aplican.

Un aviso: los precios, los límites y los planes gratuitos de los proveedores **cambian a menudo**. El capítulo habla de categorías y
nombra proveedores solo como ejemplos conocidos. Antes de decidir o de presupuestar, **confirma las condiciones actuales en la
documentación de cada uno**.

---

## 1. El mapa de opciones

Hay cuatro familias de sitios donde puede vivir tu backend. Se diferencian en **cuánto gestionas tú y cuánto gestiona el proveedor**.

- **Funciones serverless.** Subes tu código y la plataforma lo ejecuta **solo cuando llega una petición**; entre peticiones no hay
  ningún proceso tuyo en marcha. Ejemplos: las funciones de Vercel, Netlify o AWS Lambda. No administras servidores y con poco tráfico
  suele ser lo más barato. A cambio, cada ejecución tiene un tiempo máximo.
- **Plataformas de contenedores gestionadas (PaaS).** Les das un repositorio o una imagen de Docker y la mantienen **en marcha de forma
  continua**, con HTTPS, logs y despliegue automático. Ejemplos: Railway, Render, Fly.io o Google Cloud Run. Tienes un proceso de larga
  duración sin administrar el sistema operativo.
- **Servidor virtual propio (VPS).** Alquilas una máquina Linux (en proveedores como Hetzner o DigitalOcean) y lo instalas todo tú:
  Docker, el proxy, los certificados, las actualizaciones, las copias. Es lo que más capacidad da por cada dólar y lo que más trabajo
  te deja.
- **Grandes proveedores de nube.** AWS, Google Cloud y Azure ofrecen todo lo anterior y cientos de servicios más. Son la opción cuando el
  cliente ya trabaja con uno de ellos o tiene exigencias normativas. Su aprendizaje y su facturación son los más complejos.

| Si el sistema... | Opción razonable | Por qué |
|---|---|---|
| Es una demo o una API de respuestas cortas y poco tráfico | Funciones serverless | Sin mantenimiento; barato si casi no se usa |
| Hace streaming largo, usa WebSockets o necesita un worker | PaaS de contenedores | Proceso continuo sin administrar servidores |
| Tiene varios servicios, presupuesto mínimo y tú sabes Linux | VPS con Docker Compose | Mucha capacidad por poco dinero; el mantenimiento es tuyo |
| Es de un cliente que ya está en una gran nube o con exigencias normativas | El servicio de contenedores de esa nube | Se integra con sus cuentas, permisos y facturación |

La regla práctica para un freelance que empieza: **serverless para demos, PaaS de contenedores para sistemas de clientes** y VPS solo
cuando el ahorro compense tus horas de mantenimiento.

## 2. Por qué la IA tensa el modelo serverless

Las funciones serverless se diseñaron para peticiones cortas. Las aplicaciones de IA rompen ese supuesto por varios lados:

1. **Respuestas largas en streaming.** Una respuesta de un LLM puede tardar decenas de segundos. La función debe seguir viva todo ese
   tiempo, y no todas las plataformas ni configuraciones admiten streaming.
2. **Límite de duración.** Toda función tiene un tiempo máximo, que depende de la plataforma y del plan. Si lo superas, la plataforma
   corta la petición **a la mitad**: el usuario ve una respuesta truncada y tú pagas igualmente los tokens.
3. **Arranque en frío.** Si la función lleva un rato sin usarse, la primera petición espera a que se carguen el código y sus
   dependencias.
4. **Tareas de agentes.** Un agente que encadena diez llamadas al modelo puede tardar minutos. Procesar un PDF de 200 páginas (extraer,
   trocear, calcular embeddings) tampoco cabe en una petición.
5. **Nada sobrevive a la respuesta.** Lo que dejaste "para después" en memoria (una tarea en segundo plano, una caché) puede desaparecer
   en cuanto la función responde.

Necesitas un **proceso de larga duración** cuando las respuestas pueden acercarse al límite de tu plataforma, usas WebSockets, hay
trabajos de minutos o un worker que consume una cola.

No es todo o nada: DataPath usa una función de Python en Vercel porque sus peticiones son cortas. Un esquema mixto muy común es el
frontend en serverless y el backend de IA en un contenedor.

### Comprueba que entendiste

**Pregunta:** un cliente quiere un asistente que lea contratos de hasta 300 páginas y entregue un informe. Tu demo corre en funciones
serverless. ¿Qué cambia y por qué?

**Respuesta:** el análisis dura minutos y no cabe en el tiempo máximo de una función. Hace falta un proceso de larga duración: la API
recibe el contrato, crea una tarea y responde enseguida; un worker en un contenedor hace el análisis; el frontend consulta el estado
hasta que el informe está listo. El frontend puede seguir en serverless.

---

## 3. Contenedores listos para producción

Un Dockerfile de producción añade unas pocas garantías al que ya sabes escribir. Este parte del que usa el backend de DataPath:

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- **Imagen pequeña y reproducible.** Base `slim`, un `.dockerignore` y las versiones de `requirements.txt` **fijadas** (`fastapi==...`).
  Si no las fijas, la imagen del mes que viene tendrá librerías distintas a las que probaste.
- **Usuario sin privilegios.** Por defecto el proceso corre como `root`. Con `USER appuser`, quien explote un fallo de tu aplicación
  obtiene un usuario limitado, no el administrador.
- **Una sola responsabilidad.** Un contenedor ejecuta **un** proceso: la API, o el worker, o la base. La misma imagen puede arrancar
  como API o como worker cambiando solo el comando.
- **Configuración por variables de entorno.** La imagen es idéntica en pruebas y en producción; cambian las variables. Al arrancar,
  **valida la configuración**: si falta una variable obligatoria o tiene un valor imposible, el proceso se detiene con un mensaje claro.
  Mejor un despliegue que falla en el primer segundo que una aplicación que revienta con el primer usuario.
- **Comprobación de salud.** `HEALTHCHECK` le dice a Docker cómo saber si el contenedor funciona. Muchas plataformas ignoran esa
  instrucción y usan una ruta de salud que configuras en su panel: revisa cómo lo hace la tuya.

### El endpoint de salud

```python
@app.get("/health")
def health(response: Response):
    if not base_de_datos_responde():      # por ejemplo, ejecuta SELECT 1
        response.status_code = 503
        return {"estado": "caido"}
    return {"estado": "ok"}
```

Debe ser **rápido y barato**: comprueba lo imprescindible para atender peticiones y **nunca llama al LLM**, porque se ejecuta cada pocos
segundos y cada llamada cuesta dinero. El código de estado importa más que el texto: con él, la plataforma decide si envía tráfico a la
versión nueva o conserva la anterior.

### Apagado ordenado

En cada despliegue, la plataforma detiene el contenedor viejo enviándole la señal **SIGTERM** y, tras un plazo de gracia, lo mata. Un
proceso bien hecho, al recibirla, deja de aceptar trabajo nuevo, **termina lo que tiene entre manos** y sale. Uvicorn ya lo hace con las
peticiones en curso; en un worker lo programas tú. Por eso el `CMD` se escribe en forma de lista: tu programa recibe la señal
directamente, sin un shell intermedio que puede no reenviarla.

### Etiquetas de versión

No despliegues la etiqueta `latest`: no dice qué código contiene. Etiqueta cada imagen con el identificador corto del commit
(`mi-api:3f2a9c1`) o con una versión (`mi-api:1.4.0`). Así, volver atrás es desplegar la etiqueta anterior.

## 4. Secretos en producción

En producción **no subes el `.env` al servidor ni lo metes en la imagen**: cada plataforma tiene su apartado de variables de entorno o
su **gestor de secretos**, que guarda los valores cifrados y los inyecta en el proceso al arrancar.

- **Una clave por entorno y por cliente.** La clave del LLM de producción del cliente A no es la de pruebas ni la del cliente B. Si una
  se filtra, revocas solo esa; el gasto de cada cliente queda separado; y una prueba descontrolada no agota el presupuesto de producción.
- **Mínimo privilegio.** Si el proveedor permite limitar una clave a un proyecto o ponerle un tope de gasto, hazlo.
- **Rotación.** Cambia las claves cada cierto tiempo y siempre que alguien con acceso deje el proyecto. Para rotar sin caída: crea la
  clave nueva, actualiza el secreto, despliega, comprueba y **entonces** revoca la antigua.
- **Nunca en logs**, en mensajes de error ni en el frontend.

Si una clave se filtra, el orden ya lo conoces: **revocar primero**, crear otra y desplegar. Después mide el daño en el panel de uso
del proveedor y avisa al cliente con hechos.

---

## 5. La base de datos gestionada

Para un cliente, usa **PostgreSQL gestionado** (Neon, Supabase, el servicio de una gran nube o el de tu PaaS): a cambio de algo más de
dinero recibes copias de seguridad, actualizaciones y restauración.

**Conexiones y pooling.** Abrir una conexión es lento y el servidor admite un número limitado. Tu aplicación mantiene un **pool**: un
grupo de conexiones abiertas que se reutilizan (SQLAlchemy lo hace por ti). El problema aparece al multiplicar procesos: cada instancia
de la API y cada worker tienen su pool, y en serverless cada función en marcha abre las suyas. Calcula *instancias × tamaño del pool* y
compáralo con el máximo de tu plan. Si no cabe, se pone delante un **pooler** (PgBouncer, o el que muchos proveedores ofrecen con otra
URL de conexión). DataPath distingue por eso dos URL de Neon: la del pooler y la directa.

**Migraciones.** Se aplican con una herramienta como Alembic en **un paso propio del despliegue**, antes de arrancar la versión nueva, y
no dentro del arranque de cada instancia: con tres instancias, tres intentarían migrar a la vez. Suele recomendarse ejecutarlas por la
conexión directa, no por el pooler. Y cada migración debe ser compatible con la versión anterior del código para que el rollback sea
posible.

**Copias de seguridad.** Confirma en tu plan cada cuánto se hacen y cuánto se conservan, y haz una restauración de prueba antes de la
entrega.

## 6. Trabajos en segundo plano: API + cola + worker

Lo que tarda no se hace dentro de la petición, y en IA eso es casi todo lo interesante: ingerir documentos, ejecutar un agente,
generar un informe.

```
Cliente --POST /tareas--> API ---> cola ---> Worker ---> LLM, embeddings...
   ^                       |                   |
   |<-- 202 + id_tarea ----+                   v
   +--- GET /tareas/{id} --------------> estado en la base de datos
```

1. La **API** valida la petición, guarda una tarea `pendiente`, la encola y responde al instante con el código **202** (aceptado) y el
   identificador.
2. El **worker**, otro proceso con la misma imagen y otro comando, toma la tarea, la marca `en_curso`, hace el trabajo y la deja
   `completada` o `fallida`, con el resultado o el motivo del error.
3. El **cliente** consulta `GET /tareas/{id}` cada pocos segundos y muestra el progreso.

Tres detalles separan un sistema serio de uno frágil:

- **El estado vive en la base de datos**, no en la memoria del worker. Si el worker se reinicia, la tarea no desaparece.
- **Reintentos con límite.** Las llamadas a un LLM fallan a veces. La tarea se reintenta un número máximo de veces, con espera creciente,
  y después queda `fallida` de forma visible. Sin límite, una tarea imposible gasta tokens para siempre.
- **Idempotencia.** Una tarea puede ejecutarse dos veces (el worker murió justo antes de marcarla). Repetirla no debe duplicar
  documentos ni enviar dos correos.

Como cola puedes usar Redis con una librería de tareas (Celery, RQ, arq) o, para volúmenes pequeños, **una tabla de PostgreSQL**: el
worker toma la siguiente fila pendiente con `SELECT ... FOR UPDATE SKIP LOCKED`, que impide que dos workers tomen la misma. En Docker
Compose, el worker es un servicio más: el mismo `build` que la API y otro `command`, por ejemplo `["python", "-m", "app.worker"]`.

### Comprueba que entendiste

**Pregunta:** el worker tarda cuatro minutos en ingerir un manual. A mitad de la tarea despliegas y la plataforma reinicia el worker.
¿Qué debe ocurrir para que el usuario no pierda su documento?

**Respuesta:** la tarea y su estado están en la base de datos. Al recibir SIGTERM, el worker la termina si le da tiempo o la devuelve a
`pendiente`; si lo matan antes, un control detecta las tareas que llevan demasiado tiempo `en_curso` y las vuelve a encolar. El worker
nuevo la retoma y, como la ingesta es idempotente, repetirla no duplica fragmentos.

---

## 7. Dominio, HTTPS y proxy inverso

Tu aplicación escucha en un puerto y habla HTTP sin cifrar. Nunca se expone así a internet. Delante va un **proxy inverso**: recibe las
peticiones en el puerto 443, **termina el HTTPS** (descifra con el certificado) y las reenvía a tu contenedor.

- En **serverless y PaaS**, el proxy y los certificados los pone la plataforma. Tú añades el dominio en su panel y creas el registro DNS
  que te indican.
- En un **VPS** lo montas tú, con nginx o Caddy. Caddy solicita y renueva los certificados automáticamente; con nginx necesitas una
  herramienta aparte.

Los cambios de DNS tardan en propagarse: no los hagas una hora antes de la demostración.

Dos avisos para IA. El proxy tiene sus propios **tiempos de espera** y puede acumular la respuesta, lo que rompe el streaming (ya viste
cómo desactivar ese *buffering*). Y en un VPS, lo único abierto al mundo es el proxy; la base de datos no se publica. En el
`docker-compose.yml` de DataPath los puertos se enlazan a `127.0.0.1` precisamente para eso.

## 8. Entornos y despliegue desde CI

Tres entornos con el mismo código y distintas variables: **local** (la base de Docker Compose y una clave de desarrollo con tope
bajo), **pruebas o *staging*** (base y clave propias, para probar la versión exacta antes de publicarla) y **producción** (base y
claves del cliente).

Con presupuesto ajustado, *staging* puede ser una instancia mínima, pero nunca escribe en la base de producción.

El recorrido de un cambio: push a `main` → la CI ejecuta el linter y las pruebas → se construye la imagen con la etiqueta del commit →
se aplican las migraciones → se despliega → la plataforma consulta `/health` y, si falla, conserva la versión anterior. Muchas PaaS lo
hacen al conectar el repositorio. En un VPS lo escribes tú en GitHub Actions: construir, subir la imagen a un registro, entrar por SSH
y ejecutar `docker compose pull` y `docker compose up -d`.

## 9. Observabilidad mínima

Los conceptos están en *Pruebas, CI/CD y operación*. El mínimo para un cliente:

- **Logs** estructurados por la salida estándar, sin secretos ni datos personales.
- **Errores**: un servicio de seguimiento que te avise antes que el cliente.
- **Tiempo de respuesta** de cada petición y, aparte, de cada llamada al LLM, para saber si lo lento es tu código o el modelo.
- **Uso del LLM**: tokens de entrada y de salida por petición. Es tu contador de dinero.
- **Alertas**, pocas y accionables: el servicio no responde, suben los errores, la cola crece sin parar, el gasto diario supera un
  umbral.

---

## 10. Costos: cuánto cuesta al mes y cuánto cobrar

El costo mensual tiene tres partes: **alojamiento** (API y worker), **base de datos** y **tokens del LLM**. Las dos primeras son casi
fijas; la tercera crece con el uso y es la que puede dispararse.

**Ejemplo con números inventados** (no son tarifas de ningún proveedor; solo ilustran el método). Un asistente para una clínica dental:

| Concepto | Cuenta (cifras inventadas) | Mensual |
|---|---|---|
| Alojamiento: API + worker | Dos servicios pequeños | 14,00 |
| Base de datos gestionada | Plan básico | 10,00 |
| Tokens de entrada | 3.000 conversaciones × 4.000 tokens = 12 millones, a 1,00 por millón | 12,00 |
| Tokens de salida | 3.000 conversaciones × 500 tokens = 1,5 millones, a 4,00 por millón | 6,00 |
| **Total** | | **42,00** |

Los tokens de **entrada** pesan más de lo que esperas, porque cada mensaje reenvía las instrucciones, el historial y los fragmentos del
RAG. Calcula siempre un **escenario alto** (¿y si el uso se triplica?) y el **costo por conversación**, que te dice si es rentable.

**Topes y alertas.** Activa en el proveedor del LLM y en el alojamiento los límites de gasto y los avisos que ofrezcan. Además, pon los
tuyos en el código: máximo de tokens por respuesta, límite de peticiones por usuario y un corte diario. Un agente en bucle o un bot
atacando un formulario pueden gastar en una noche el presupuesto del mes.

**Del costo al precio.** El cliente paga el valor del servicio, con tu costo como suelo. Dos formas habituales:

- **Infraestructura a nombre del cliente**: él paga a los proveedores y tú cobras una cuota de mantenimiento. Es lo más limpio.
- **Cuota mensual con todo incluido**: sumas el escenario alto, un margen para imprevistos y tus horas, y fijas por contrato un tope de
  uso y el precio del excedente.

En ambos casos, enséñale la tabla.

## 11. De quién son las cuentas y qué entregas

Las cuentas de alojamiento, base de datos, dominio y proveedor del LLM deben estar **a nombre del cliente**, con su correo y su medio de
pago, y tú como colaborador invitado. Si están a tu nombre, su negocio depende de tu tarjeta y tú cargas con facturas ajenas. El
dominio es **siempre** suyo.

Al terminar entregas:

- Acceso de administrador a las cuentas y al repositorio.
- Un documento de operación breve (*runbook*): cómo desplegar, volver atrás, ver los logs y el gasto, rotar las claves y restaurar una
  copia.
- La lista de variables de entorno (`.env.example`, sin valores reales) y un diagrama de las piezas.
- La estimación de costo mensual y los topes configurados.

Cuando acabe el contrato, retira tus accesos y rota las claves que conociste.

## 12. Lista de comprobación previa a producción

- [ ] Imagen con versiones fijadas y usuario sin privilegios.
- [ ] La configuración se valida al arrancar.
- [ ] Secretos en el gestor de la plataforma, con una clave de LLM propia de producción.
- [ ] `/health` responde y la plataforma lo usa en cada despliegue.
- [ ] Migraciones como paso del despliegue; rollback ensayado.
- [ ] Copias automáticas y una restauración de prueba hecha.
- [ ] Tareas largas por la cola, con estado en la base y reintentos limitados.
- [ ] HTTPS en el dominio del cliente; base de datos inaccesible desde internet.
- [ ] Logs, seguimiento de errores y alertas de caída y de gasto.
- [ ] Topes de gasto en el proveedor del LLM y límites en el código.
- [ ] Cuentas del cliente y documento de operación escrito.

---

## 13. Mini-práctica: tu primer sistema con worker

Despliega un backend pequeño con todas las piezas. El trabajo "largo" puede ser una función que espera 20 segundos.

1. **API en FastAPI**: `GET /health` (comprueba la base), `POST /tareas` (crea una tarea `pendiente` y responde 202 con su id) y
   `GET /tareas/{id}` (estado y resultado).
2. **Worker**: un segundo proceso que toma tareas de una tabla de PostgreSQL, reintenta hasta tres veces y termina bien al recibir
   SIGTERM.
3. **Contenedor**: Dockerfile con usuario sin privilegios; en local, Docker Compose con `api`, `worker` y `db`.
4. **Nube**: una base PostgreSQL gestionada y una plataforma de contenedores con dos servicios creados desde la misma imagen. Usa los
   planes gratuitos o de prueba que existan cuando lo hagas y anota sus límites.
5. **Operación**: secretos en el panel de la plataforma, ruta de salud configurada y despliegue disparado por un push.
6. **Cierre**: la tabla de costo mensual con las tarifas reales de ese día y un `README` con los pasos de despliegue y de rollback.

Guarda el repositorio: es la plantilla de tus proyectos con clientes y la base del proyecto del MVP.

---

## Resumen del capítulo

| Tema | Lo esencial |
|---|---|
| Opciones | Serverless para lo corto, PaaS para procesos continuos, VPS si sabes mantenerlo, gran nube si el cliente ya está allí |
| IA y serverless | Streaming largo, límite de duración, arranque en frío y agentes piden un proceso de larga duración |
| Contenedor | Imagen fijada, sin root, un proceso, configuración validada, salud, SIGTERM, etiqueta por versión |
| Secretos | Gestor de la plataforma; una clave por entorno y cliente; rotar; ante una fuga, revocar primero |
| Base de datos | Gestionada; instancias × pool frente al máximo; migraciones como paso del despliegue |
| Tareas largas | API + cola + worker; estado en la base; reintentos con límite; idempotencia |
| Costos y entrega | Alojamiento + base + tokens; escenario alto; topes; cuentas a nombre del cliente |

## Autoevaluación final

1. Nombra tres motivos por los que una aplicación de IA puede no caber en serverless.
2. ¿Por qué `/health` no debe llamar al LLM?
3. ¿Qué hace un proceso bien diseñado al recibir SIGTERM?
4. ¿Por qué una clave de LLM distinta por cliente y por entorno?
5. Tienes 4 instancias con un pool de 10 conexiones y tu plan admite 25. ¿Qué pasa y qué opciones tienes?
6. ¿Por qué el estado de una tarea se guarda en la base y no en la memoria del worker?
7. ¿A nombre de quién deben estar las cuentas y por qué?

**Respuestas:** 1) Streaming largo, límite de duración, arranque en frío, tareas de minutos (valen tres). 2) Se ejecuta cada pocos
segundos: sería lento y costaría dinero. 3) Deja de aceptar trabajo nuevo, termina o devuelve lo que tiene en curso y sale. 4) Para
revocar solo la afectada, separar el gasto y que las pruebas no consuman el presupuesto de producción. 5) Pueden abrirse 40 conexiones
y solo caben 25: habrá errores; reduce el pool o las instancias, o pon un pooler. 6) Porque el worker puede reiniciarse; en la base, la
tarea sobrevive y otro worker la retoma. 7) Del cliente: su negocio no debe depender de tu tarjeta ni de tu acceso.
