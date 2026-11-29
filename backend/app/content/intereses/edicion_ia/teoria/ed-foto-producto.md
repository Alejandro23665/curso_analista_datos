# Fotografía de producto y E-commerce con IA

La fotografía de producto es uno de los servicios con demanda más estable en Upwork, agencias y tiendas de Shopify, Amazon o Mercado Libre. Las marcas necesitan constantemente fotos *lifestyle*, banners de temporada y creativos para anuncios, pero montar un estudio físico cada mes cuesta miles de dólares.

La regla número uno es innegociable: **nunca dejes que la IA invente ni re-dibuje el producto real**. Tu trabajo consiste en proteger el **100 % de la geometría, color y etiqueta original** en una capa intacta mientras la IA construye el entorno, y luego integrar sombras y luz manualmente para que parezca fotografiado en el lugar.

---

## 1. Receta paso a paso en Photopea / Photoshop + IA (el método de 5 capas)

Este flujo funciona idéntico en **Photopea** (gratis en navegador, sin exigir tu PC) y en **Adobe Photoshop**:

### Paso 1 — Foto base limpia y ángulo correcto
- Parte de una foto nítida del producto real con luz difusa uniforme (sin sombras duras ni reflejos quemados).
- **Regla de perspectiva:** observa si la cámara estaba a nivel del objeto (`eye-level`) o ligeramente arriba (`high-angle 30°`). El fondo que generes **debe coincidir con ese mismo ángulo**, o el producto parecerá pegado encima.

### Paso 2 — Recorte no destructivo (Capa del producto)
1. Crea un lienzo con la medida final: `1080×1350` (`4:5` feed/carrusel), `1080×1080` (`1:1` Shopify/Amazon) o `1080×1920` (`9:16` Reels/Stories).
2. Coloca la foto del producto, haz clic en **Select → Subject** y añade una **Máscara de capa** (nunca uses borrador destructivo).
3. Refina el borde con **Select and Mask** (1 px de *Feather* y ligera descontaminación de color si traía halo blanco del fondo anterior).
4. Escala el producto para que ocupe entre el **20 % y el 55 %** del área del lienzo (ni diminuto ni ahogado) y guárdalo en un grupo bloqueado llamado `PRODUCTO_ORIGINAL`.

### Paso 3 — Generar el escenario respetando el recorte
Tienes dos vías rápidas (sin GPU local):
- **Vía A (Inpainting / Flux Fill en Fal.ai o Photoshop Generative Fill):** exportas el lienzo con el producto colocado donde irá y una máscara blanca alrededor (dejando el producto protegido en negro). Pides el entorno describiendo superficie, ángulo de cámara y dirección de la luz que ya tiene el producto.
- **Vía B (Fondo separado + integración manual):** generas el escenario vacío en Flux (dejando espacio en la mesa/superficie) y colocas tu grupo `PRODUCTO_ORIGINAL` encima. Es la vía más rápida para probar 5 escenarios en 3 minutos.

### Paso 4 — Integración realista en 4 capas (lo que quita el efecto "pegado")

```text
[Capa 5] Ajuste global (Curvas / Color Lookup suave + Grano 2–3 % en Overlay)
[Capa 4] Light Wrap (brillo sutil del fondo envolviendo los bordes del producto)
[Capa 3] PRODUCTO_ORIGINAL (etiqueta 100 % intacta + igualación de temperatura/exposición)
[Capa 2] Sombra proyectada (cast shadow — larga, suave, opuesta a la luz)
[Capa 1] Sombra de contacto (contact shadow — oscura, fina, pegada a la base)
[Capa 0] Fondo / escenario generado por IA
```

