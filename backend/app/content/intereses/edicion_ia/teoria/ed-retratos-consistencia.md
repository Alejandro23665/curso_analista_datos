# Consistencia de personajes, retratos y retoque profesional

Lograr que **la misma persona aparezca en múltiples planos, ángulos, prendas y escenarios** sin que el rostro mute en cada imagen es una de las habilidades más rentables en foto con IA. Sirve tanto para vender sesiones de retratos editoriales (*AI Headshots* para ejecutivos/consultores en Upwork) como para **crear tus propias portadas, miniaturas de YouTube y carruseles de marca personal** sin tener que montar luces ni cámara cada semana.

---

## 1. Tres niveles de consistencia (elige según el trabajo)

No siempre hace falta entrenar un modelo. Elegir el nivel adecuado te ahorra tiempo y dinero:

| Nivel | Técnica / Herramientas | Costo y tiempo | Cuándo usarlo |
|---|---|---|---|
| **Nivel 1: Referencia directa** | **Flux Kontext** / **PuLID** / **InstantID** (en Fal.ai) o Midjourney `--cref` | ~\$0.05 por imagen · 2 min | Miniaturas rápidas, storyboards, pruebas de concepto o 3–5 imágenes sueltas. |
| **Nivel 2: Entrenamiento Flux LoRA** | **Fal.ai Flux LoRA Fast Training** o Replicate (15–20 fotos) | ~\$2–\$3 una sola vez · 10–15 min en nube | **Tu propia marca personal** (lo entrenas una vez y lo usas todo el año) o packs pagos de 20–40 fotos para clientes. |
| **Nivel 3: Face Swap + Retoque híbrido** | FaceFusion / InsightFace (en nube/Colab) + Photopea/Photoshop | ~\$0.05 por foto · 5 min | Cuando necesitas copiar exactamente la pose, iluminación y ropa de una fotografía real base. |

> **Para tu portátil (12 GB RAM, Radeon integrada):** entrena y genera tus LoRAs de Flux en **Fal.ai** (~2 dólares el entrenamiento completo en 10 minutos, cero carga en tu PC) y haz el retoque final en **Photopea / Photoshop / Lightroom**.

---

## 2. Cómo curar un dataset ganador para entrenar un Flux LoRA

El 90 % de la calidad del LoRA depende de las fotos que subas, no de tocar hiperparámetros raros:

1. **Cantidad óptima:** entre **15 y 22 fotos** nítidas (a partir de 1024 px). Descarta cualquier foto borrosa, muy oscura o con filtro de belleza.
2. **Distribución de planos obligatoria:**
   - **40 % primeros planos** (rostro y hombros, ángulos variados: frente, 3/4 izquierda, 3/4 derecha).
   - **40 % planos medios** (de cintura para arriba, expresiones distintas: seria, sonriendo, hablando).
   - **20 % cuerpo entero** (para que el modelo aprenda proporción real de complexión y postura).
3. **Variedad máxima de contexto:** usa ropa distinta, fondos distintos e iluminación distinta (exterior, ventana, interior). Si las 15 fotos tienen la misma camisa y la misma pared blanca, el modelo hará *overfitting* y te pondrá esa camisa para siempre.
4. **Trigger word único y limpio:** usa una palabra inventada que no exista en el diccionario (p. ej. `ohwx_person` o `alejo_creator`) para que el modelo no la mezcle con conceptos previos.
5. **Escala del LoRA al generar (`lora_scale`):** empieza entre `0.85` y `1.0`. Si el rostro se ve rígido o repite demasiado una pose del dataset, baja a `0.75–0.85`.

---

## 3. Receta de retoque editorial: eliminar el "look de plástico"

El defecto clásico de los retratos con IA es la **piel demasiado lisa y simétrica**, tonos naranja-dorados artificiales y pupilas o dientes ligeramente raros. Sigue esta receta de 5 minutos en Photopea / Photoshop / Lightroom:

1. **Inspección al 200 % antes de tocar color:** revisa ojos (forma de pupilas y reflejos *catchlights*), dientes, dedos, gafas y texto en la ropa.
   - Si hay un fallo local (ej. un dedo extra o una oreja rara), **no regeneres toda la foto**: selecciona solo ese recuadro con el lazo y aplica *Inpainting / Generative Fill* local.
2. **Corregir el tinte naranja de la IA:** abre `Camera Raw Filter` (o `Hue/Saturation` en Photopea):
   - Baja la saturación del canal **Naranja** (`-8` a `-15`) y ajusta ligeramente el balance de blancos hacia neutro si la piel se ve "tostada" de más.
3. **Controlar brillos cerosos:** baja **Highlights** (`-15` a `-25`) para quitar el brillo de plástico en frente y pómulos.
4. **Devolver textura real de piel:**
   - Añade **Grain** fino en Camera Raw (`Amount: 10–18`, `Size: 20`, `Roughness: 45`) o una capa neutra 50 % gris en modo **Overlay** con `Noise 2 %` monocromático.
   - Para retratos premium, haz una pasada suave de upscaler fiel (baja creatividad `0.15–0.25`) que reintroduce porosidad real sin cambiar los rasgos.
5. **Toque de enfoque selectivo:** aplica un ligero enfoque (`Unsharp Mask` suave) solo sobre los ojos (con máscara de capa) para devolver vida a la mirada.

---

## 4. Ejemplos concretos: Upwork vs. tus propias redes

- **Proyecto en Upwork (Retratos ejecutivos / Marca personal):** un consultor o fundador necesita 20 fotos editoriales para su web, LinkedIn y charlas. Le envías una guía de 1 página explicando qué 18 fotos debe enviarte, entrenas su Flux LoRA privado en Fal.ai (\$2), generas 60 opciones en 3 ambientes (oficina luminosa, café, escenario), curas las 20 mejores y aplicas tu receta de retoque. Precio habitual: **\$150–\$350**.
- **Tus propias redes (Miniaturas de YouTube y portadas de Reels):** entrenas tu propio LoRA una sola vez. Cada semana generas en 3 minutos una foto tuya con la expresión exacta del tema (sorpresa, análisis, señalando un gráfico) e iluminación consistente con tu marca.

---

## 5. Privacidad, ética y errores frecuentes

- **Cláusula de privacidad obligatoria con clientes:** confirma siempre por escrito que borrarás tanto las fotos originales como el archivo LoRA entrenado al finalizar el proyecto (salvo que el cliente pague un *retainer* para generar más sesiones).
- **Nunca uses la cara de terceros sin permiso escrito.**
- **Errores típicos:** usar gafas de sol en el dataset, mezclar fotos de hace 8 años con actuales, o hacer *face swap* sin igualar la dirección de luz del cuerpo original.
