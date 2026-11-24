# Automatizaciones e integraciones: webhooks, bots de mensajería y OAuth

En el capítulo anterior viste la parte comercial: qué vendes, cómo lo presupuestas y cómo defines el alcance. Este es la parte
**técnica** de eso mismo. Un negocio pequeño no te contrata para "usar un LLM": te contrata para que un mensaje de WhatsApp se responda
solo, para que una factura en PDF acabe en su hoja de cálculo o para que cada contacto nuevo quede registrado en su CRM. El modelo de IA
es una pieza; el resto es **conectar sistemas** que no fueron pensados para hablar entre sí, y hacerlo de forma que no se rompa cuando
nadie está mirando.

Ya sabes construir una API con FastAPI, llamar a un LLM, hacer RAG y proteger secretos. Aquí aprenderás lo que falta para entregar una
automatización real: recibir **webhooks**, construir un **bot de mensajería**, guardar el **estado de cada conversación**, pedir permiso
para entrar en las herramientas del cliente con **OAuth 2.0**, programar tareas, decidir cuándo usar una plataforma **sin código** y
hacer que todo sea **fiable**.

Una advertencia que vale para todo el capítulo: los conceptos (cómo funciona un webhook, una firma HMAC o el flujo de OAuth) son estables
desde hace años. Los detalles de cada plataforma (nombres de endpoints, límites, precios, requisitos de aprobación) cambian. Aprende lo
primero aquí y **confirma siempre lo segundo en la documentación oficial** antes de prometerle algo a un cliente.

---

## 1. Anatomía de una automatización

Toda automatización, por compleja que parezca, tiene tres partes:

| Parte | Qué es | Ejemplo |
|---|---|---|
| **Disparador** (*trigger*) | Lo que la pone en marcha | Llega un mensaje, se envía un formulario, son las 8:00 |
| **Pasos** | Lo que se hace con los datos: validar, transformar, consultar, decidir (aquí suele entrar el LLM) | Clasificar el mensaje, buscar en los documentos |
| **Acción** | El efecto final en otro sistema | Responder, escribir una fila, crear un contacto, avisar a una persona |

Antes de escribir código, dibuja estas tres partes en un papel con el cliente. Ese dibujo será después el documento de flujo que le
entregas (sección 11).

### Evento frente a consulta periódica

Hay dos formas de enterarte de que algo pasó en otro sistema:

- **Consulta periódica** (*polling*): tu programa pregunta cada cierto tiempo "¿hay algo nuevo?". Es simple y no necesita que tu
  servidor sea accesible desde internet, pero desperdicia peticiones, reacciona con retraso y te obliga a recordar qué fue lo último que
  viste para no procesarlo dos veces.
- **Evento** (*webhook*): el otro sistema te avisa en el momento, haciendo una petición HTTP a una URL tuya. Es inmediato y eficiente,
  pero exige un servidor público con HTTPS y bastante cuidado, como verás enseguida.

Regla práctica: si la plataforma ofrece webhooks, úsalos; si no (muchas hojas de cálculo, sistemas antiguos, un buzón de correo), haz
una consulta periódica con una tarea programada (sección 7).

---

## 2. Webhooks a fondo

Un **webhook** es una API al revés. Normalmente tú llamas a la API de otro; con un webhook, **el otro sistema llama a la tuya**: registras
una URL en su panel (o mediante su API) y, cada vez que ocurre un evento, te envía un `POST` con un JSON que lo describe.

### Recibirlo en FastAPI

Un webhook es un endpoint `POST` normal, con dos particularidades: necesitas el **cuerpo crudo** (los bytes exactos que llegaron) para
verificar la firma, y debes responder **rápido**.

```python
import json
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request

app = FastAPI()

@app.post("/webhooks/pagos")
async def recibir_pago(request: Request, tareas: BackgroundTasks):
    cuerpo = await request.body()                          # bytes exactos, sin tocar
    cabecera = request.headers.get("X-Firma")              # el nombre lo define cada emisor
    if not firma_valida(SECRETO, cuerpo, cabecera):        # la escribirás en la práctica
        raise HTTPException(status_code=401, detail="Firma no válida")
    evento = json.loads(cuerpo)
    tareas.add_task(procesar_evento, evento)               # se ejecuta después de responder
    return {"recibido": True}
```

### Responde rápido y procesa después

El emisor espera tu respuesta solo unos segundos. Si tardas (porque dentro del endpoint llamas a un LLM, que puede tardar bastante), dará
la entrega por fallida y **la reintentará**, aunque tú sí la estés procesando. Resultado: trabajo duplicado y respuestas repetidas.

