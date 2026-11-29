# Lenguaje visual, iluminación, composición y dirección de arte

La diferencia entre una pieza que parece "un experimento con IA" y una que parece dirigida por una agencia creativa rara vez está en el modelo elegido. Está en el **lenguaje visual**. Cuando pides "una foto bonita de un café" o "un programador futurista", el modelo rellena los vacíos con su promedio más genérico: luces artificiales azul/morado, encuadres centrados aburridos y piel cerosa.

Cuando piensas como director de arte, traduces decisiones reales de fotografía y cine —plano, óptica, luz, paleta y espacio negativo— a instrucciones concretas que puedes repetir en toda una campaña o en todo tu perfil de redes.

---

## 1. Vocabulario de cámara y planos que la IA entiende

Los modelos de imagen y video fueron entrenados con millones de fotografías y fotogramas etiquetados con términos reales de cine y fotografía. Usar ese vocabulario te da control directo y repetible:

| Dimensión | Términos exactos en inglés (los que mejor entiende el modelo) | Efecto visual y cuándo usarlo |
|---|---|---|
| **Tipo de plano** | `extreme close-up`, `medium close-up`, `medium shot`, `wide establishing shot`, `overhead flat lay` | El *close-up* vende textura (cosmética, comida, teclados); el plano medio funciona para retratos y portadas; el *flat lay* ordena escritorios y objetos. |
| **Ángulo** | `eye-level`, `subtle low-angle`, `high-angle 45 degrees`, `top-down` | `eye-level` genera cercanía; `subtle low-angle` da autoridad a un producto o fundador; `45 degrees` es el estándar para producto sobre mesa. |
| **Óptica (lente)** | `24mm wide angle`, `35mm documentary`, `50mm natural`, `85mm f/1.8 portrait`, `100mm macro` | `85mm f/1.8` estiliza rostros y separa el fondo con *bokeh* natural; `35mm` da estética YouTube/documental; `24mm` amplía espacios en interiores. |
| **Profundidad** | `shallow depth of field`, `creamy bokeh`, `deep focus` | Usa `shallow depth of field` para aislar producto/sujeto; `deep focus` para arquitectura o pantallas donde todo debe leerse. |

---

## 2. Iluminación: el 80 % del fotorrealismo

El ojo humano detecta una imagen falsa casi siempre por la **luz**: sombras imposibles, falta de volumen o brillos artificiales. En cada prompt define siempre **fuente + calidad + dirección**:

- **Luz suave (*soft diffused window light*, *overcast daylight*, *large softbox*):** sombras con bordes suaves. Favorece retratos, cosmética, tecnología minimalista y contenido educativo limpio.
- **Luz dura (*hard direct sunlight*, *crisp afternoon shadows*):** sombras con bordes bien definidos y alto contraste. Ideal para bebidas, verano, moda urbana y producto sobre piedra.
- **Esquemas clásicos que los modelos dominan:**
  - `Rembrandt lighting`: luz lateral a 45° que crea un triángulo de luz en la mejilla opuesta (retratos con carácter).
  - `subtle rim light` (contraluz): perfila el borde del sujeto para separarlo de un fondo oscuro.
  - `practical lighting`: luz motivada por un objeto visible en escena (una lámpara cálida de escritorio, la pantalla de un portátil, un neón suave).
- **Temperatura y contraste de color:** combinar luz principal cálida (`warm tungsten key light`) con sombras frías sutiles (`cool slate ambient fill`) genera profundidad cinematográfica instantánea sin caer en el cliché neón rosa/azul de la IA amateur.

---

## 3. Composición, espacio negativo y zonas seguras (*Safe Zones*)

En publicidad y redes sociales una imagen nunca vive sola: convive con **titulares, subtítulos, botones de *like*, descripciones y CTAs**.

```text
┌───────────────────────────┐  ← 0 %
│   ZONA OCUPADA (15 %)     │  (barra superior / hora / título app)
├───────────────────────────┤  ← 15 %
│  ESPACIO NEGATIVO LIMPIO  │  ← Ideal para tu titular de gancho
│  (poco detalle, contraste)│
├───────────────────────────┤
│   SUJETO / ACCIÓN REAL    │  ← Tercio central o lateral (regla de tercios)
│   (nítido, bien iluminado)│
├───────────────────────────┤  ← 75 %
│   ZONA OCUPADA (25 %)     │  (caption, audio, botones a la derecha)
└───────────────────────────┘  ← 100 %
```

