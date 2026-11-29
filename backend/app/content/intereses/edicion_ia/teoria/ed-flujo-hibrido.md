# El flujo híbrido: por qué la IA sola no se vende

Existe una trampa muy común entre quienes empiezan a ofrecer servicios visuales con inteligencia artificial: creer que el cliente paga por el *prompt*. En la práctica, nadie contrata a un freelancer en Upwork —ni se detiene a ver un Reel en Instagram— solo porque una imagen o un video "fue hecho con IA". Los clientes pagan por **resultados comerciales sin fricción**: anuncios que convierten, fotos de producto con etiquetas 100 % legibles y videos con ritmo, sonido limpio y coherencia visual.

El **flujo híbrido** combina dos fuerzas: la velocidad generativa de la IA (**70 %** del trabajo pesado) y la precisión quirúrgica de la edición tradicional (**30 %** final en Photopea/Photoshop, CapCut o DaVinci Resolve). Ese 30 % es lo que elimina cualquier rastro de "generado por máquina" y justifica cobrar tarifas profesionales.

---

## 1. Qué hace bien la IA y dónde falla (mapa de decisiones)

Saber cuándo **no** insistir con un prompt te ahorra horas de frustración intentando arreglar con 40 re-generaciones algo que en un editor de capas o línea de tiempo toma 30 segundos.

| Etapa del proyecto | Dónde brilla la IA | Dónde gana la edición tradicional |
|---|---|---|
| **Ideación y concepto** | Moodboards, pruebas de iluminación y escenarios en minutos (Flux, Midjourney). | Selección curatorial y coherencia exacta con la identidad de marca. |
| **Generación base** | Fondos fotorrealistas, B-roll imposible de grabar, variaciones de vestuario (Kling, Runway, Veo). | Integración exacta de productos reales, logotipos vectoriales y tipografía oficial. |
| **Limpieza y detalle** | Borrado de objetos grandes y relleno contextual (*Inpainting / Generative Fill*). | Corrección de dedos, textos pequeños, bordes limpios, color exacto y textura natural de piel. |
| **Montaje y acabado** | Transcripción, subtítulos base, locución/clonación y limpieza de ruido (ElevenLabs, Whisper). | Ritmo de corte (*J-cuts / L-cuts*), mezcla de audio en 3 capas, color uniforme y exportación limpia. |

> **Regla práctica:** si ya probaste 3 variaciones de prompt y el modelo sigue deformando un texto, un logo o una esquina, **para de generar**. Exporta la mejor toma y corrige esa zona en 1 minuto con una capa o máscara en el editor.

---

## 2. Stack realista para tu equipo (12 GB RAM, gráfica integrada) y presupuesto inteligente

Un error habitual al empezar es pagar 5 suscripciones mensuales de \$25–\$30 (Midjourney + Runway + Kling + HeyGen + ElevenLabs = \$150+/mes) o intentar correr modelos pesados de 20 GB en un portátil sin GPU NVIDIA dedicada (CUDA).

Con **12 GB de RAM y gráfica integrada Radeon**, el stack profesional más inteligente separa **lo que corre fluido en local** de **lo que conviene ejecutar en la nube pagando por uso (centavos)**:

| Tarea | Herramienta ligera en tu PC | Alternativa / potencia en nube (pago por uso) |
|---|---|---|
| **Edición de imagen por capas** | **Photopea** (gratis en navegador, mismos atajos que Photoshop) o **Photoshop / Affinity Photo** | — |
| **Generación de imagen / LoRA / Inpainting** | No corras Flux local sin CUDA (tardaría minutos por foto). | **Fal.ai** o **Replicate** (~$0.02–$0.05 por imagen en Flux Pro/Dev/Fill; recargas $5 y practicas semanas). |
| **Generación de video (I2V)** | Nunca local sin GPU de 24 GB VRAM. | **Kling / Runway / Veo** vía web o API en **Fal.ai** (~$0.20–$0.50 por clip de 5 s). |
| **Edición de video (línea de tiempo)** | **CapCut Desktop** (muy fluido en 12 GB RAM, ideal para Reels/TikTok/UGC) o **DaVinci Resolve gratis usando Proxies** a 720p/Half. | — |
| **Audio y voz** | Limpieza básica + **FFmpeg** local (corre rapidísimo en CPU). | **ElevenLabs** (plan básico o API por caracteres) + bancos gratuitos de SFX (Pixabay/Freesound). |
| **Miniaturas y carruseles** | **Figma** (gratis) o **Canva** + capas exportadas desde Photopea. | — |

