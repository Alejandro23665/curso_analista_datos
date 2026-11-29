"""Área de interés: Edición de video y foto con IA."""

from ..._helpers import checklist, py, quiz
from .temas_cd import TOPICS_CD

SK_BASE = "Edición IA: fundamentos y flujo híbrido"
SK_FOTO = "Edición IA: fotografía y retoque"

AREA = {
    "slug": "edicion-ia",
    "title": "Edición de video y foto con IA",
    "order": 3,
    "description": "Flujos híbridos de edición de foto y video con IA orientados a servicios rentables (e-commerce, real estate, anuncios AI UGC, demos SaaS, storytelling y doblaje) y a crear contenido de alto impacto para tus propias redes sociales.",
    "notice": "**Flujo híbrido + equipo realista:** los clientes no pagan por prompts crudos, sino por resultados sin artefactos (70 % IA + 30 % edición tradicional). Pensado para un portátil con **12 GB de RAM y gráfica integrada**: edición ligera local (**Photopea/Photoshop, Figma, CapCut, FFmpeg y DaVinci con proxies**) y generación pesada en nube pagando por uso (centavos en **Fal.ai / Replicate**).",
    "blocks": [
        {
            "label": "A",
            "title": "Fundamentos visuales y flujo híbrido",
            "description": "Por qué la IA sola no se vende, el flujo híbrido 70/30, stack inteligente para tu PC, lenguaje cinematográfico, iluminación y dirección de arte.",
            "topics": ["ed-flujo-hibrido", "ed-lenguaje-visual"],
        },
        {
            "label": "B",
            "title": "Edición y producción de fotos, portadas y carruseles con IA",
            "description": "Fotografía de producto preservando etiquetas, consistencia de rostros con LoRA/retoque, Real Estate y diseño de miniaturas y carruseles de alto CTR.",
            "topics": ["ed-foto-producto", "ed-retratos-consistencia", "ed-real-estate-upscaling", "ed-miniaturas-carruseles"],
        },
        {
            "label": "C",
            "title": "Edición y producción de video con IA",
            "description": "Anuncios AI UGC, storytelling Image-to-Video, videos tech y Launch Videos para software/IA, repurposing/doblaje (Lip-Sync) y postproducción profesional.",
            "topics": ["ed-anuncios-ugc", "ed-video-cinematico", "ed-videos-tech-saas", "ed-repurposing-avatares", "ed-postproduccion"],
        },
        {
            "label": "D",
            "title": "Escala técnica, venta y proyecto integrador",
            "description": "Producción en lote con Python/FFmpeg y APIs serverless, empaquetado/cotización y proyecto final (Kit de redes propias + Portafolio vendible).",
            "topics": ["ed-flujos-lote", "ed-upwork-portafolio", "ed-proyecto-portafolio"],
        },
    ],
}

