# Agentes de voz en tiempo real

Hablar por teléfono o por micrófono con un agente de IA es radicalmente distinto a escribirle por chat. En texto, una espera de 3 segundos es normal; en una conversación hablada, **más de 800–1.000 milisegundos de silencio se siente incómodo y robótico**, y el usuario empieza a decir *"¿Aló? ¿Me escuchas?"* justo cuando el agente arranca a hablar.

Construir agentes de voz naturales exige entender dos arquitecturas, controlar el presupuesto de latencia al milisegundo y manejar **interrupciones (*barge-in*)** y herramientas sin congelar la llamada.

---

## 1. Las dos arquitecturas de voz

### 1.1 Pipeline en cascada (STT → LLM → TTS)

```
Voz usuario ─► [VAD] ─► [STT: Deepgram/Whisper] ─► texto ─► [LLM rápido] ─► texto ─► [TTS: ElevenLabs/Cartesia] ─► Voz agente
```

Cada etapa funciona en **streaming**: apenas el LLM genera la primera frase, el TTS empieza a sintetizar audio sin esperar al párrafo completo.
- **Ventajas:** control total de cada pieza, fácil de auditar (tienes la transcripción exacta), excelente soporte de tool calling, costos predecibles y libertad para elegir cualquier LLM y cualquier voz.
- **Desventajas:** pierdes matices acústicos (tono de frustración, risas, suspiros) y la latencia total es la suma de los tres saltos (~700–1.200 ms bien optimizado).

### 1.2 Speech-to-Speech nativo (Modelos Realtime)

```
Voz usuario ◄── WebRTC / WebSocket ──► [Modelo Multimodal Realtime (OpenAI Realtime / Gemini Live)] ◄──► Tools
```

Un único modelo procesa audio directamente como entrada y genera audio directamente como salida.
- **Ventajas:** latencia bajísima (~300–500 ms), capta emoción, ritmo y entonación, y maneja interrupciones de forma muy natural.
- **Desventajas:** costo por minuto más alto, menos control determinista sobre cada palabra pronunciada y trazabilidad/evaluación más compleja (tienes que evaluar audio, no solo texto).

| Criterio | Cascada (STT → LLM → TTS) | Speech-to-Speech (Realtime) |
|---|---|---|
| **Latencia típica** | 700 – 1.200 ms (con streaming) | 300 – 500 ms |
| **Control de prompts y cumplimiento** | Muy alto | Moderado |
| **Naturalidad y emoción** | Buena | Excelente |
| **Costo por minuto** | Más bajo y flexible | Más alto |
| **Cuándo elegirla** | Soporte estricto, scripts regulados, integración compleja con herramientas | Conversaciones muy fluidas, atención telefónica natural, tutores de idiomas |

---

## 2. Presupuesto de latencia y transporte

Si quieres que una conversación suene fluida, tu objetivo de latencia *voice-to-voice* (desde que el usuario deja de hablar hasta que escucha la primera sílaba del agente) es **< 800 ms**:

- **Transporte:** usa **WebRTC** (o plataformas como **LiveKit** / **Pipecat**) para clientes en navegador o móvil, porque tolera pérdida de paquetes mucho mejor que TCP/WebSockets. Para telefonía tradicional (SIP / Twilio), el audio entra por WebSocket/SIP al servidor de voz.
- **VAD (*Voice Activity Detection*) y Turn-Taking:** detectar cuándo el usuario **terminó su idea** (y no solo hizo una pausa para respirar). Modelos ligeros como Silero VAD + detección semántica de fin de turno evitan cortar al usuario a mitad de frase.

---

## 3. Interrupciones (*Barge-in*) y herramientas sin silencio muerto

Dos detalles que separan una demo de un agente de voz real:

1. **Interrupciones (*Barge-in*):** si el usuario habla mientras el agente está respondiendo, el sistema debe **cortar el audio saliente inmediatamente** (< 150 ms), cancelar la generación en curso y truncar del historial lo que el agente *no alcanzó a pronunciar* (si no, el agente creerá que dijo algo que el usuario nunca escuchó).
2. **Tool calling sin silencio incómodo:** si el agente llama a `consultar_reserva()` y la API tarda 2,5 segundos, el silencio total hace creer al usuario que se cortó la llamada. Solución: emitir una frase breve de transición (*"Déjame revisar tu reserva un segundo..."*) mientras la herramienta se ejecuta en paralelo.

---

## 4. Cómo escribir prompts para voz

Un prompt de chat suena horrible leído en voz alta:
- **Prohibido Markdown, listas con viñetas largas, URLs o tablas** (el TTS las lee letra por letra).
- **Frases cortas y conversacionales:** 1 a 3 oraciones por turno. Si hay mucha información, dar lo esencial y preguntar si quiere el detalle.
- **Confirmar datos críticos en voz alta:** números de teléfono, fechas o montos (porque el STT puede confundir *"sesenta"* con *"setenta"*).
- **No usar modelos de razonamiento pesado** en la ruta crítica de voz: 6 segundos pensando rompen la llamada.

---

## 5. Errores frecuentes

| Error | Qué nota el usuario | Solución |
|---|---|---|
| Esperar a que el LLM termine toda la respuesta antes de llamar al TTS | 4–6 segundos de silencio en cada turno | Streaming frase por frase del LLM al TTS |
| No limpiar el historial tras un *barge-in* | El agente asume que dijo cosas que fueron cortadas | Registrar el texto realmente reproducido antes de la interrupción |
| Dejar Markdown o URLs en la respuesta | La voz lee *"asterisco asterisco h t t p s dos puntos..."* | Instruir formato 100% oral y sanitizar texto antes del TTS |
| Llamar a herramientas lentas en silencio | El usuario cuelga pensando que se cayó la línea | Frase de transición + ejecución asíncrona + timeout corto |