### Configuración clave en DaVinci Resolve para 12 GB de RAM (sin tirones)
Si editas en DaVinci Resolve en un portátil sin GPU dedicada potente:
1. Ve a **Playback → Timeline Proxy Resolution → Half (o Quarter)** mientras editas.
2. Haz clic derecho en los clips pesados (4K o H.265) → **Generate Proxy Media** (en formato DNxHR SQ o H.264 720p).
3. Desactiva temporalmente efectos pesados (como grano o *Deflicker*) mientras cortas, y actívalos solo justo antes de exportar.

---

## 3. Anatomía del flujo híbrido en 5 pasos (receta operativa)

Antes de abrir cualquier herramienta, organiza cada proyecto (tuyo o de cliente) con esta estructura de carpetas:

```text
proyecto_cliente_YYYYMMDD/
  01_brief/         # referencias, paleta, medidas exactas, guion
  02_crudos/        # fotos reales del producto, logos SVG/PNG, grabaciones de pantalla
  03_generados/     # fondos IA, clips I2V, audios de ElevenLabs
  04_proyecto/      # archivos .psd / proyecto CapCut o DaVinci
  05_entregables/   # exportaciones finales nombradas limpiamente + carpeta _preview
```

### Paso a paso
1. **Especificación técnica primero:** fija formato (`9:16` 1080×1920 para Reels/TikTok, `4:5` 1080×1350 para carruseles/feed, `16:9` 1920×1080 para YouTube), fps (`30 fps` redes, `24 fps` storytelling) y zonas seguras.
2. **Preproducción visual:** arma un mini-guion de 4–8 planos o 3 referencias de luz/paleta. Sin referencias, cada generación saldrá de un mundo distinto.
3. **Generación controlada (imagen → video):** genera y aprueba primero fotogramas estáticos; protege siempre productos/rostros reales con capas o referencias en lugar de pedir todo desde texto puro.
4. **Ensamblaje y acabado tradicional (el 30 % que se cobra):** integra logos y productos en Photopea/Photoshop, iguala exposición y balance de blancos, añade grano sutil unificador (2–5 %) y mezcla audio en 3 capas (`-14 LUFS`).
5. **Control de calidad (QC) obligatorio:**
   - Zoom al **100 %–200 %** en ojos, manos, bordes del producto y textos.
   - Reproducción obligatoria **en tu propio teléfono** (para comprobar que subtítulos no choquen con botones y la voz se entienda en altavoz móvil).

---

## 4. Ejemplos concretos: Upwork vs. tus propias redes

- **Proyecto en Upwork (E-commerce):** un dueño de tienda Shopify te pide 8 fotos lifestyle para un termo metálico. Recortas la foto real en Photopea/Photoshop, generas los 8 entornos con Flux Fill en Fal.ai (costo total < \$0.50), pintas sombras de contacto/proyectadas manualmente, unificas color y grano y entregas en 24–48 h.
- **Tus propias redes (Reel educativo de IA):** grabas 35 segundos de tu voz (o guion claro), capturas 10 segundos de pantalla mostrando un agente real, generas 3 clips de B-roll visualmente coherentes con Kling I2V, y montas en CapCut con cortes cada 2–3 s, subtítulos en zona segura y 3 capas de audio.

---

## 5. Errores frecuentes

- **Entregar el primer *output* crudo:** manos raras, letras rotas y piel plastificada destruyen la confianza del cliente al instante.
- **Pagar 5 suscripciones antes de tener clientes o hábito semanal:** empieza con APIs por uso (Fal.ai/Replicate) + Photopea + CapCut/FFmpeg.
- **No probar el archivo en móvil:** el 85 % del consumo en redes y Meta Ads ocurre en pantallas pequeñas y altavoces de teléfono.
- **Ignorar licencias y transparencia:** declara siempre cuando uses flujos asistidos por IA con clientes y usa música/tipografías con licencia comercial.