Por eso el patrón es siempre el mismo: **verificar, guardar o encolar, responder `2xx` y procesar después**. `BackgroundTasks` de FastAPI
sirve para empezar, pero tiene un límite: la tarea vive en la memoria del proceso. Si el servidor se reinicia a mitad, el evento se
pierde, y en plataformas *serverless* el proceso puede detenerse justo después de responder. La versión robusta guarda primero el evento
en una tabla y lo procesa un trabajador aparte (sección 7).

### Verificar la firma

Tu URL es pública: cualquiera que la descubra puede enviarte eventos falsos ("pago recibido"). Para evitarlo, muchos emisores **firman**
cada entrega con HMAC, que ya conoces del capítulo de seguridad:

1. Al registrar el webhook, el emisor y tú acuerdan un **secreto** compartido.
2. En cada entrega, el emisor calcula `HMAC-SHA256(secreto, cuerpo)` y lo envía en una cabecera.
3. Tú recalculas lo mismo con **tu** copia del secreto y el cuerpo que recibiste. Si coincide, el mensaje viene de quien conoce el secreto
   y nadie lo modificó por el camino.

El cálculo, visto desde el lado de quien firma:

```python
import hashlib, hmac

firma = hmac.new(b"secreto-compartido", b'{"id": "evt_1"}', hashlib.sha256).hexdigest()
```

Tres detalles que causan casi todos los fallos:

- **Firma los bytes crudos.** Si conviertes el cuerpo a diccionario y lo vuelves a serializar, cambian los espacios o el orden de las
  claves y la firma deja de coincidir. Por eso el ejemplo usa `await request.body()` y no un modelo de Pydantic.
- **Compara con `hmac.compare_digest`**, no con `==`, para que la comparación tarde lo mismo acierte o no (ataque de tiempo).
- **Si falta la cabecera, rechaza.** Negar por defecto.

Algunos emisores incluyen además una **marca de tiempo** dentro de lo firmado, para que puedas rechazar entregas antiguas que alguien
capturó y reenvía (ataque de repetición). Otros no firman el cuerpo y, en su lugar, envían en una cabecera un **token secreto** que tú
elegiste al registrar el webhook; se compara igual, en tiempo constante. El formato exacto de cada uno está en su documentación.

### Reintentos e idempotencia

Los emisores serios reintentan cuando no reciben un `2xx`. Eso es bueno (si tu servidor estuvo caído un minuto, no pierdes el evento),
pero tiene una consecuencia: la entrega es **"al menos una vez"**, no "exactamente una vez". Recibirás eventos repetidos: porque tardaste
en responder, porque tu `200` se perdió en la red o porque el emisor lo envió dos veces.

Tu receptor debe ser **idempotente**: procesar dos veces el mismo evento tiene que dejar todo igual que procesarlo una. Es la misma idea
de la clave de idempotencia que viste en el capítulo de APIs, con los papeles invertidos: ahora la clave la pone el emisor, porque casi
todos los eventos traen un **identificador único**. La técnica:

```sql
CREATE TABLE eventos_procesados (
    evento_id   TEXT PRIMARY KEY,
    recibido_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO eventos_procesados (evento_id) VALUES (%s) ON CONFLICT DO NOTHING;
```

Si el `INSERT` no insertó ninguna fila, ese evento ya lo viste: respondes `200` y no haces nada más. La clave primaria garantiza que,
aunque lleguen dos copias a la vez, solo una gane.

### El orden no está garantizado

Con reintentos y entregas en paralelo, "pedido actualizado" puede llegar **antes** que "pedido creado". No asumas el orden de llegada:
usa la fecha o el número de versión que trae el evento y descarta el que sea más antiguo que lo que ya tienes, o trata el evento solo
como un aviso y pide el estado actual a la API del emisor.

### Probarlos en local con un túnel

El emisor no puede llamar a `localhost`. Para desarrollar se usa un **túnel**: un programa (ngrok y Cloudflare Tunnel son los más
conocidos) que te da una URL pública con HTTPS y reenvía las peticiones a tu puerto local. Arrancas `uvicorn`, arrancas el túnel,
registras la URL del túnel como webhook y ves llegar los eventos reales a tu máquina. Ten en cuenta que en los planes gratuitos la URL
suele cambiar en cada arranque, así que tendrás que volver a registrarla, y que el túnel es para desarrollar, no para producción.
Además, muchos paneles permiten **reenviar** un evento de prueba, y siempre puedes guardar un cuerpo real en un archivo y repetirlo con
`curl` o con `TestClient`.

