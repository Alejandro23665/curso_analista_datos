# Real Estate, Virtual Staging, restauración y upscaling

El sector inmobiliario (*Real Estate*) es uno de los nichos más constantes y recurrentes en plataformas como Upwork: corredores, agencias y anfitriones de Airbnb publican propiedades nuevas **todas las semanas** y necesitan transformar habitaciones vacías o desordenadas en fotos luminosas y atractivas en menos de 24–48 horas.

Aquí la técnica es sencilla de dominar, pero exige **disciplina estricta con la integridad arquitectónica**: un error ético o estructural puede generar problemas legales a tu cliente.

---

## 1. Las 3 reglas legales y técnicas del Virtual Staging

El *Virtual Staging* consiste en amueblar digitalmente un espacio vacío para ayudar al comprador a visualizar la escala y el potencial del inmueble.

1. **Arquitectura 100 % intocable:** nunca elimines columnas, vigas, enchufes, radiadores, grietas estructurales ni cambies el tamaño de ventanas, puertas o suelos. Solo se añaden o retiran **muebles y decoración removible**.
2. **Vista exterior fiel:** nunca sustituyas la calle real que se ve por la ventana por una playa o un bosque inexistente.
3. **Transparencia obligatoria:** los portales inmobiliarios exigen que la foto lleve una marca discreta o leyenda indicando *"Virtually Staged"* / *"Amueblado virtual"*, y que se entregue junto a la foto original vacía.

---

## 2. Flujo paso a paso (sin GPU local)

### Paso 1 — Preparación geométrica y de color (Photopea / Lightroom)
Antes de tocar ninguna IA, arregla la fotografía base:
1. **Enderezar verticales (obligatorio en arquitectura):** en Lightroom (`Transform → Vertical / Guided`) o Photopea (`Edit → Transform → Perspective`), asegura que los marcos de puertas y esquinas de paredes queden **100 % verticales**. Las paredes inclinadas delatan fotos amateur al instante.
2. **Balance de blancos neutro:** elimina dominantes amarillas de bombillas viejas para que las paredes blancas se vean realmente blancas.
3. **Limpieza (*Decluttering*):** retira cajas, cables sueltos, basura temporal o pertenencias personales con *Inpainting / Generative Fill* sin tocar zócalos ni paredes.

### Paso 2 — Amueblado con control de estructura
Para que la IA respete paredes, ventanas y perspectiva exacta:
- **Vía profesional (Flux + ControlNet Depth / Canny en Fal.ai o plataformas dedicadas como Virtual Staging AI / Apply Design):** el mapa de profundidad (*Depth*) congela la geometría exacta de la sala mientras amuebla suelo y paredes.
- **Vía quirúrgica por zonas (Photoshop / Photopea Generative Fill):** seleccionas primero solo la zona del suelo donde irá la alfombra y el sofá, luego la mesa de centro, luego un cuadro en la pared. Tardas 5 minutos más, pero garantiza **cero cambios** en ventanas, suelos y techos.

### Paso 3 — Control de escala y *Day-to-Dusk* (fachadas)
- **Prueba de escala:** un sofá estándar mide ~85 cm de alto (respaldo) y ~210 cm de largo; compara su altura contra los enchufes (~30 cm del suelo) y las puertas (~205 cm). Si el sofá llega a la mitad de la puerta, está gigante y se ve falso.
- **Day-to-Dusk (de día a atardecer):** para fachadas exteriores, reemplazas el cielo gris por un cielo cálido de hora azul/atardecer, enciendes suavemente las luces interiores de las ventanas con un pincel cálido en modo **Screen / Color Dodge** (`20–35 %`) y enfrías ligeramente las sombras exteriores. Es uno de los extras mejor pagados en Real Estate.

---

## 3. Upscaling profesional: fiel vs. creativo

Ampliar imágenes pequeñas (de teléfonos antiguos, portales o clips) no es lo mismo en un retrato/propiedad que en un arte conceptual:

| Tipo de upscaling | Herramientas (nube o local) | Qué hace | Cuándo usarlo |
|---|---|---|---|
| **Upscaling fiel (baja creatividad)** | **Real-ESRGAN / SUPIR suave / Clarity Upscaler (creatividad 0.1–0.2)** en Fal.ai o Topaz Photo AI | Aumenta resolución 2x–4x, limpia compresión JPG y recupera nitidez **sin inventar objetos ni cambiar rostros**. | **Siempre** en Real Estate, producto e-commerce, restauración de fotos antiguas y retratos reales. |
| **Upscaling creativo (alta creatividad)** | Magnific / Clarity Upscaler (creatividad `0.4–0.65`) | Re-genera microtexturas nuevas (hojas, piedra, poros, telas) a alta resolución. | Fondos conceptuales, ilustraciones o fotogramas de storytelling donde los pequeños cambios enriquecen. |

> **Regla de resolución objetivo:** para portales web y redes basta `2048–2560 px` en el lado largo (`2x`); para impresión o banners 4K apunta a `3840 px`. Si necesitas ampliar más de `4x`, hazlo en dos pasadas suaves (`2x` → limpieza → `2x`) y revisa texto y líneas rectas al 100 %.

---

## 4. Ejemplos concretos: Upwork vs. tus redes sociales

- **Proyecto en Upwork (Agencia inmobiliaria):** un agente te envía 10 fotos de un apartamento vacío el martes y te pide entrega el miércoles. Cobras **\$180–\$300 por propiedad** (a \$18–\$30/foto), trabajas en lote (verticales → staging → upscaling 2x) y cierras un acuerdo semanal recurrente.
- **Tus propias redes (Reel viral Antes/Después):** los videos cortos de 12–15 segundos con una cortinilla deslizante mostrando una habitación vacía o una foto antigua rota transformándose paso a paso tienen altísima retención y sirven de imán directo para clientes.

---

## 5. Errores frecuentes

- **Alterar paredes o ventanas al generar con fuerza alta (*denoising*):** siempre verifica superponiendo la foto original al 50 % de opacidad para comprobar que ni una ventana ni un marco se movió.
- **Muebles fuera de escala o sin sombra de contacto:** aplica el mismo principio de sombra de contacto del capítulo de producto debajo de patas de mesas y sofás.
- **Sobresaturar el cielo en *Day-to-Dusk*:** un atardecer real mantiene luz suave y natural, no un cielo naranja fluorescente sobre una casa iluminada a pleno mediodía.