TOPICS_AB = [
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-flujo-hibrido",
        "title": "El flujo híbrido: por qué la IA sola no se vende",
        "summary": "Qué resuelve bien la IA y qué exige edición tradicional, anatomía del flujo 70/30, stack mínimo viable y control de calidad antes de entregar.",
        "hours": 2,
        "theory": "Ver teoria/ed-flujo-hibrido.md",
        "exercises": [
            py(
                "ed-fh-py1",
                "Validador de resolución y aspect ratio para entregables",
                SK_BASE,
                "Escribe `validar_entregable(ancho, alto, formato_esperado)` que verifique si una imagen o video cumple "
                "con el `formato_esperado` (`'9:16'`, `'4:5'`, `'1:1'` o `'16:9'`, tolerancia `0.02` sobre `ancho/alto`) "
                "y la resolución mínima profesional (`ancho >= 1920` para `'16:9'`, `ancho >= 1080` para los demás). "
                "Devuelve `{'valido': bool, 'aspect_ratio': round(ancho / alto, 4), 'motivo': str}` donde `motivo` es `'ok'` "
                "si pasa o una descripción breve si falla. Lanza `ValueError` si `ancho <= 0`, `alto <= 0` o el formato no es reconocido.",
                starter="""
def validar_entregable(ancho, alto, formato_esperado):
    # tu código aquí
    pass
""",
                solution="""
def validar_entregable(ancho, alto, formato_esperado):
    objetivos = {"9:16": (9 / 16, 1080), "4:5": (4 / 5, 1080), "1:1": (1.0, 1080), "16:9": (16 / 9, 1920)}
    if ancho <= 0 or alto <= 0 or formato_esperado not in objetivos:
        raise ValueError("Dimensiones o formato invalido")
    ratio = ancho / alto
    ratio_obj, min_ancho = objetivos[formato_esperado]
    if abs(ratio - ratio_obj) > 0.02:
        return {"valido": False, "aspect_ratio": round(ratio, 4), "motivo": "aspect_ratio_incorrecto"}
    if ancho < min_ancho:
        return {"valido": False, "aspect_ratio": round(ratio, 4), "motivo": "resolucion_insuficiente"}
    return {"valido": True, "aspect_ratio": round(ratio, 4), "motivo": "ok"}
""",
                tests="""
r1 = validar_entregable(1080, 1920, "9:16")
assert r1 == {"valido": True, "aspect_ratio": 0.5625, "motivo": "ok"}, f"Obtuve {r1}"
r2 = validar_entregable(720, 1280, "9:16")
assert r2["valido"] is False and r2["motivo"] == "resolucion_insuficiente", f"Obtuve {r2}"
r3 = validar_entregable(1920, 1080, "9:16")
assert r3["valido"] is False and r3["motivo"] == "aspect_ratio_incorrecto", f"Obtuve {r3}"
try:
    validar_entregable(1080, 1080, "21:9")
except ValueError:
    pass
else:
    raise AssertionError("Formato desconocido debe lanzar ValueError")
""",
                hint="Define un diccionario con el ratio objetivo y el ancho mínimo por formato, y compara `abs(ratio - ratio_obj) <= 0.02`.",
            ),
            quiz(
                "ed-fh-q1",
                "Por qué los clientes pagan por el flujo híbrido",
                SK_BASE,
                "¿Qué diferencia un servicio visual con IA que se cobra a tarifas profesionales de un resultado amateur difícil de vender?",
                [
                    "Usar prompts más largos con palabras como '8K hyperrealistic masterpiece'",
                    "Combinar generación IA para velocidad y escenarios (70 %) con edición tradicional (30 %) para limpiar artefactos, respetar productos reales y cuidar color y audio",
                    "Cambiar de herramienta de IA cada dos días para usar siempre la más nueva",
                    "Entregar el primer archivo que genera el modelo sin abrir ningún editor",
                ],
                1,
                "El 30 % de edición tradicional elimina fallos evidentes (textos rotos, bordes, color desigual) y entrega un archivo listo para uso comercial.",
            ),
            quiz(
                "ed-fh-q2",
                "Dónde conviene usar edición tradicional en lugar de re-generar",
                SK_BASE,
                "Generaste una gran imagen publicitaria, pero tiene un pequeño artefacto en el borde del producto y necesita el logotipo oficial del cliente. ¿Qué es lo más eficiente?",
                [
                    "Re-generar 50 veces el prompt esperando que la IA escriba bien el logotipo",
                    "Llevar la imagen a Photoshop, limpiar el borde con máscara/Generative Fill y colocar el logotipo vectorial oficial",
                    "Desenfocar toda la imagen para que no se note el error",
                    "Entregar la imagen con el texto deformado y avisar que es el estilo de la IA",
                ],
                1,
                "Integrar logotipos y corregir detalles puntuales en Photoshop toma segundos y garantiza 100 % de fidelidad de marca.",
            ),
            checklist(
                "ed-fh-chk1",
                "Audita tu flujo híbrido y tu stack mínimo viable",
                SK_BASE,
                "Antes de producir tu primera pieza para portafolio o redes, deja preparado tu entorno:",
                [
                    "Define tu herramienta principal de imagen (Flux o Midjourney) y tu editor de capas (Photoshop o alternativa con máscaras)",
                    "Define tu herramienta de video IA (Kling, Runway, Veo o Luma) y tu editor de línea de tiempo (DaVinci, Premiere o CapCut)",
                    "Prepara una carpeta estándar de proyecto (`01_brief`, `02_crudos`, `03_generados`, `04_proyecto`, `05_entregables`)",
                    "Crea una lista corta de verificación QC (zoom al 100 %, textos legibles, formato exacto y prueba en móvil)",
                    "Documenta un ejemplo de pieza híbrida que podrías vender en Upwork y otra para tus propias redes",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-lenguaje-visual",
        "title": "Lenguaje visual, iluminación, composición y dirección de arte",
        "summary": "Vocabulario real de planos, lentes y luz, espacio negativo y zonas seguras para redes, prompts estructurados y coherencia estética en serie.",
        "hours": 3,
        "theory": "Ver teoria/ed-lenguaje-visual.md",
        "exercises": [
            py(
                "ed-lv-py1",
                "Constructor estructurado de prompts con dirección de arte",
                SK_BASE,
                "Escribe `construir_prompt_visual(sujeto, entorno, lente, iluminacion, paleta, espacio_texto=False)` "
                "que limpie espacios extremos de cada campo, una con `', '` solo los campos no vacíos en ese orden, "
                "y añada al final `'clean negative space on top third for typography'` si `espacio_texto` es `True`. "
                "Lanza `ValueError` si `sujeto` o `iluminacion` quedan vacíos tras hacer `.strip()`.",
                starter="""
def construir_prompt_visual(sujeto, entorno, lente, iluminacion, paleta, espacio_texto=False):
    # tu código aquí
    pass
""",
                solution="""
def construir_prompt_visual(sujeto, entorno, lente, iluminacion, paleta, espacio_texto=False):
    if not sujeto.strip() or not iluminacion.strip():
        raise ValueError("sujeto e iluminacion son obligatorios")
    partes = [p.strip() for p in (sujeto, entorno, lente, iluminacion, paleta) if p and p.strip()]
    if espacio_texto:
        partes.append("clean negative space on top third for typography")
    return ", ".join(partes)
""",
                tests="""
p = construir_prompt_visual(
    " matte serum bottle ", "on travertine stone", "85mm macro lens",
    "warm morning window light", "beige and sage palette", espacio_texto=True
)
assert p == (
    "matte serum bottle, on travertine stone, 85mm macro lens, "
    "warm morning window light, beige and sage palette, "
    "clean negative space on top third for typography"
), f"Obtuve {p}"
p2 = construir_prompt_visual("barista", "", "50mm lens", "soft key light", "")
assert p2 == "barista, 50mm lens, soft key light", f"Obtuve {p2}"
try:
    construir_prompt_visual("   ", "studio", "50mm", "soft light", "warm")
except ValueError:
    pass
else:
    raise AssertionError("sujeto vacio debe lanzar ValueError")
""",
                hint="Limpia cada string con `.strip()`, filtra los vacíos y únelos con `', '.join(partes)`.",
            ),
            quiz(
                "ed-lv-q1",
                "Qué lente y luz favorecen un retrato editorial natural",
                SK_BASE,
                "Necesitas generar retratos profesionales con fondo desenfocado (*bokeh*) y piel natural para una campaña. ¿Qué instrucción técnica funciona mejor?",
                [
                    "14mm fisheye lens, harsh neon green flash, 16K hyperrealistic masterpiece",
                    "85mm f/1.8 portrait lens, soft natural window light from the side, shallow depth of field, natural skin texture",
                    "Bird's-eye view, flat fluorescent office ceiling light, maximum saturation",
                    "No especificar lente ni iluminación para que la IA improvise",
                ],
                1,
                "Una focal de 85 mm f/1.8 estiliza facciones y separa el fondo, mientras que la luz lateral suave aporta volumen creíble.",
            ),
            quiz(
                "ed-lv-q2",
                "Zonas seguras y espacio negativo en anuncios verticales",
                SK_BASE,
                "Al componer una imagen o video en 9:16 para Reels y TikTok que llevará titular y subtítulos, ¿qué debes prever desde la generación?",
                [
                    "Llenar el 100 % del encuadre con objetos pequeños para que se vea rico en detalles",
                    "Dejar espacio negativo limpio y evitar elementos críticos en el 15 % superior y 25 % inferior donde la interfaz superpone botones y texto",
                    "Colocar el rostro del sujeto pegado al borde inferior",
                    "Usar texto blanco sin contraste sobre un fondo blanco brillante",
                ],
                1,
                "Respetar las zonas seguras y reservar espacio negativo garantiza que los titulares y subtítulos sean legibles sin chocar con la interfaz.",
            ),
            checklist(
                "ed-lv-chk1",
                "Arma tu guía de dirección de arte de 1 página",
                SK_BASE,
                "Crea una ficha reutilizable para una marca (real o propia) y valida la coherencia en 4 imágenes:",
                [
                    "Define 3 colores fijos (dominante, secundario y acento) y una atmósfera de luz (ej. luz suave de mañana)",
                    "Elige 2 focales coherentes para toda la serie (ej. 35 mm para contexto y 85 mm para detalle)",
                    "Genera 4 imágenes distintas usando la misma plantilla estructurada y referencia de estilo (`--sref` o IP-Adapter)",
                    "Reserva espacio negativo en al menos 2 imágenes para superponer titulares de anuncio o carrusel",
                    "Iguala exposición y grano sutil en Lightroom o Photoshop para que las 4 piezas parezcan de la misma sesión",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-foto-producto",
        "title": "Fotografía de producto y E-commerce con IA",
        "summary": "Integración fiel de productos reales sin alterar etiquetas, sombras de contacto y proyectadas, luz envolvente y flujo híbrido para Shopify/Amazon.",
        "hours": 3,
        "theory": "Ver teoria/ed-foto-producto.md",
        "exercises": [
            py(
                "ed-fp-py1",
                "Verificador de escala y ocupación de producto en lienzo",
                SK_FOTO,
                "En e-commerce, un producto demasiado pequeño se pierde en móvil y uno demasiado grande ahoga la composición. "
                "Escribe `verificar_escala_producto(ancho_lienzo, alto_lienzo, ancho_obj, alto_obj, min_ocupacion=0.15, max_ocupacion=0.65)` "
                "que calcule `ocupacion = (ancho_obj * alto_obj) / (ancho_lienzo * alto_lienzo)` redondeada a 4 decimales y "
                "devuelva `{'ocupacion': float, 'estado': str}` donde `estado` es `'muy_pequeno'` si `< min_ocupacion`, "
                "`'muy_grande'` si `> max_ocupacion`, o `'ok'`. Lanza `ValueError` si alguna dimensión es `<= 0` o el objeto excede el lienzo.",
                starter="""
def verificar_escala_producto(ancho_lienzo, alto_lienzo, ancho_obj, alto_obj, min_ocupacion=0.15, max_ocupacion=0.65):
    # tu código aquí
    pass
""",
                solution="""
def verificar_escala_producto(ancho_lienzo, alto_lienzo, ancho_obj, alto_obj, min_ocupacion=0.15, max_ocupacion=0.65):
    if min(ancho_lienzo, alto_lienzo, ancho_obj, alto_obj) <= 0 or ancho_obj > ancho_lienzo or alto_obj > alto_lienzo:
        raise ValueError("Dimensiones invalidas")
    ocupacion = (ancho_obj * alto_obj) / (ancho_lienzo * alto_lienzo)
    if ocupacion < min_ocupacion:
        estado = "muy_pequeno"
    elif ocupacion > max_ocupacion:
        estado = "muy_grande"
    else:
        estado = "ok"
    return {"ocupacion": round(ocupacion, 4), "estado": estado}
""",
                tests="""
r1 = verificar_escala_producto(1080, 1350, 540, 810)
assert r1 == {"ocupacion": 0.3, "estado": "ok"}, f"Obtuve {r1}"
r2 = verificar_escala_producto(1080, 1350, 200, 300)
assert r2["estado"] == "muy_pequeno", f"Obtuve {r2}"
r3 = verificar_escala_producto(1080, 1350, 1000, 1200)
assert r3["estado"] == "muy_grande", f"Obtuve {r3}"
try:
    verificar_escala_producto(1080, 1080, 1200, 500)
except ValueError:
    pass
else:
    raise AssertionError("Objeto mayor que el lienzo debe lanzar ValueError")
""",
                hint="Comprueba que `ancho_obj <= ancho_lienzo` y `alto_obj <= alto_lienzo` antes de calcular el cociente de áreas.",
            ),
            quiz(
                "ed-fp-q1",
                "La regla innegociable en fotografía de producto con IA",
                SK_FOTO,
                "Una marca de suplementos te envía la foto real de su frasco para crear 6 imágenes lifestyle. ¿Cómo debes proteger la fidelidad del producto?",
                [
                    "Describir el frasco solo con texto en Midjourney para que lo dibuje desde cero",
                    "Recortar el producto real y mantenerlo protegido en una capa superior intacta mientras la IA genera el entorno, igualando luego sombras y luz",
                    "Pasar la etiqueta por un upscaler con creatividad al máximo para que invente tipografía nueva",
                    "Borrar el código y los ingredientes del frente para simplificar el diseño",
                ],
                1,
                "Los clientes de e-commerce exigen 100 % de fidelidad en geometría, color y tipografía de la etiqueta; nunca dejes que la IA la re-dibuje.",
            ),
            quiz(
                "ed-fp-q2",
                "Qué delata de inmediato un fotomontaje de producto",
                SK_FOTO,
                "Pegaste una botella recortada sobre una mesa de mármol generada por IA, pero se ve 'flotando'. ¿Qué elemento clave suele faltar?",
                [
                    "Un marco negro grueso alrededor de toda la imagen",
                    "Sombra de contacto pegada a la base, sombra proyectada coherente con la fuente de luz y un ligero tinte ambiental en los bordes (*light wrap*)",
                    "Subir la saturación global al +80 %",
                    "Añadir cinco objetos decorativos grandes delante de la etiqueta",
                ],
                1,
                "Sin sombra de contacto ni dirección de luz coherente, el cerebro detecta al instante que el objeto no pertenece a la superficie.",
            ),
            checklist(
                "ed-fp-chk1",
                "Produce una serie de 3 fotos lifestyle de un mismo producto",
                SK_FOTO,
                "Toma un objeto real que tengas a mano (taza, frasco, botella o libro) y completa el flujo comercial:",
                [
                    "Fotografía el producto con luz difusa uniforme desde un ángulo limpio y recórtalo en Photoshop con máscara precisa",
                    "Genera 3 entornos distintos (ej. cocina, exterior suave, estudio minimalista) respetando la perspectiva original",
                    "Pinta manualmente sombra de contacto y sombra proyectada en dirección opuesta a la luz principal",
                    "Ajusta temperatura de color, bordes (*light wrap*) y verifica al 100 % que la etiqueta sea idéntica a la foto original",
                    "Aplica un ajuste de color unificador y 2–3 % de grano fino, y exporta versión 4:5 (1080×1350) para redes y WebP para tienda",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-retratos-consistencia",
        "title": "Consistencia de personajes, retratos y retoque profesional",
        "summary": "Referencia directa vs. entrenamiento LoRA vs. Face Swap híbrido, curaduría de datasets faciales y retoque para eliminar el aspecto plastificado.",
        "hours": 3,
        "theory": "Ver teoria/ed-retratos-consistencia.md",
        "exercises": [
            py(
                "ed-rc-py1",
                "Auditor de calidad para datasets de entrenamiento LoRA",
                SK_FOTO,
                "Escribe `auditar_dataset_lora(fotos)` que reciba una lista de diccionarios "
                "`{'archivo': str, 'plano': 'primer_plano'|'medio'|'cuerpo', 'nitida': bool}`. "
                "Filtra solo las fotos con `nitida=True` y devuelve "
                "`{'total_validas': int, 'descarte': int, 'apto': bool}` donde `apto` es `True` si "
                "`12 <= total_validas <= 30` y entre las fotos válidas aparecen los 3 tipos de plano "
                "(`'primer_plano'`, `'medio'` y `'cuerpo'`).",
                starter="""
def auditar_dataset_lora(fotos):
    # tu código aquí
    pass
""",
                solution="""
def auditar_dataset_lora(fotos):
    validas = [f for f in fotos if f.get("nitida")]
    planos = {f.get("plano") for f in validas}
    requeridos = {"primer_plano", "medio", "cuerpo"}
    apto = (12 <= len(validas) <= 30) and requeridos.issubset(planos)
    return {
        "total_validas": len(validas),
        "descarte": len(fotos) - len(validas),
        "apto": apto,
    }
""",
                tests="""
dataset = (
    [{"archivo": f"p{i}.jpg", "plano": "primer_plano", "nitida": True} for i in range(6)]
    + [{"archivo": f"m{i}.jpg", "plano": "medio", "nitida": True} for i in range(5)]
    + [{"archivo": f"c{i}.jpg", "plano": "cuerpo", "nitida": True} for i in range(3)]
    + [{"archivo": "borrosa.jpg", "plano": "medio", "nitida": False}]
)
r = auditar_dataset_lora(dataset)
assert r == {"total_validas": 14, "descarte": 1, "apto": True}, f"Obtuve {r}"
solo_primer = [{"archivo": f"p{i}.jpg", "plano": "primer_plano", "nitida": True} for i in range(15)]
assert auditar_dataset_lora(solo_primer)["apto"] is False
""",
                hint="Usa un conjunto (`set`) con los planos presentes en las fotos nítidas y comprueba que contenga los tres.",
            ),
            quiz(
                "ed-rc-q1",
                "Por qué falla un LoRA entrenado con 15 selfies casi idénticas",
                SK_FOTO,
                "Entrenaste un LoRA de rostro con 15 fotos tomadas el mismo día, con la misma camisa y el mismo fondo blanco. Al generar escenas nuevas, el modelo siempre repite esa camisa. ¿Por qué ocurrió?",
                [
                    "Porque 15 fotos son demasiadas para cualquier LoRA",
                    "Por sobreajuste (*overfitting*): al no haber variedad de ropa, luz ni entornos, el modelo asoció el fondo y la camisa a la identidad de la persona",
                    "Porque el archivo estaba en formato PNG en lugar de GIF",
                    "Porque faltó aplicar Face Swap encima del dataset",
                ],
                1,
                "Un buen dataset de LoRA necesita variedad de planos, iluminación, ropa y fondos para que el modelo aísle únicamente los rasgos faciales.",
            ),
            quiz(
                "ed-rc-q2",
                "Cómo quitar el 'look de plástico' en retratos generados con IA",
                SK_FOTO,
                "¿Qué técnica en postproducción devuelve realismo editorial a un retrato IA cuya piel se ve demasiado lisa y anaranjada?",
                [
                    "Aplicar desenfoque gaussiano fuerte sobre toda la cara",
                    "Ajustar balance de blancos/saturación de naranjas, recuperar microtextura con upscaling de baja creatividad o grano fino en Camera Raw y corregir detalles de ojos/manos localmente",
                    "Subir la claridad (*Clarity*) al +100 %",
                    "Reducir la resolución a 400×400 píxeles",
                ],
                1,
                "Controlar el tono cálido excesivo y reintroducir microtextura/grano sutil rompe la apariencia sintética sin deformar el rostro.",
            ),
            checklist(
                "ed-rc-chk1",
                "Prepara una sesión consistente de 6 retratos editoriales",
                SK_FOTO,
                "Aplica el flujo de consistencia y retoque (con tus propias fotos o un personaje ficticio):",
                [
                    "Reúne 15–20 fotos nítidas variadas (primer plano, plano medio y cuerpo entero, sin gafas de sol ni filtros)",
                    "Genera 6 retratos en 2 entornos distintos usando LoRA (Flux) o referencia de personaje (`--cref` / PuLID)",
                    "Inspecciona al 200 % ojos, dientes, manos y accesorios, corrigiendo fallos puntuales con Generative Fill en Photoshop",
                    "Corrige el tinte anaranjado en Lightroom/Camera Raw y añade grano fotográfico fino para recuperar textura de piel",
                    "Documenta una política clara de privacidad (borrado de fotos y LoRA al finalizar) para ofrecer el servicio en Upwork",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-real-estate-upscaling",
        "title": "Real Estate, Virtual Staging, restauración y upscaling",
        "summary": "Reglas estrictas de integridad arquitectónica en Virtual Staging, limpieza, Day-to-Dusk y diferencia entre upscaling fiel y creativo.",
        "hours": 3,
        "theory": "Ver teoria/ed-real-estate-upscaling.md",
        "exercises": [
            py(
                "ed-re-py1",
                "Planificador de factor de upscaling para impresión y portales",
                SK_FOTO,
                "Escribe `calcular_upscale(ancho, alto, objetivo_largo=3840)` que calcule el factor exacto necesario "
                "para que el lado más largo alcance `objetivo_largo` (`max(1.0, objetivo_largo / max(ancho, alto))`), "
                "determine `modo` (`'ninguno'` si `factor == 1.0`, `'2x'` si `<= 2.0`, `'4x'` si `<= 4.0`, o `'4x_con_revision'` "
                "si `> 4.0`) y devuelva `{'factor_exacto': round(factor, 2), 'modo': str, 'nuevo_ancho': round(ancho * factor), "
                "'nuevo_alto': round(alto * factor)}`. Lanza `ValueError` si algún argumento es `<= 0`.",
                starter="""
def calcular_upscale(ancho, alto, objetivo_largo=3840):
    # tu código aquí
    pass
""",
                solution="""
def calcular_upscale(ancho, alto, objetivo_largo=3840):
    if ancho <= 0 or alto <= 0 or objetivo_largo <= 0:
        raise ValueError("Dimensiones invalidas")
    factor = max(1.0, objetivo_largo / max(ancho, alto))
    if factor == 1.0:
        modo = "ninguno"
    elif factor <= 2.0:
        modo = "2x"
    elif factor <= 4.0:
        modo = "4x"
    else:
        modo = "4x_con_revision"
    return {
        "factor_exacto": round(factor, 2),
        "modo": modo,
        "nuevo_ancho": round(ancho * factor),
        "nuevo_alto": round(alto * factor),
    }
""",
                tests="""
r1 = calcular_upscale(1920, 1080, 3840)
assert r1 == {"factor_exacto": 2.0, "modo": "2x", "nuevo_ancho": 3840, "nuevo_alto": 2160}, f"Obtuve {r1}"
r2 = calcular_upscale(4000, 3000, 3840)
assert r2 == {"factor_exacto": 1.0, "modo": "ninguno", "nuevo_ancho": 4000, "nuevo_alto": 3000}, f"Obtuve {r2}"
r3 = calcular_upscale(800, 600, 3840)
assert r3["modo"] == "4x_con_revision" and r3["nuevo_ancho"] == 3840, f"Obtuve {r3}"
try:
    calcular_upscale(0, 1080)
except ValueError:
    pass
else:
    raise AssertionError("ancho <= 0 debe lanzar ValueError")
""",
                hint="Usa `max(ancho, alto)` para hallar el lado largo y `max(1.0, objetivo_largo / lado_largo)` para no reducir imágenes ya grandes.",
            ),
            quiz(
                "ed-re-q1",
                "Qué nunca debes alterar en un trabajo de Virtual Staging",
                SK_FOTO,
                "Una agencia inmobiliaria te pide amueblar virtualmente una sala vacía. ¿Cuál acción puede meter en problemas legales a la agencia?",
                [
                    "Añadir un sofá, alfombra y lámpara a escala realista",
                    "Eliminar una columna estructural, agrandar una ventana o cambiar la vista real del balcón por el mar",
                    "Enderezar las líneas verticales de las paredes en Lightroom",
                    "Retirar cajas de cartón temporales del suelo (*decluttering*)",
                ],
                1,
                "El Virtual Staging debe respetar al 100 % la arquitectura fija, ventanas, suelos y vistas reales de la propiedad.",
            ),
            quiz(
                "ed-re-q2",
                "Upscaling fiel vs. upscaling creativo",
                SK_FOTO,
                "Necesitas ampliar y restaurar una foto familiar antigua y una fachada inmobiliaria real. ¿Qué enfoque debes usar?",
                [
                    "Upscaling creativo con creatividad al máximo para inventar nuevos rasgos y ventanas",
                    "Upscaling fiel (Topaz Photo AI / SUPIR suave) con baja creatividad para recuperar nitidez sin alterar rasgos faciales ni arquitectura",
                    "Estirar la imagen en Paint sin interpolación",
                    "Reemplazar toda la fachada con un prompt de texto en Midjourney",
                ],
                1,
                "El upscaling fiel preserva identidad y estructura; el upscaling creativo alto solo sirve para piezas conceptuales donde los cambios de detalle son aceptables.",
            ),
            checklist(
                "ed-re-chk1",
                "Crea una pieza de portafolio Antes/Después de Real Estate",
                SK_FOTO,
                "Completa una transformación inmobiliaria realista lista para Upwork y para un Reel comparativo:",
                [
                    "Parte de una foto de habitación vacía y corrige primero verticales y balance de blancos en Lightroom/Camera Raw",
                    "Limpia cables o desorden temporal con Photoshop sin tocar paredes, enchufes ni ventanas",
                    "Amuebla la estancia (Flux + ControlNet Depth o Photoshop) verificando escala real respecto a puertas y zócalos",
                    "Aplica un upscaling fiel (2x) si la foto original es pequeña y revisa que ningún elemento arquitectónico haya cambiado",
                    "Exporta una comparativa Antes/Después (carrusel o clip con cortinilla de 12 s) incluyendo aviso discreto de 'Virtual Staging'",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-miniaturas-carruseles",
        "title": "Diseño de Miniaturas (Thumbnails), Portadas y Carruseles con IA y Tipografía",
        "summary": "Regla de los 3 elementos, prueba del 10 %, separación de planos con rim light, zonas seguras de YouTube/Instagram y sistema modular de carruseles en Figma.",
        "hours": 3,
        "theory": "Ver teoria/ed-miniaturas-carruseles.md",
        "exercises": [
            py(
                "ed-mc-py1",
                "Auditor automático de miniaturas y láminas de carrusel",
                SK_FOTO,
                "Escribe `auditar_miniatura(titular, num_elementos, esquina_inf_der_ocupada=False)` que evalúe si una miniatura "
                "de YouTube cumple las buenas prácticas de alto CTR:\n"
                "- Cuenta `palabras = len(titular.split())`.\n"
                "- Acumula en una lista `problemas`:\n"
                "  - `'sin_titular'` si `palabras == 0`\n"
                "  - `'demasiadas_palabras'` si `palabras > 4`\n"
                "  - `'demasiados_elementos'` si `num_elementos > 3`\n"
                "  - `'zona_duracion_tapada'` si `esquina_inf_der_ocupada` es `True`.\n"
                "Devuelve `{'aprobada': len(problemas) == 0, 'palabras': palabras, 'problemas': problemas}`.",
                starter="""
def auditar_miniatura(titular, num_elementos, esquina_inf_der_ocupada=False):
    # tu código aquí
    pass
""",
                solution="""
def auditar_miniatura(titular, num_elementos, esquina_inf_der_ocupada=False):
    palabras = len((titular or "").split())
    problemas = []
    if palabras == 0:
        problemas.append("sin_titular")
    elif palabras > 4:
        problemas.append("demasiadas_palabras")
    if num_elementos > 3:
        problemas.append("demasiados_elementos")
    if esquina_inf_der_ocupada:
        problemas.append("zona_duracion_tapada")
    return {"aprobada": len(problemas) == 0, "palabras": palabras, "problemas": problemas}
""",
                tests="""
assert auditar_miniatura("SIN GPU", 3, False) == {"aprobada": True, "palabras": 2, "problemas": []}
r = auditar_miniatura("Cómo crear agentes de IA paso a paso hoy", 5, True)
assert r == {"aprobada": False, "palabras": 9, "problemas": ["demasiadas_palabras", "demasiados_elementos", "zona_duracion_tapada"]}, f"Obtuve {r}"
assert auditar_miniatura("   ", 2)["problemas"] == ["sin_titular"]
""",
                hint="Evalúa cada regla en orden y agrega el código exacto a `problemas` si se incumple.",
            ),
            quiz(
                "ed-mc-q1",
                "Encuentra el fallo en esta miniatura de YouTube",
                SK_FOTO,
                "El título de tu video es *'Cómo crear un agente de IA sin GPU en 15 minutos'*. En tu miniatura pones ese mismo texto completo de 11 palabras en letra mediana, 5 logos distintos y tu cara en la esquina inferior derecha. ¿Qué está fallando?",
                [
                    "Le falta subir la resolución a 8K",
                    "Repite el título con demasiadas palabras (debería ser 2–4 palabras complementarias), rompe la regla de 3 elementos y coloca un elemento clave donde YouTube superpone la etiqueta de duración",
                    "Solo falla por no usar 6 colores distintos en el texto",
                    "Está perfecta porque da toda la información posible",
                ],
                1,
                "Una miniatura de alto CTR complementa el título con 2–4 palabras grandes, máximo 3 elementos visuales y deja libre la esquina inferior derecha.",
            ),
            quiz(
                "ed-mc-q2",
                "Recorte de portadas de Reels en el perfil de Instagram",
                SK_FOTO,
                "Subes un Reel en `9:16` (1080×1920) con un titular grande pegado al borde superior. Cuando alguien entra a tu perfil de Instagram, el texto aparece cortado por la mitad. ¿Por qué pasó?",
                [
                    "Porque Instagram borra el texto de las portadas automáticamente",
                    "Porque la cuadrícula del perfil recorta una ventana central (`4:5` / `1:1`); el titular y el rostro de la portada deben centrarse en el tercio medio",
                    "Porque usaste formato PNG en lugar de BMP",
                    "Porque el video duraba menos de 30 segundos",
                ],
                1,
                "Mantener el titular y el sujeto principal dentro del área central garantiza que la portada se vea limpia tanto en el feed vertical como en la cuadrícula del perfil.",
            ),
            checklist(
                "ed-mc-chk1",
                "Construye tu plantilla maestra en Figma + 1 carrusel completo",
                SK_FOTO,
                "Crea tu sistema reutilizable de portadas y carruseles:",
                [
                    "Define en Figma una plantilla de miniatura (1280×720) y portada de Reel (1080×1920 con guía central 4:5)",
                    "Define una plantilla de carrusel (1080×1350) con márgenes de 90 px, tus 3 colores y 2 fuentes",
                    "Diseña 1 carrusel de 6 láminas (<= 45 palabras por lámina) combinando tipografía limpia con 2 visuales IA coherentes",
                    "Aplica la prueba del 10 % (zoom al 10–15 %) para comprobar legibilidad instantánea en pantalla móvil",
                ],
            ),
        ],
    },
]

TOPICS = TOPICS_AB + TOPICS_CD