### Comprueba que entendiste

**Pregunta:** tu endpoint de webhook verifica la firma, llama al LLM, envía la respuesta al usuario y entonces devuelve `200`. Algunos
usuarios reciben la misma respuesta dos o tres veces. ¿Qué está pasando y qué dos cambios lo arreglan?

**Respuesta:** el LLM tarda más de lo que el emisor espera, así que da la entrega por fallida y la reintenta mientras la primera sigue en
curso. Los dos cambios: responder `2xx` de inmediato y procesar en segundo plano, y deduplicar por el id del evento para que un reintento
no vuelva a ejecutar nada.

---

## 3. Bots de mensajería: Telegram y WhatsApp

Un bot de mensajería es un webhook con una acción de respuesta. Vas a aprender con Telegram, porque crear un bot allí es gratis, inmediato
y sin aprobaciones, y a vender sobre todo WhatsApp, porque es donde están los clientes de tus clientes. La arquitectura es la misma.

### Arquitectura de un bot de Telegram

1. Creas el bot hablando con **BotFather** (el bot oficial de Telegram para crear bots), que te da un **token**. Ese token es un secreto:
   va en una variable de entorno.
2. Telegram te entrega los mensajes de dos maneras, que no se pueden usar a la vez: consulta periódica (tu programa llama al método
   `getUpdates`) o webhook (registras tu URL con `setWebhook` y Telegram te envía cada actualización).
3. Cada actualización (*update*) es un JSON con un identificador de la actualización y, si es un mensaje, el identificador del chat, los
   datos del remitente y el texto.
4. Para responder, tu servidor llama al método `sendMessage` de la API del bot con el identificador del chat y el texto.

Al registrar el webhook puedes indicar un token secreto que Telegram enviará en una cabecera de cada entrega; compruébalo como comprobarías
una firma. Los nombres exactos de campos, métodos y cabeceras están en la documentación oficial de la Bot API.

### El flujo completo

```
mensaje entrante
  → verificar el origen y deduplicar
  → responder 200
  → cargar el estado y el historial de ese chat
  → ¿lo atiende un humano? → sí: no responder, solo guardar
  → LLM (instrucciones + historial + documentos del negocio)
  → enviar la respuesta
  → guardar el mensaje, la respuesta y el nuevo estado
```

Recuerda que el texto del usuario es **entrada no confiable**: puede intentar que el modelo ignore sus instrucciones. No le des al bot
más permisos de los que necesita y valida en tu código cualquier acción con consecuencias.

### Cuándo pasar a un humano

Un bot que nunca cede la conversación acaba haciendo perder clientes. Escala cuando:

- El usuario lo pide ("quiero hablar con una persona").
- El modelo no encuentra la respuesta en los documentos, o la clasificación tiene poca confianza.
- El tema es delicado: quejas, devoluciones, pagos, salud, asuntos legales.
- Hay intención de compra y el negocio quiere cerrar la venta con una persona.
- El bot ya falló dos o tres veces seguidas en la misma conversación.

Escalar significa tres cosas: marcar el chat como atendido por un humano (y que el bot **deje de responder** en él), avisar al equipo con
el contexto (un mensaje a un grupo interno, un correo) y decirle al usuario que una persona le escribirá.

### Diferencias prácticas con WhatsApp Business

La aplicación WhatsApp Business del teléfono no es lo que automatizas: un bot se conecta a la **plataforma de WhatsApp Business** (la API
de Meta), directamente o a través de un proveedor intermediario. Frente a Telegram, cambia esto:

| Aspecto | Telegram | WhatsApp Business (plataforma) |
|---|---|---|
| Alta | Minutos, con BotFather | Cuenta de empresa en Meta, un número dedicado y, según el caso, verificación del negocio |
| Quién inicia | El bot responde con libertad a quien le escribió | Fuera de la ventana de conversación solo puedes enviar **plantillas** |
| Plantillas | No existen | Mensajes predefinidos que Meta debe **aprobar** antes de usarlos |
| Ventana de conversación | No aplica | Tras el último mensaje del usuario tienes un tiempo limitado para responder con texto libre |
| Costo | La API del bot es gratuita | Se cobra según reglas que dependen del tipo de mensaje y del país |
| Normas | Pocas restricciones | Políticas comerciales estrictas; incumplirlas puede bloquear el número |

