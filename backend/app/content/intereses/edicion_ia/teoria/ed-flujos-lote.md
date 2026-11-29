# Flujos avanzados y producción en lote (ComfyUI, APIs y Python/FFmpeg)

Cuando editas archivo por archivo en interfaces web (subiendo, haciendo clic, esperando, descargando y renombrando a mano), tu ingreso tiene un techo rápido: tus horas disponibles. Cuando combinas **Python + FFmpeg** (que corren rapidísimo en CPU en tu propio portátil) con **APIs generativas serverless** (Fal.ai, Replicate, ElevenLabs) y **ComfyUI en nube**, pasas de ser un editor manual a operar una **mini-fábrica creativa reproducible**.

Esta es tu **ventaja injusta como AI Engineer**: te permite entregar 24 variaciones de anuncios o 80 fotos de catálogo en horas, cobrando tarifa fija por entregable y manteniendo márgenes altísimos.

---

## 1. Cuándo usar herramientas web vs. APIs + Python vs. ComfyUI

| Escenario | Herramienta web (Midjourney, Kling web, CapCut) | Python + FFmpeg + APIs (Fal.ai / Replicate) | ComfyUI (en nube: RunPod / Fal) |
|---|---|---|---|
| **1–5 piezas únicas exploratorias** | Más rápido y directo. | Innecesario. | Innecesario. |
| **Adaptar 20 clips a `9:16` / `4:5`, normalizar audio y quemar subtítulos** | Lento y repetitivo. | **Imbatible:** 1 script de Python + FFmpeg en tu CPU en segundos. | No aplica. |
| **Catálogo de 50–200 productos o 30 variaciones de anuncios** | Lento y propenso a errores humanos. | **Ideal:** lee un CSV, controla presupuesto y nombra archivos automáticamente. | **Ideal** si necesitas encadenar *Depth ControlNet + IC-Light + Upscaler* en un solo grafo. |

> **Nota para tu portátil (12 GB RAM, Radeon integrada):** no instales Flux ni ComfyUI pesado en local sin GPU NVIDIA CUDA. Corre **FFmpeg y Python en local** (vuelan en CPU) y delega los modelos pesados a **APIs serverless por uso** (Fal.ai / Replicate) donde 100 imágenes cuestan \$2–\$4.

---

## 2. Recetas reales de FFmpeg que usarás todas las semanas

**FFmpeg** es el motor estándar de la industria para audio y video por terminal. Estas 4 recetas resuelven el 80 % del trabajo repetitivo de un editor:

### Receta A — Adaptar a vertical `9:16` (`1080×1920`, 30 fps) listo para redes
```bash
ffmpeg -i input.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
  -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k output_9x16.mp4
```

### Receta B — Normalizar audio en lote exactamente a `-14 LUFS`
```bash
ffmpeg -i input.mp4 \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11" \
  -c:v copy -c:a aac -b:a 192k output_norm.mp4
```

### Receta C — Concatenar variaciones de anuncios (`Hook + Cuerpo + CTA`) en Python
Si grabas 3 ganchos (`hook_1.mp4`, `hook_2.mp4`, `hook_3.mp4`) y 2 cuerpos (`body_a.mp4`, `body_b.mp4`), un script genera las **6 variaciones** automáticamente:

```python
import subprocess
from pathlib import Path


def concatenar_clips(lista_clips: list[Path], salida: Path):
    """Une clips con mismas dimensiones y fps sin re-codificar calidad innecesariamente."""
    txt = salida.with_suffix(".txt")
    txt.write_text("\n".join(f"file '{c.resolve()}'" for c in lista_clips), encoding="utf-8")
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(txt), "-c", "copy", str(salida)],
            check=True,
        )
    finally:
        txt.unlink(missing_ok=True)
```

### Receta D — Marca de agua `PREVIEW` para enviar borradores seguros a clientes
```bash
ffmpeg -i final.mp4 \
  -vf "drawtext=text='PREVIEW - NO PUBLICAR':fontcolor=white@0.45:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2" \
  -c:v libx264 -crf 23 -c:a copy preview_cliente.mp4
```
Así envías muestras seguras antes de la aprobación final y liberas la versión limpia al instante cuando el cliente aprueba el hito.

---

## 3. Producción en lote con APIs generativas (patrón seguro con tope de gasto)

Un script profesional que llama a Fal.ai, Replicate o ElevenLabs sobre un lote de 50 SKUs o 20 guiones **siempre** sigue 4 reglas de ingeniería:

1. **Prueba piloto obligatoria (`limit=3`):** corre primero solo 3 filas y revisa visualmente los resultados antes de procesar las 50.
2. **Presupuesto máximo (*hard cap*):** detiene el bucle automáticamente si el costo acumulado supera tu límite (p. ej. `max_usd = 5.00`).
3. **Reintentos + reanudación:** si el archivo `sku_014_cocina.png` ya existe en disco, el script lo salta para no pagar dos veces si se corta el internet.
4. **Log de costos por pieza:** guarda un CSV con `archivo`, `modelo`, `prompt`, `costo_usd` y `estado` para saber tu margen real en cada contrato.

---

## 4. Ejemplos concretos: Upwork vs. tus propias redes

- **Proyecto en Upwork (Agencia de performance / E-commerce):** una agencia pide 18 creativos (3 hooks × 3 cuerpos × 2 CTAs) en `9:16` y `4:5`. Cobras tarifa fija por el paquete (\$600–\$1 200), editas las piezas base con cuidado humano y ensamblas las 36 exportaciones finales (2 formatos × 18 combinaciones) normalizadas a `-14 LUFS` con un script de Python + FFmpeg en 5 minutos.
- **Tus propias redes (Fábrica semanal sin fricción):** cada semana grabas 3 Reels crudos; un script local recorta silencios largos, normaliza tu voz a `-14 LUFS`, genera los `.srt` base con Whisper y deja las carpetas organizadas para que solo añadas tus cortes y B-roll en CapCut.

---

## 5. Errores frecuentes

- **Automatizar un prompt o montaje que todavía no probaste a mano:** solo producirás 100 errores más rápido.
- **Lanzar un lote sin tope de gasto ni control de duplicados:** un bug en un `for` sin límite puede quemar todo tu saldo de API en 2 minutos.
- **Saltarse el *Human-in-the-Loop*:** revisa siempre una hoja de contacto (*contact sheet*) o vista rápida de todos los entregables antes de enviarlos al cliente.
- **Nombres de archivo caóticos:** usa siempre `cliente_campana_variante_formato_v1.mp4`, nunca `final_definitivo2_ok.mp4`.
