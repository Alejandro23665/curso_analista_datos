# Postproducción profesional: montaje, audio, color y limpieza de artefactos

La postproducción es el verdadero diferenciador entre un "operador de prompts" y un **editor visual profesional**. Dos personas pueden usar exactamente los mismos clips generados en Kling o Runway: la pieza que pasa por montaje con ritmo, mezcla de audio en 3 capas, igualación de color y limpieza de artefactos se percibe inmediatamente como trabajo de agencia —y se cobra como tal.

Aquí tienes las **recetas exactas** aplicables tanto en **CapCut Desktop** (rápido y ligero en 12 GB de RAM) como en **DaVinci Resolve** (estándar profesional, usando *proxies* a `Half` para trabajar fluido).

---

## 1. Montaje y ritmo: editar para retener

Un video con IA suele perder ritmo porque el editor deja cada clip entero de 5 segundos aunque el movimiento ya no aporte nada nuevo.

### Técnicas esenciales de corte
- **Corte en movimiento (*Cut on Action*):** corta justo en el pico de un movimiento (al girar una cabeza, apoyar una taza o hacer clic), no cuando el plano ya se quedó quieto.
- **J-cuts y L-cuts (suavizan los saltos entre clips IA):**
  - **J-cut:** el audio del plano B entra `0.3–0.5 s` **antes** de que cambie la imagen.
  - **L-cut:** el audio del plano A sigue sonando `0.3–0.5 s` sobre el inicio de la imagen del plano B.
  - *Cómo hacerlo:* desvincula audio y video (`Ctrl+Shift+L` en CapCut / `Ctrl+Alt+L` en DaVinci) y desplaza solo el borde del audio unos fotogramas.
- **Ritmo según formato:** en Reels/TikTok/anuncios cambia el estímulo visual cada **2–3,5 segundos** (nuevo plano, inserto de pantalla, gráfico o *zoom-in* suave `100 % → 108 %`). En storytelling cinematográfico deja respirar planos clave de 4–6 s solo si la imagen y el sonido lo sostienen.

---

## 2. Audio profesional: el 50 % de la percepción de calidad

La audiencia perdona una imagen ligeramente imperfecta, pero **abandona en 2 segundos ante un audio malo**. Trabaja siempre con **3 pistas separadas**:

| Pista | Función | Nivel objetivo exacto |
|---|---|---|
| **1. Voz / Diálogo** | Protagonista absoluta (real o ElevenLabs). | Picos entre `-6 dB` y `-3 dB`; volumen integrado del video en **`-14 LUFS`**. |
| **2. SFX y Ambiente** | Da peso físico a clips IA mudos (*whoosh* sutil en cortes, teclas, ambiente suave). | Entre **`-18 dB` y `-12 dB`** (que se sienta, nunca que asuste). |
| **3. Música de fondo** | Energía y emoción sin tapar palabras. | Entre **`-24 dB` y `-18 dB`** debajo de la voz (bájala aún más si tiene frecuencias medias fuertes). |

### Receta exacta de cadena de voz (en DaVinci Fairlight o CapCut)
1. **Reducción de ruido suave** (si es voz grabada en cuarto): `Voice Isolation` al 25–40 % (nunca al 100 % porque suena metálica).
2. **Filtro Paso Alto (*High-Pass Filter*):** corta todo por debajo de **`80 Hz`** para eliminar retumbes de escritorio o ventilador.
3. **Presencia ligera (EQ):** sube suavemente `+1.5` a `+2 dB` alrededor de `3–4 kHz` (claridad de consonantes) y recorta `-2 dB` en `250–350 Hz` si suena "encajonada".
4. **Compresión suave:** ratio `3:1`, umbral alrededor de `-18 dB` para nivelar palabras suaves y fuertes.
5. **Limitador final:** techo en **`-1.0 dBTP`** para garantizar cero distorsión (*clipping*) en altavoces de teléfono.

---

## 3. Corrección de color y unificación visual (receta en 3 pasos)

Cuando mezclas clips de Kling, Runway, B-roll real y grabaciones de pantalla, cada plano viene con distinto contraste y temperatura de color. Así los unificas en 5 minutos:

1. **Igualación primaria (clip por clip):** antes de poner ningún filtro creativo, ajusta en cada clip **Exposición**, **Contraste** y **Temperatura (Balance de blancos)** hasta que los negros y los tonos de piel coincidan de un plano al siguiente.
2. **Capa de ajuste global (*Adjustment Clip / Layer*):** coloca una capa encima de toda la línea de tiempo con un **LUT o perfil de color sutil al `20–35 %`** (nunca al 100 %, que aplasta sombras y vuelve la piel naranja).
3. **Grano de película unificador:** añade **Film Grain 35mm suave (`3–8 %`)** sobre toda la secuencia. Este truco profesional oculta diferencias de compresión entre motores de IA y elimina el aspecto "digital plástico".

---

## 4. Limpieza de artefactos típicos de video IA

| Artefacto frecuente | Solución práctica y rápida |
|---|---|
| **Deformación (*morphing*) al final del clip** | Recorta el clip antes del segundo 3,5 y cambia de plano; nunca fuerces el último segundo. |
| **Parpadeo (*flickering*) de luz o textura** | Aplica *Deflicker* en DaVinci o haz un *speed ramp* leve/recorte al tramo estable. |
| **Logo o texto tembloroso sobre un objeto** | Usa *Planar Tracking* (DaVinci Fusion / CapCut Tracking) para anclar el logo PNG/SVG limpio encima. |
| **Compresión blanda al subir a Instagram/TikTok** | Exporta en **`1080×1920`, `30 fps`, H.264, `12–16 Mbps`** (evita subir archivos mal comprimidos de 2 Mbps o 4K pesados que las redes re-comprimen agresivamente). |

---

## 5. Ejemplos concretos: Upwork vs. tus redes sociales

- **Proyecto en Upwork (Rescate de video IA):** clientes que ya generaron clips en Kling/Runway pero "no logran que parezca un comercial real". En 2–3 horas igualas color, limpias cortes con *J/L-cuts*, armas mezcla en 3 capas y entregas máster en `-14 LUFS`.
- **Tus propias redes (Plantilla maestra reutilizable):** guarda un proyecto plantilla en CapCut o DaVinci con tu cadena de voz ya configurada, tu capa de ajuste de color, tu estilo de subtítulos y tus 5 SFX favoritos. Así editas cada Reel en **35–45 minutos** en vez de 3 horas.

---

## 6. Errores frecuentes

- **No revisar el export en el altavoz del teléfono:** es donde lo verá el 85 % de tu audiencia.
- **Abusar de transiciones 3D llamativas:** un corte limpio (*hard cut*) acompañado de un *J-cut* o SFX sutil siempre se ve más profesional.
- **Olvidar normalizar a `-14 LUFS`:** si tu video suena mucho más bajo que el resto del feed, la gente pasa al siguiente antes de subir el volumen.