Reglas de oro de composición:
1. **Regla de los tercios:** desplaza al sujeto a un tercio lateral para dejar aire visual limpio donde colocar texto o gráficos.
2. **Profundidad por capas (*foreground / midground / background*):** colocar un elemento ligeramente desenfocado en primer plano (`soft out-of-focus foreground element`) hace que la imagen parezca grabada con cámara real y no plana.
3. **Reserva el espacio desde el prompt:** añade explícitamente `clean negative space on the upper third for typography` o `uncluttered background on the left side`.

---

## 4. Prompt amateur vs. Prompt con dirección de arte (comparativa real)

Olvida las palabras basura (*"8K, 16K, hyperrealistic, masterpiece, unreal engine, trending on artstation"*): en modelos modernos como Flux o Midjourney v6/v7 producen **piel cerosa, brillo plástico y aspecto artificial**.

Usa siempre esta estructura de 5 bloques:
```text
[1. Sujeto + acción] + [2. Entorno + utilería] + [3. Encuadre + lente] + [4. Luz + atmósfera] + [5. Paleta + textura real]
```

### Comparativa 1 — Foto comercial (Upwork)
- **Prompt amateur (malo):** *"Beautiful luxury serum bottle on stone, hyperrealistic, 8K, masterpiece, studio lighting, trending"* → Produce un frasco genérico con brillo de plástico 3D y fondo saturado.
- **Prompt dirigido (bueno):** *"Frosted amber glass serum bottle resting on raw travertine stone beside subtle water ripples, 85mm macro lens, shallow depth of field, warm morning window light from the left casting soft diagonal shadows, minimalist beige and sage palette, editorial commercial photography, natural film grain, clean negative space on the top third for typography."*

### Comparativa 2 — Portada para tus redes tech / IA
- **Prompt amateur (malo):** *"Cyberpunk AI robot coding on holographic screen, neon blue purple, futuristic 8K"* → Parece el mismo perfil genérico de IA que el usuario desliza sin mirar.
- **Prompt dirigido (bueno):** *"Software engineer at a minimalist dark walnut desk with an open laptop and a warm brass desk lamp, medium shot at eye level, 35mm documentary lens, soft warm key light from the lamp and subtle cool slate shadows in background, natural skin texture, shallow depth of field, clean dark uncluttered space on the upper third for bold white title."*

---

## 5. Coherencia visual en serie (tu "biblia de marca" en 1 página)

Un solo fotograma bonito lo logra cualquiera. Lo profesional es que **10 imágenes o 10 Reels parezcan salidos de la misma sesión**:

1. **Bloquea una paleta de 3 colores:** 1 dominante (60 % del encuadre, ej. grafito o crema), 1 secundario (30 %, ej. madera cálida o azul pizarra) y 1 acento (10 %, ej. ámbar o verde menta).
2. **Fija 2 ópticas y 1 esquema de luz** para toda tu marca o campaña (p. ej. siempre `35mm` + luz cálida lateral + sombras frías).
3. **Ancla el estilo con referencias:** usa `--sref` en Midjourney, **IP-Adapter / Flux Redux** en Fal.ai/ComfyUI, o reutiliza el mismo bloque `[4. Luz] + [5. Paleta]` como prefijo fijo en todas tus generaciones.
4. **Unifica al final en postproducción:** aplica exactamente el mismo perfil de color y 2–3 % de grano fino sobre toda la serie.

---

## 6. Errores frecuentes

- **Rellenar el prompt con *buzzwords*:** `"16K hyperrealistic"` empuja al modelo hacia el acabado de render 3D artificial.
- **Mezclar estilos en la misma serie:** pasar de foto editorial 35mm en la lámina 1 a ilustración 3D brillante en la lámina 2 rompe la percepción de marca.
- **No prever el contraste del texto:** si el fondo donde va tu titular mezcla blancos y negros, el texto será ilegible sin ensuciarlo con cajas pesadas.
- **Saturación excesiva:** bajar ligeramente la saturación (`-5` a `-10`) y controlar altas luces en Photopea/Lightroom devuelve realismo inmediato.
