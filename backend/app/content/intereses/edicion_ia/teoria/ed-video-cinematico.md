# Image-to-Video y storytelling cinematográfico con IA

Intentar crear un video de marca o un corto narrativo escribiendo solo texto (*Text-to-Video*) es quemar créditos al azar: cada generación cambia el vestuario, la cara, la luz y la arquitectura. El estándar profesional es **Image-to-Video (I2V) Keyframe-First**: primero diseñas y apruebas **fotogramas clave (*keyframes*)** impecables en Flux/Midjourney + Photopea/Photoshop, y solo después los animas con movimiento controlado.

---

## 1. Por qué *Keyframe-First* (Image-to-Video) es el estándar profesional

1. **Control total de marca y producto:** en imagen fija puedes pegar el envase real, el rostro de tu LoRA o el diseño exacto de tu interfaz antes de gastar un solo crédito de video.
2. **Aprobación barata con clientes:** envías el *storyboard* de 6–8 imágenes estáticas (\$0.30 en créditos) para que el cliente apruebe estilo y planos; solo animas cuando dio el visto bueno.
3. **Coherencia entre planos:** al generar los 8 keyframes con la misma paleta y referencia de estilo, todos los clips resultantes parecen de la misma filmación.
4. **Transiciones exactas (*First & Last Frame*):** modelos como **Kling**, **Runway** y **Luma** permiten fijar el fotograma inicial **y** el fotograma final, logrando transiciones imposibles (p. ej. de un plano general de escritorio a un macro del producto sin cortes).

---

## 2. Comparativa práctica de motores I2V (todos usables en nube / Fal.ai)

| Motor | Punto fuerte principal | Cuándo elegirlo |
|---|---|---|
| **Kling AI** | Física corporal y de líquidos muy creíble, buen *First/Last Frame*, excelente relación calidad/precio. | Personas, productos en movimiento, B-roll editorial y anuncios cortos. |
| **Runway (Gen-3 / Gen-4)** | Control preciso de cámara (*Camera Control*), *Motion Brush* (pintas qué zona se mueve y cuál queda quieta) y referencias de escena. | Comerciales de marca donde el producto debe permanecer 100 % estable. |
| **Google Veo** | Coherencia cinematográfica, luz natural y generación de audio ambiente nativo. | Storytelling narrativo, planos complejos y conceptos publicitarios premium. |
| **Luma Dream Machine** | Transiciones rápidas y fluidas entre dos keyframes. | Transiciones creativas para Reels, intros visuales y *motion* dinámico. |

---

## 3. Cómo escribir prompts de movimiento sin romper la imagen

El error número uno en I2V es **volver a describir toda la imagen** en el prompt de video. El modelo **ya ve** el fotograma inicial; tu prompt solo debe indicar **qué se mueve, cómo se mueve la cámara y qué se queda quieto**:

```text
[1. Movimiento de cámara único] + [2. Una acción física simple] + [3. Estabilidad del resto]
```

### Comparativa real
- **Prompt malo (provoca *morphing*):** *"Camera orbits 360 degrees fast while the founder stands up, walks to the whiteboard, draws a diagram and smiles at the camera, cyberpunk lighting 8K."* → En 5 segundos el modelo derrite caras y manos.
- **Prompt profesional:** *"Slow subtle dolly-in. The founder looks toward the laptop screen and types gently while warm desk lamp light stays steady. Background remains softly out of focus, no sudden camera jumps."*

### Regla de los 3 segundos útiles
Genera clips de **5 segundos**, pero planifica tu montaje para aprovechar únicamente los **2 a 3,5 segundos más limpios** de cada toma. Casi todos los modelos I2V empiezan a deformar detalles finos (dedos, textos, bordes) a partir del segundo 3,8–4,5: **corta siempre antes de que el artefacto aparezca**.

---

## 4. Pipeline completo de storytelling en 5 pasos

1. **Shot List de 6–10 planos:** escribe una tabla simple con número de plano, tipo de toma (`wide` → `medium` → `close-up`), acción de 3 s y frase de narración asociada.
2. **Keyframes limpios:** genera los 6–10 fotogramas con la misma paleta y limpia cualquier defecto en Photopea/Photoshop **antes** de animar (un dedo raro en la imagen se multiplica en movimiento).
3. **Animación I2V controlada:** un solo movimiento de cámara por plano; si necesitas dos acciones seguidas, divídelas en dos planos distintos.
4. **Conformado de FPS y montaje:** al mezclar clips de distintos motores (24 fps y 30 fps), fija una única tasa de proyecto (`30 fps` para Reels/TikTok, `24 fps` para look cine) y edita recortando siempre en movimiento (*cut on action*).
5. **Narrativa sonora (obligatoria):** un clip de video IA mudo parece un GIF. Añade una cama de **ambiente** (lluvia, oficina, cafetería suave), **foley** sincronizado (teclas, vapor, pasos, *whoosh* en corte) y música acorde al ritmo.

---

## 5. Ejemplos concretos: Upwork vs. tus redes sociales

- **Proyecto en Upwork (Comercial conceptual / *Spec Ad*):** una marca de café o tecnología quiere un video de lanzamiento de 20–30 s. Diseñas 8 keyframes con el producto real integrado en Photoshop, animas con movimientos lentos en Kling/Runway y montas con diseño sonoro en DaVinci/CapCut.
- **Tus propias redes (Reel de storytelling tech/IA):** abres un Reel educativo con 3 planos cinematográficos I2V (9 segundos totales) ilustrando el concepto o historia, y luego pasas a tu explicación o demo de pantalla. Ese arranque visual eleva drásticamente la retención en los primeros 5 segundos.

---

## 6. Errores frecuentes

- **Animar una imagen con errores previos:** corrige siempre en Photopea/Photoshop antes de generar video.
- **Abusar de la cámara lenta en todos los planos:** alterna planos pausados con cortes ágiles y detalles de 1,5–2 s.
- **Romper la dirección del movimiento:** si el plano 1 hace *pan* hacia la derecha y el plano 2 bruscamente hacia la izquierda sin motivo, el corte se siente brusco.
- **Olvidar el sonido ambiente:** el diseño sonoro aporta al menos la mitad de la sensación física de realidad.
