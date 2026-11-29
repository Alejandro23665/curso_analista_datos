# Anuncios cortos y AI UGC para TikTok, Reels y Meta

El formato **UGC** (*User Generated Content*) domina la publicidad en TikTok, Instagram Reels y Meta Ads porque no parece un comercial corporativo: parece una persona real recomendando una solución desde su casa o escritorio. Con **AI UGC**, una marca —o tú mismo para tus proyectos— puede producir y testear 6–10 variaciones de gancho (*hook*) en 48 horas sin esperar envíos físicos ni rodajes largos.

El público detecta en medio segundo un avatar rígido hablando en plano fijo durante 30 segundos. Lo que hace que un anuncio AI UGC retenga y convierta son tres cosas: **guion conversacional real, voz con ritmo humano y montaje dinámico con B-roll cada 2–4 segundos**.

---

## 1. Arquitectura de un anuncio corto que convierte (25–40 s)

Todo creativo de rendimiento (*performance creative*) en `9:16` sigue 4 bloques claros:

| Bloque | Tiempo | Objetivo | Qué ocurre en pantalla y audio |
|---|---|---|---|
| **1. Hook (Gancho)** | `0–3 s` | Frenar el *scroll*. | Frase contraintuitiva o dolor concreto + corte rápido + texto grande (3–6 palabras) en zona segura superior + efecto sonoro suave (*pop/whoosh*). |
| **2. Problema / Agitación** | `3–10 s` | Identificación inmediata. | B-roll dinámico del problema real (clip grabado, pantalla real o generado en Kling I2V) mientras la voz continúa sin pausas muertas. |
| **3. Solución + Prueba** | `10–25 s` | Demostrar que funciona. | Demostración real de la app/producto, captura de resultados o Antes/Después; **nunca** solo un avatar hablando. |
| **4. CTA (Llamado a la acción)** | `25–35 s` | Indicar el paso siguiente. | Indicación concreta y simple (*"Toca el botón de abajo"*, *"Comenta GUÍA"*). |

> **El secreto comercial para vender packs en Upwork:** las agencias de pauta no compran "un video perfecto"; compran **packs modulares para test A/B** (por ejemplo: **3 hooks distintos × 1 cuerpo ganador = 3 creativos**, o **2 guiones × 3 hooks = 6 creativos**). Producir los 2 hooks extra te toma 15 minutos, pero multiplica el valor percibido del paquete.

---

## 2. Receta paso a paso de producción AI UGC

### Paso 1 — Guion hablado (70–95 palabras para 30–35 s)
- Escribe en voz alta. Si te quedas sin aire leyendo una frase, córtala en dos.
- Regla de ritmo: **140–160 palabras por minuto** (~2,5 palabras/segundo).
- **Mal (lenguaje de folleto):** *"Descubre nuestra innovadora plataforma líder impulsada por inteligencia artificial que optimiza tu productividad."*
- **Bien (lenguaje UGC):** *"Perdía dos horas cada lunes respondiendo los mismos 30 mensajes de clientes... hasta que conecté esto en diez minutos."*

### Paso 2 — Voz natural en ElevenLabs (parámetros exactos)
No generes todo el guion en un solo bloque plano:
1. Divide el guion en **3–4 tomas cortas** (el Hook separado del cuerpo para darle más energía).
2. Ajusta **Stability** alrededor de `0.40–0.55` (muy alto suena robótico/monótono; muy bajo cambia de timbre) y **Similarity Boost** en `0.75–0.85`.
3. Usa puntuación real (`...`, guiones, signos de exclamación) para forzar pausas respiratorias naturales.

### Paso 3 — Presentador / Avatar (solo 25–40 % del tiempo en pantalla)
- Opciones principales: **HeyGen**, **Arcads** o **Kling Lip-Sync** (disponible también por uso en Fal.ai).
- **Claves de realismo:** elige planos estilo *selfie* o cámara ligeramente descentrada en un entorno cotidiano (escritorio, cocina, coche con luz natural). Huye de fondos de estudio blanco brillante que gritan "avatar de plantilla".
- **Alternativa sin avatar (a menudo convierte mejor):** usa tu propia voz grabada (o ElevenLabs) + 100 % B-roll real + capturas de pantalla ágiles.

### Paso 4 — Montaje en CapCut Desktop (receta de 15 minutos)
1. **Corte agresivo de silencios:** elimina cada respiro largo o silencio > `0.25 s` en la pista de voz (*jump cuts* limpios).
2. **Regla de los 3 segundos:** coloca al avatar en los segundos `0–3` y `25–30`, y cubre el cuerpo (`3–25 s`) alternando clips de B-roll, demostración de pantalla y un *zoom-in* sutil (`100 % → 108 %`) cada vez que cambia una idea.
3. **Subtítulos dinámicos limpios:** bloques cortos de **2 a 4 palabras**, fuente sans-serif gruesa con contorno o sombra sutil, ubicados en el **tercio medio-bajo seguro** (por encima del 25 % inferior para que TikTok/Reels no los tape).
4. **Audio en 3 capas:** voz protagonista (`-6` a `-3 dB`), SFX muy sutiles en cambios de bloque (`-16 dB`) y música de fondo constante entre `-24` y `-20 dB`.

---

## 3. Ejemplos concretos: Upwork vs. tus propias redes

- **Proyecto en Upwork (Agencia de e-commerce / SaaS):** entregas un pack de **6 variaciones** (2 guiones × 3 hooks) en `1080×1920`, nombradas limpiamente (`marca_hookA_body1_9x16.mp4`), con subtítulos revisados a mano y versión sin subtítulos por si el cliente pauta en otro idioma.
- **Tus propias redes (Reels y TikTok de IA/negocios):** aplicas exactamente la misma estructura **Hook (0–3 s) → Problema → Demostración real en pantalla → CTA** para divulgar tus proyectos de IA y captar leads sin sonar a comercial.

---

## 4. Errores frecuentes

- **Dejar al avatar fijo 30 segundos:** desploma la retención después del segundo 4 y delata el formato sintético.
- **Subtítulos automáticos sin corregir:** un error ortográfico en un término técnico o nombre de marca rompe la credibilidad en segundos.
- **Música compitiendo con la voz:** prueba siempre el export en el altavoz de tu teléfono antes de publicar o entregar.
- **Olvidar el espacio seguro inferior:** la descripción y los botones de TikTok/Reels tapan el 25 % inferior y el borde derecho.
