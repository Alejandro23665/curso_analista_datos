# Proyecto Integrador: Kit de Redes Propias + Portafolio Vendible

Este proyecto final reúne todo lo aprendido en **Edición de video y foto con IA** para que no te quedes solo con teoría: al terminarlo tendrás **activos reales terminados y publicables**, tanto para hacer crecer tus propias redes sociales como para empezar a vender servicios visuales a clientes desde el día siguiente.

Todo el proyecto está diseñado para ejecutarse con **tu equipo actual (12 GB RAM, gráfica integrada)** usando herramientas ligeras locales (**Photopea/Photoshop, Figma, CapCut o DaVinci con proxies, OBS y Python/FFmpeg**) y **menos de \$5–\$8 en créditos de nube** (Fal.ai / ElevenLabs).

Planifica entre **8 y 10 horas** divididas en **5 fases concretas**.

---

## Fase 0: define tu identidad visual y tu nicho comercial (1 h)

Antes de generar nada, toma dos decisiones estratégicas:
1. **Tu marca personal en redes:** define tu paleta de 3 colores (dominante, secundario, acento), tus 2 tipografías (títulos + cuerpo) y tu estilo visual base (ej. estética editorial limpia / escritorio minimalista / tonos cálidos + grafito).
2. **Tu nicho principal para vender (elige 1):**
   - E-commerce / Fotografía de producto
   - Videos Tech / Demos de software y *Launch Videos*
   - Anuncios *AI UGC* o *Repurposing* para creadores

**Entregable Fase 0:** Carpeta organizada (`01_brief` a `05_entregables`) y tu **Guía de Dirección de Arte de 1 página** (paleta hexadecimal, tipografías, 2 focales y plantilla de prompt).

---

## Fase 1: Kit visual de marca personal — Portadas y Carrusel (2 h)

Construye tus activos reutilizables para publicar cada semana sin empezar de cero:
1. **Plantilla maestra en Figma (o Canva):**
   - 1 plantilla de **miniatura/portada** (`16:9` y `9:16` respetando la zona central `4:5` del perfil de Instagram).
   - 1 plantilla de **carrusel educativo de 6 láminas** (`1080×1350`, márgenes de 90 px, jerarquía tipográfica limpia).
2. **Produce 1 carrusel completo listo para publicar** sobre un tema real de IA o ingeniería (ej. *"Cómo funciona un agente de IA por dentro"* o *"3 errores al usar fotos IA en tiendas online"*), integrando al menos 2 visuales coherentes generados con tu paleta bloqueada y validados con la **prueba del 10 %**.

**Entregable Fase 1:** Plantilla reutilizable + 1 carrusel completo de 6 láminas exportado en PNG/JPG listo para publicar.

---

## Fase 2: Pieza de portafolio de Fotografía Híbrida (2 h)

Demuestra dominio técnico real de capas, luz y fidelidad:
- **Opción A (E-commerce):** toma una foto real de un objeto con etiqueta legible (frasco, botella, libro o gadget), recórtalo en Photopea/Photoshop, genera **3 entornos distintos** en Fal.ai/Flux Fill respetando la perspectiva, pinta manualmente **sombra de contacto + sombra proyectada + light wrap**, iguala color y aplica 2–3 % de grano unificador.
- **Opción B (Real Estate):** toma una foto de habitación vacía, endereza verticales, aplica *Virtual Staging* respetando al 100 % ventanas/paredes y haz un *upscaling* fiel 2x.

**Entregable Fase 2:** 3 fotos finales en alta calidad + **1 comparativa Antes/Después** (imagen dividida o clip corto de 12 s con cortinilla).

---

## Fase 3: Dos videos editados de extremo a extremo (3 h)

Produce **dos piezas de video reales** aplicando montaje con ritmo, *J/L-cuts*, mezcla en 3 capas (`-14 LUFS`), color unificado y prueba en teléfono:

1. **Video 1 — Demo Tech / Contenido propio para tus redes (30–45 s, `9:16`):**
   - Gancho visual potente en los primeros `0–3 s` (plano I2V o cámara propia + titular en zona segura).
   - Grabación de pantalla limpia (interfaz al `135–150 %`, marco elegante con bordes redondeados, *zooms* suavizados a la acción clave y *speed ramp* en tiempos de espera).
   - Subtítulos revisados al 100 % y audio mezclado en 3 capas.
2. **Video 2 — Pieza comercial vendible (25–40 s, `9:16`):**
   - Elige entre un **pack AI UGC** (1 cuerpo + **2 hooks distintos** para demostrar variación A/B) o un **mini-comercial I2V** de 6 planos con *storyboard* previo y diseño sonoro (*ambiente + foley + música*).

**Entregable Fase 3:** 2 videos finales exportados (`1080×1920`, `30 fps`, `12–16 Mbps`) + 1 plantilla de edición guardada en CapCut o DaVinci para futuros Reels.

---

## Fase 4: Automatización Python/FFmpeg + Empaquetado comercial (1,5 h)

Usa tu perfil técnico para cerrar el círculo profesional:
1. **Mini-script en Python + FFmpeg:** toma tus videos finales y genera automáticamente:
   - Versión normalizada exactamente a `-14 LUFS`.
   - Versión con marca de agua `PREVIEW` para enviar borradores seguros a futuros clientes.
   - Nomenclatura limpia (`proyecto_pieza_formato_v1.mp4`).
2. **Showreel de 25–30 s + Oferta cerrada:** junta tus mejores 3 segundos de cada pieza en un *Showreel* ágil, redacta tus **2 paquetes de precio fijo** (con costos de créditos y margen calculados) y publica tu primer Reel *Behind the Scenes* mostrando tu flujo híbrido.

---

## Rúbrica de autoevaluación

| Criterio | Insuficiente | Sólido (listo para publicar y vender) | Sobresaliente |
|---|---|---|---|
| **Fidelidad visual (Foto)** | Etiqueta deformada, objeto "flotando" o piel plástica. | Producto/arquitectura 100 % fiel, sombras de contacto y proyectada coherentes, grano unificador. | Luz ambiental (*light wrap*) impecable + 3 variaciones que parecen de la misma sesión. |
| **Portadas y Carrusel** | Texto pequeño ilegible en móvil o más de 5 elementos compitiendo. | Regla de 3 elementos, pasa la prueba del 10 %, zonas seguras respetadas. | Sistema visual en Figma reutilizable en < 15 min por publicación. |
| **Ritmo y Demo de Video** | Planos largos estáticos (> 5 s), tiempos muertos o pantalla ilegible. | Cortes cada 2–3,5 s, *J/L-cuts*, *zooms* suaves en pantalla, cero artefactos evidentes. | Incluye variaciones modulares (2 hooks) y diseño sonoro (*foley*/ambiente) envolvente. |
| **Audio y Exportación** | Música tapa la voz, ruido de fondo o volumen muy bajo. | 3 capas claras (voz `-14 LUFS`, SFX, música `-22 dB`), probado en altavoz de teléfono. | Automatizado con script Python + FFmpeg (`loudnorm` + `PREVIEW`). |
| **Enfoque comercial** | Piezas sueltas sin contexto ni precios claros. | Comparativa Antes/Después, 2 paquetes con costos calculados y plantilla de propuesta. | Primer Reel *Breakdown* publicado en tus redes + Showreel de 30 s listo. |