Cómo pintar cada capa en menos de 3 minutos:
1. **Sombra de contacto (`Capa 1`):** capa nueva debajo del producto en modo **Multiply**. Con un pincel redondo muy suave (`Hardness 0 %`, color gris oscuro tomado de las sombras del fondo — nunca negro puro `#000`), pinta una línea fina justo donde el objeto toca la mesa. Opacidad `65–85 %`.
2. **Sombra proyectada (`Capa 2`):** duplica la silueta del producto, rellénala con el color oscuro del entorno, ponla en modo **Multiply**, aplástala e inclínala (`Edit → Transform → Distort`) en dirección **opuesta a la ventana/luz principal**. Aplica **Gaussian Blur** (15–35 px), añade máscara degradada para que se difumine conforme se aleja de la base y baja la opacidad a `25–45 %`.
3. **Igualación de luz (`Capa 3`):** añade una capa de ajuste **Curves** y otra de **Color Balance** recortadas solo al producto (`Clipping Mask`: `Alt + clic` entre capas) para igualar negros, blancos y calidez con el fondo.
4. **Light Wrap (`Capa 4`):** si hay luz brillante detrás del producto, crea una capa recortada al producto en modo **Screen** o **Soft Light** al `15–25 %` y pasa un pincel grande muy suave con el color del fondo rozando apenas los bordes exteriores del objeto.
5. **Unificador final (`Capa 5`):** capa neutra (`50 % gray`) en modo **Overlay** con **Filter → Noise → Add Noise (2–3 %, Uniform, Monochromatic)** sobre toda la imagen. Eso funde el grano del producto real con el del fondo IA.

---

## 2. Re-iluminación automática con IC-Light (cuando la luz original no coincide)

Si la foto original del cliente fue tomada con luz frontal plana pero quiere una escena dramática con luz cálida lateral, puedes pasar el producto por **IC-Light** (disponible en Fal.ai/Replicate por ~$0.03):
- IC-Light calcula cómo debería iluminarse el objeto en el nuevo entorno.
- **Truco profesional:** pon el resultado de IC-Light sobre tu `PRODUCTO_ORIGINAL` en modo **Luminosity** o **Soft Light** (al 50–70 %), y enmascara la etiqueta para recuperar al 100 % la nitidez del texto original. Obtienes luz realista + etiqueta intacta.

---

## 3. Comparativa práctica de herramientas

| Herramienta | Punto fuerte | Cuándo usarla |
|---|---|---|
| **Photopea / Photoshop** | Control total por capas, máscaras, sombras y textos vectoriales. | Siempre para el acabado final de clientes y anuncios. |
| **Flux Fill / IC-Light (Fal.ai)** | Escenas editoriales muy naturales y re-iluminación realista pagando centavos. | Campañas de calidad alta y catálogos automatizados. |
| **Photoroom / Flair** | Velocidad extrema con plantillas prearmadas. | Packs económicos rápidos de 20–50 SKUs sencillos. |

---

## 4. Ejemplos concretos: Upwork vs. tus redes sociales

- **Proyecto en Upwork (Shopify / Amazon):** una marca de suplementos te envía 3 fotos en fondo blanco y pide 6 imágenes lifestyle + 2 banners. Entregas el paquete en `1:1` (2000×2000) y `4:5` (1080×1350) en JPG/WebP optimizado (< 300 KB para carga rápida en web) con etiquetas 100 % fieles.
- **Tus propias redes (mockups de tus proyectos de IA):** puedes aplicar exactamente este mismo método para presentar tus apps, agentes o guías en mockups realistas de portátil o teléfono sobre un escritorio coherente con tu marca, con espacio limpio arriba para el titular del carrusel.

---

## 5. Checklist técnico de realismo y errores frecuentes

- **Escala física coherente:** compara siempre el tamaño del producto con objetos vecinos (una taza, una mano, una hoja).
- **Nunca negro puro en sombras:** las sombras reales siempre llevan el color ambiental de la superficie (marrón oscuro en madera, azulado en piedra fría).
- **Reflejos en superficies brillantes:** en mesas de mármol pulido o vidrio, duplica el producto invertido verticalmente debajo, ponlo a `10–20 %` de opacidad y aplícale una máscara degradada corta.
- **Fondos sobrecargados:** en e-commerce el protagonista es el producto; menos utilería aumenta la claridad y el CTR.