Los plazos, las categorías de plantillas, los precios y los requisitos de verificación han cambiado varias veces. **No los cites de
memoria en una propuesta**: revisa la documentación oficial de Meta (o la del proveedor) el día que presupuestas. Lo que sí es estable y
debes prever: el alta tarda (pide los accesos el primer día), el número y la cuenta deben ser **del cliente**, y ese costo va en la
sección "No incluye" de tu alcance.

---

## 4. Estado de conversación y memoria por chat

El LLM no recuerda nada entre llamadas, y tu servidor tampoco debería: si guardas las conversaciones en un diccionario en memoria, se
pierden en cada despliegue y no funcionan si hay más de un proceso. El estado va en la **base de datos**, con el identificador del chat
como clave.

Hay dos cosas distintas que guardar:

- **El historial**: los mensajes del usuario y del bot. Es lo que le pasas al modelo como contexto.
- **El estado**: en qué punto del proceso está la conversación (`inicio`, `pidiendo_fecha`, `esperando_confirmacion`, `humano`) y los
  datos ya recogidos (nombre, servicio, fecha).

```sql
CREATE TABLE conversaciones (
    chat_id        TEXT PRIMARY KEY,
    estado         TEXT NOT NULL DEFAULT 'inicio',
    datos          JSONB NOT NULL DEFAULT '{}',
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE mensajes (
    id        BIGSERIAL PRIMARY KEY,
    chat_id   TEXT NOT NULL REFERENCES conversaciones (chat_id),
    rol       TEXT NOT NULL,              -- 'user' o 'assistant'
    contenido TEXT NOT NULL,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

Criterios prácticos:

- **Limita el historial** que envías al modelo: los últimos N mensajes, o un resumen de lo anterior más los últimos. Cada token del
  historial se paga en cada respuesta.
- **Aísla por chat y por cliente.** Toda consulta filtra por `chat_id` (y por el cliente, si un mismo servidor atiende a varios
  negocios). Mezclar el historial de dos personas es un fallo grave de privacidad.
- **Caduca las conversaciones**: si el último mensaje fue hace días, empieza de cero en vez de arrastrar un contexto viejo.
- **Deja en tu código lo que debe ser exacto.** Que el flujo de una reserva pase de pedir la fecha a confirmar lo decide una máquina de
  estados sencilla; el LLM interpreta lo que escribió la persona y redacta la respuesta.
- **Guarda solo los datos necesarios** y acuerda con el cliente cuánto tiempo se conservan.

### Comprueba que entendiste

**Pregunta:** tu bot guarda el historial en un diccionario de Python en memoria y funciona bien en tu máquina. ¿Qué dos problemas
aparecerán en producción?

**Respuesta:** el historial se pierde cada vez que el servidor se reinicia o se despliega una versión nueva, y si la plataforma ejecuta
varios procesos (o funciones *serverless*), cada uno tiene su propio diccionario y el bot "olvida" según quién atienda el mensaje.

---

## 5. OAuth 2.0 desde cero

Tu automatización necesita escribir en la hoja de cálculo del cliente, leer su calendario o crear contactos en su CRM. La forma incorrecta
es pedirle su contraseña. La correcta es **OAuth 2.0**: un protocolo para que el dueño de una cuenta le dé a una aplicación un permiso
**limitado y revocable**, sin entregarle la contraseña. Lo has usado como usuario cada vez que pulsaste "Continuar con Google" y viste
una pantalla que decía "esta aplicación quiere ver tu calendario".

### Los roles

| Rol | Quién es en tu proyecto |
|---|---|
| **Dueño del recurso** | Tu cliente, el titular de la cuenta |
| **Cliente** (la aplicación) | Tu automatización. Ojo: en OAuth "cliente" es tu programa, no la persona que te paga |
| **Servidor de autorización** | El del proveedor: muestra la pantalla de consentimiento y emite los tokens |
| **Servidor de recursos** | La API del proveedor con los datos (hojas, calendario, CRM) |

Antes de empezar, registras tu aplicación en el panel de desarrolladores del proveedor. Obtienes un **identificador de cliente** (público)
y un **secreto de cliente** (privado, solo en tu backend), y declaras tu **URI de redirección**: la URL de tu servidor a la que el
proveedor devolverá al usuario.

### El flujo de código de autorización

1. Tu aplicación envía al usuario a la página de autorización del proveedor, con el identificador de cliente, la URI de redirección, los
   **alcances** que pide y un valor aleatorio llamado `state`.
2. El usuario inicia sesión **en el proveedor** (tu aplicación nunca ve la contraseña) y acepta los permisos.
3. El proveedor redirige al usuario a tu URI de redirección con un **código** de un solo uso y el mismo `state`.
4. Tu backend comprueba que el `state` es el que generó (evita que alguien te cuele una autorización ajena) y **canjea el código**: hace
   una petición de servidor a servidor con el código, el identificador y el secreto de cliente.
5. El proveedor responde con un **token de acceso** y, normalmente, un **token de refresco**.
6. Tu aplicación llama a la API con `Authorization: Bearer <token de acceso>`.

¿Por qué ese paso intermedio del código? Porque la redirección pasa por el navegador, donde todo queda a la vista (historial, registros).
El código solo no sirve de nada: hay que canjearlo desde el backend con el secreto de cliente, así que los tokens nunca viajan por el
navegador. Verás también **PKCE**, una protección adicional para ese canje que hoy se recomienda en todos los casos.

### Tokens de acceso y de refresco

- El **token de acceso** vive poco (la respuesta suele indicar su duración en segundos con `expires_in`). Si se filtra, el daño es breve.
- El **token de refresco** vive mucho y sirve para pedir tokens de acceso nuevos sin molestar al usuario. Es la credencial valiosa.

Tu código debe refrescar el token de acceso **un poco antes** de que venza, no justo al vencer, para que no caduque a mitad de una
petición. Y debe estar preparado para que el refresco falle: el usuario puede **revocar** el permiso cuando quiera y los proveedores
caducan tokens por inactividad o por sus propias políticas. En ese caso, la automatización se detiene, avisa y pide autorizar de nuevo.

### Alcances mínimos

Los **alcances** (*scopes*) son los permisos concretos. Pide solo los que usas: si vas a añadir filas a una hoja, no pidas acceso a todo
el almacenamiento ni al correo. Menos alcances significan menos daño si algo se filtra, una pantalla de consentimiento que asusta menos
y, en algunos proveedores, evitar un proceso de revisión de la aplicación que exigen para los permisos más sensibles.

### Dónde guardar los tokens

- En la **base de datos del backend**, asociados al cliente y al proveedor, con su fecha de vencimiento. El token de refresco, **cifrado**
  con una clave que está en una variable de entorno.
- Nunca en el frontend, en `localStorage`, en el repositorio, en los logs ni en un mensaje de chat.
- Con una forma de borrarlos cuando termina el contrato.

Dos notas prácticas. Algunos proveedores ofrecen alternativas más simples para automatizaciones sin usuario delante, como las cuentas de
servicio, a las que el cliente da acceso a un recurso concreto compartiéndolo con ellas; comprueba si tu caso lo permite. Y en las
plataformas sin código (sección 8) el flujo de OAuth ya viene hecho: el cliente pulsa "conectar" y la plataforma guarda los tokens.

---

## 6. Claves de API de terceros y secretos por cliente

No todo usa OAuth. Muchos servicios (el proveedor del LLM, el bot de Telegram, bastantes CRM) funcionan con una **clave de API**. Todo lo
del capítulo de seguridad sigue valiendo, y al trabajar para varios clientes se añade:

- **Cada cliente, sus propias credenciales**, idealmente creadas en **su** cuenta. El gasto es suyo, puede revocarlas sin depender de ti
  y un problema con un cliente no afecta a los demás.
- **Nunca reutilices** tu clave personal del LLM para el proyecto de un cliente.
- Si cada cliente tiene su despliegue, usa variables de entorno separadas. Si un mismo servidor atiende a varios, guarda las credenciales
  cifradas en una tabla por cliente y cárgalas según a quién pertenece el evento.
- **Mínimo privilegio y límite de gasto** siempre que el proveedor lo permita.
- **Rotación**: ten claro cómo se cambia cada clave, y cámbialas al terminar el proyecto o si sospechas que se filtró.
- Que el cliente te las pase por un canal seguro (un gestor de contraseñas, o escribiéndolas él mismo en el panel de secretos), no por
  chat.

### Comprueba que entendiste

**Pregunta:** un cliente te ofrece su usuario y contraseña de Google para que conectes su calendario "más rápido". ¿Por qué OAuth es
mejor para los dos?

**Respuesta:** con la contraseña tendrías acceso a toda su cuenta (correo, archivos, pagos), no podría retirarte el acceso sin cambiarla
y cualquier incidente recaería sobre ti. Con OAuth concede solo los alcances necesarios, puede revocarlos cuando quiera sin tocar su
contraseña y tú nunca llegas a conocerla.

---

## 7. Tareas programadas y colas, en lo básico

### Tareas programadas

Cuando no hay evento que escuchar, o el trabajo es periódico (un resumen diario, sincronizar una hoja cada hora), se usa una **tarea
programada**. El formato clásico es la expresión **cron**, con cinco campos: minuto, hora, día del mes, mes y día de la semana.
`0 8 * * *` significa "todos los días a las 8:00"; `*/15 * * * *`, "cada 15 minutos". La mayoría de las plataformas de despliegue y de
automatización tienen su propio planificador con esta sintaxis o una parecida.

Tres cuidados: la **zona horaria** (los servidores suelen ir en UTC; las 8:00 del servidor no son las 8:00 de tu cliente), que la tarea
sea **idempotente** (si se ejecuta dos veces, no envía dos correos) y que dos ejecuciones **no se solapen** si una tarda más que el
intervalo.

### Colas

Una **cola** separa "recibir trabajo" de "hacerlo". El webhook mete una tarea en la cola y responde; un **trabajador** (otro proceso) las
saca una a una y las ejecuta. Ganas tres cosas: el receptor responde al instante, si llegan cien mensajes de golpe se procesan a un
ritmo que tu servidor y los límites de la API del LLM aguantan, y una tarea que falla se puede reintentar sin perderse.

Para empezar no necesitas infraestructura nueva: una tabla en PostgreSQL con las columnas `estado` (`pendiente`, `en_proceso`, `hecha`,
`fallida`), `intentos` y `proximo_intento_en` ya es una cola. Con más volumen se usan sistemas dedicados (colas sobre Redis, servicios
gestionados), pero la idea no cambia.

---

## 8. Plataformas sin código: n8n, Make y Zapier

Son herramientas visuales para construir automatizaciones conectando bloques: un disparador y una cadena de pasos, cada uno con un
conector ya hecho para un servicio (correo, hojas de cálculo, CRM, mensajería). Zapier y Make son servicios en la nube; n8n se puede usar
en la nube o instalar en un servidor propio. Sus planes y límites cambian: revísalos antes de presupuestar.

| Conviene sin código | Conviene código |
|---|---|
| El flujo es lineal: llega algo, se transforma, se envía | Hay lógica compleja, muchos casos especiales o estado de conversación |
| Los servicios ya tienen conector, con el OAuth resuelto | Necesitas pruebas automáticas y control de versiones de verdad |
| El cliente quiere ver el flujo y tocarlo él mismo | El volumen es alto y el costo por ejecución de la plataforma se dispara |
| Hay que entregar en días | Necesitas RAG, evaluaciones o control fino del prompt y del costo |

### El modelo mixto

Lo que más vas a entregar es una combinación: **el flujo en n8n y la inteligencia en tu API**. La plataforma se ocupa de los conectores
(recibir el correo, escribir en la hoja, avisar por chat) y, en el paso que requiere IA, hace una petición HTTP a un endpoint tuyo de
FastAPI (`POST /clasificar`, `POST /extraer`) que devuelve un JSON estructurado. Así el cliente ve y entiende su flujo, tú conservas en
código, con pruebas, la parte difícil, y esa API la puedes reutilizar con el siguiente cliente. Protege el endpoint con una clave de API
propia por cliente: es una URL pública como cualquier otra.

---

## 9. Patrones de automatización con IA que se venden

Casi todos los encargos son variaciones de cuatro patrones. Fíjate en que en todos el LLM devuelve **datos estructurados** que tu código
valida, y en todos existe un camino hacia una persona.

| Patrón | Disparador | Qué hace la IA | Acción | Vía de escape |
|---|---|---|---|---|
| **Clasificar y enrutar** mensajes o correos | Llega un mensaje | Devuelve categoría, urgencia y confianza | Lo asigna al área o lo responde | Confianza baja o categoría delicada → persona |
| **Extraer datos** de documentos a una hoja | Llega un PDF o una foto | Extrae los campos con salida estructurada | Añade una fila | Validación fallida → fila marcada "revisar" |
| **Preguntas frecuentes** con RAG | Mensaje de un cliente | Responde solo con los documentos del negocio | Contesta citando la fuente | Sin respuesta en los documentos → persona |
| **Resumir y registrar** en el CRM | Termina una llamada o un chat | Resume y extrae los siguientes pasos | Crea una nota o una tarea en el CRM | El equipo corrige la nota si hace falta |

Todos se construyen con lo que ya sabes (prompts, salidas estructuradas, RAG) más lo de este capítulo (un disparador y una acción en el
sistema del cliente). Empieza vendiendo uno solo, bien hecho, y conviértelo en tu demo.

---

## 10. Fiabilidad: que funcione cuando nadie mira

Una demo funciona una vez. Una automatización por la que alguien paga una mensualidad tiene que funcionar miles de veces, con APIs que
fallan, límites de uso y datos inesperados.

- **Reintentos con espera.** Ante un fallo temporal (un `429`, un `5xx`, un tiempo de espera agotado), reintenta esperando cada vez más:
  la **espera exponencial** duplica la pausa en cada intento, con un tope y un poco de aleatoriedad para que no reintenten todos a la vez.
  Pon un máximo de intentos. Y no reintentes lo que no se va a arreglar solo: un `400` o un `401` fallarán igual la décima vez.
- **Cola de mensajes fallidos** (*dead letter queue*). Lo que agota sus intentos no se tira ni se reintenta para siempre: se aparta en un
  estado `fallida` con el motivo, para revisarlo y relanzarlo a mano. Es la diferencia entre "se perdió un pedido" y "hay tres pendientes
  de revisar".
- **Registro de cada ejecución.** Una fila por ejecución: cuándo, qué la disparó, qué pasos se hicieron, el resultado, el error si lo
  hubo, los tokens y el costo. Sin datos personales innecesarios y sin secretos. Es lo que te permite responder "¿por qué el bot le dijo
  eso a este cliente?" y de donde salen las métricas que justifican tu mensualidad.
- **Alertas.** Que te avise el sistema antes que el cliente: un mensaje a tu propio chat cuando una ejecución falla definitivamente,
  cuando la tasa de errores sube o cuando un token de OAuth deja de funcionar.
- **Límites de gasto por cliente.** Un bucle, o un usuario que envía mil mensajes, puede gastar en una hora el presupuesto del mes.
  Combina un tope de mensajes por usuario y día, un tope de tokens por respuesta, un presupuesto diario o mensual por cliente a partir
  del cual el bot contesta con un mensaje fijo y te avisa, y el límite de gasto en el panel del proveedor.

---

## 11. Qué entregar al cliente

El alcance del capítulo anterior decía "documento breve de uso". En una automatización eso significa:

1. **Documento de flujo**: el diagrama disparador → pasos → acción, qué hace el sistema en cada caso y, sobre todo, **qué no hace** y
   cuándo pasa a una persona. Una página.
2. **Accesos**: la lista de cuentas, claves y permisos que usa la automatización, a nombre de quién están y cómo se revocan o se rotan.
   Las cuentas son del cliente; tú figuras como invitado. Los valores de los secretos no van en el documento.
3. **Manual corto**: cómo actualizar el contenido (los documentos, las preguntas frecuentes), cómo ver el registro de ejecuciones, qué
   hacer si deja de responder y a quién avisar.
4. **Costos mensuales** estimados de cada servicio y quién los paga.

Es poco trabajo y es lo que hace que el cliente perciba un producto terminado y no un script que solo tú entiendes.

---

## 12. Mini-práctica: un bot de Telegram con LLM detrás de un webhook

Vas a unir todo en un proyecto pequeño que además es una demo vendible. Es un proyecto personal: constrúyelo por partes y no pases a la
siguiente hasta que la anterior funcione.

1. Crea el bot con BotFather y guarda el token en `.env` (que debe estar en `.gitignore`).
2. Escribe en FastAPI un endpoint `POST` para el webhook que, por ahora, solo registre lo que llega y responda `200`.
3. Arranca un túnel, registra su URL como webhook con un token secreto y envíale un mensaje al bot. Mira el JSON real que llega.
4. Verifica el token secreto de la cabecera; rechaza con `401` lo que no lo traiga.
5. Deduplica por el identificador de la actualización, con una tabla en PostgreSQL.
6. Responde `200` de inmediato y procesa en segundo plano.
7. Guarda el historial por chat y pásale al LLM los últimos mensajes junto con unas instrucciones de sistema de un negocio inventado (una
   clínica, una tienda de repuestos).
8. Añade el paso a humano: si el usuario lo pide o el modelo no sabe responder, marca el chat, avisa a un chat tuyo y deja de responder
   en esa conversación.
9. Añade un límite de mensajes por chat y día, y un registro de cada ejecución con los tokens usados.
10. Despliégalo, registra como webhook la URL de producción y escribe el documento de flujo de una página.

Cuando funcione tendrás, en pequeño, todas las piezas de un proyecto de cliente. Pasarlo a WhatsApp cambia el proveedor y las reglas de
la sección 3; la arquitectura es la misma.

---

## Resumen del capítulo

| Concepto | Lo esencial |
|---|---|
| Anatomía | Disparador → pasos → acción; evento (webhook) mejor que consulta periódica cuando existe |
| Webhook | Un `POST` que te hace el otro sistema; verificar, encolar, responder `2xx`, procesar después |
| Firma | HMAC-SHA256 del cuerpo crudo con un secreto compartido; `hmac.compare_digest`; sin cabecera, se rechaza |
| Entregas | Al menos una vez y sin orden garantizado: deduplicar por id de evento, no fiarse del orden |
| Pruebas | Túnel a `localhost`, reenvío desde el panel, cuerpos guardados |
| Bot | Mensaje → estado e historial del chat → LLM → respuesta; escalar a humano y dejar de responder |
| WhatsApp | Alta con aprobación, plantillas, ventana de conversación y costo por uso: confirmar en la documentación |
| Estado | En la base de datos, por chat y por cliente; historial limitado; el flujo exacto, en código |
| OAuth 2.0 | Permiso limitado y revocable sin contraseña; código → canje en el backend → token de acceso y de refresco |
| Tokens | Alcances mínimos; refrescar antes del vencimiento; guardarlos en el backend, el de refresco cifrado |
| Secretos | Credenciales por cliente, en su cuenta, con mínimo privilegio y límite de gasto |
| Cron y colas | Tareas periódicas idempotentes y con zona horaria; la cola separa recibir de procesar |
| Sin código | Flujos lineales con conectores; modelo mixto: n8n llama a tu API de IA |
| Fiabilidad | Espera exponencial, cola de fallidos, registro de ejecuciones, alertas, topes de gasto |
| Entrega | Documento de flujo, accesos, manual corto y costos |

## Autoevaluación final

1. ¿Cuáles son las tres partes de una automatización? Identifícalas en "cuando llega una factura por correo, extraer sus datos y
   añadirlos a una hoja".
2. ¿Por qué un receptor de webhooks debe responder `2xx` antes de hacer el trabajo pesado?
3. ¿Por qué la firma se calcula sobre el cuerpo crudo y no sobre el JSON ya convertido en diccionario?
4. ¿Qué significa que la entrega sea "al menos una vez" y cómo te proteges?
5. Nombra tres situaciones en las que un bot debe pasar la conversación a una persona y qué debe ocurrir al hacerlo.
6. En OAuth, ¿para qué sirve el código de autorización si después hay que canjearlo por un token?
7. ¿Qué diferencia hay entre el token de acceso y el de refresco, y dónde guardas el segundo?
8. Un cliente quiere que cada formulario de su web cree un contacto en su CRM con un resumen hecho por IA. ¿Código, sin código o mixto?
9. ¿Qué es una cola de mensajes fallidos y qué problema evita?
10. ¿Por qué no debes escribir en una propuesta, de memoria, cuánto cuesta enviar mensajes por WhatsApp?

**Respuestas:** 1) Disparador (llega el correo con la factura), pasos (extraer y validar los datos) y acción (añadir la fila). 2) Porque
el emisor espera poco; si tardas, da la entrega por fallida y la reintenta, lo que duplica el trabajo. 3) Porque al volver a serializar
cambian los espacios o el orden de las claves y el HMAC ya no coincide con el que calculó el emisor. 4) Que un mismo evento puede llegar
más de una vez; te proteges guardando el id de cada evento procesado e ignorando los repetidos. 5) Por ejemplo: lo pide el usuario, el
modelo no encuentra la respuesta o tiene poca confianza, o el tema es delicado; al escalar, el bot deja de responder en ese chat, se
avisa al equipo con el contexto y se informa al usuario. 6) El código viaja por el navegador, donde puede quedar expuesto, pero solo no
sirve: se canjea desde el backend con el secreto de cliente, así que los tokens nunca pasan por el navegador. 7) El de acceso vive poco y
se envía en cada llamada a la API; el de refresco vive mucho y sirve para obtener nuevos tokens de acceso; se guarda cifrado en la base
de datos del backend. 8) Mixto suele ser lo más razonable: la plataforma sin código recibe el formulario y crea el contacto con sus
conectores, y llama a tu API para el resumen. 9) El lugar donde se apartan las tareas que agotaron sus reintentos, con el motivo del
fallo; evita tanto perderlas como reintentarlas sin fin. 10) Porque los precios y las reglas de la plataforma cambian; hay que
confirmarlos en la documentación oficial el día que presupuestas.
