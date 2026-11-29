"""Bloques C y D del área de interés: Edición de video y foto con IA."""

from ..._helpers import checklist, py, quiz

SK_VIDEO = "Edición IA: video y avatares"
SK_POST = "Edición IA: postproducción y color"
SK_NEGOCIO = "Edición IA: escala técnica y negocio"

TOPICS_CD = [
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-anuncios-ugc",
        "title": "Anuncios cortos y AI UGC para TikTok, Reels y Meta",
        "summary": "Estructura Hook-Problema-Solución-CTA, guiones conversacionales, voz natural en ElevenLabs, avatares y montaje con B-roll para pauta y redes.",
        "hours": 3,
        "theory": "Ver teoria/ed-anuncios-ugc.md",
        "exercises": [
            py(
                "ed-ugc-py1",
                "Calculadora de ritmo y duración para guiones AI UGC",
                SK_VIDEO,
                "Escribe `evaluar_guion_ugc(texto, wpm=150, max_segundos=35)` que cuente las palabras del guion "
                "(separando por espacios), estime su duración en segundos (`palabras / (wpm / 60)`) redondeada a 1 decimal "
                "y devuelva `{'palabras': int, 'segundos': float, 'dentro_limite': bool}` donde `dentro_limite` es `True` "
                "si `segundos <= max_segundos`. Lanza `ValueError` si `wpm <= 0` o `max_segundos <= 0`.",
                starter="""
def evaluar_guion_ugc(texto, wpm=150, max_segundos=35):
    # tu código aquí
    pass
""",
                solution="""
def evaluar_guion_ugc(texto, wpm=150, max_segundos=35):
    if wpm <= 0 or max_segundos <= 0:
        raise ValueError("wpm y max_segundos deben ser positivos")
    palabras = len(texto.split())
    segundos = round(palabras / (wpm / 60.0), 1)
    return {"palabras": palabras, "segundos": segundos, "dentro_limite": segundos <= max_segundos}
""",
                tests="""
guion = " ".join(["palabra"] * 75)
r = evaluar_guion_ugc(guion, wpm=150, max_segundos=35)
assert r == {"palabras": 75, "segundos": 30.0, "dentro_limite": True}, f"Obtuve {r}"
r2 = evaluar_guion_ugc(" ".join(["x"] * 100), wpm=150, max_segundos=35)
assert r2 == {"palabras": 100, "segundos": 40.0, "dentro_limite": False}, f"Obtuve {r2}"
try:
    evaluar_guion_ugc("hola", wpm=0)
except ValueError:
    pass
else:
    raise AssertionError("wpm <= 0 debe lanzar ValueError")
""",
                hint="Usa `len(texto.split())` para contar palabras y divide por `wpm / 60.0`.",
            ),
            quiz(
                "ed-ugc-q1",
                "Cómo evitar que un anuncio AI UGC se vea robótico",
                SK_VIDEO,
                "¿Cuál práctica mejora más la retención y credibilidad de un anuncio AI UGC de 30 segundos en Meta Ads o TikTok?",
                [
                    "Dejar al avatar hablando en plano fijo sin cortes durante los 30 segundos",
                    "Alternar al presentador cada 2–4 segundos con B-roll real del producto, demostración en pantalla, cortes limpios y subtítulos en zona segura",
                    "Usar lenguaje corporativo formal y música al mismo volumen que la voz",
                    "Exportar el anuncio en 16:9 horizontal con bordes negros",
                ],
                1,
                "Alternar planos cortos con B-roll real del producto y ritmo ágil oculta las limitaciones del avatar y mantiene la atención en móvil.",
            ),
            quiz(
                "ed-ugc-q2",
                "Qué compran realmente las agencias de pauta",
                SK_VIDEO,
                "Un cliente de e-commerce en Upwork te pide anuncios para testear en Meta Ads. ¿Qué enfoque tiene más valor comercial?",
                [
                    "Entregar 1 solo video de 3 minutos con la historia completa de la empresa",
                    "Entregar un pack de variaciones modulares (por ejemplo, 1 cuerpo sólido × 3 hooks distintos de 3 segundos) listo para test A/B",
                    "Entregar únicamente el archivo de texto del guion sin editar video",
                    "Colocar los subtítulos en el 15 % inferior de la pantalla para que no estorben",
                ],
                1,
                "En publicidad de rendimiento el gancho inicial determina gran parte del CTR; vender packs con múltiples hooks facilita el test A/B del cliente.",
            ),
            checklist(
                "ed-ugc-chk1",
                "Produce tu primer pack de 2 variaciones AI UGC",
                SK_VIDEO,
                "Completa este flujo de punta a punta para un producto real o un proyecto propio:",
                [
                    "Escribe 1 guion conversacional de 70–85 palabras con 2 ganchos iniciales alternativos (0–3 s)",
                    "Genera la locución en ElevenLabs ajustando entonación y pausas naturales en los primeros 3 segundos",
                    "Crea la toma de presentador (HeyGen / Kling Lip-Sync) con encuadre cotidiano y sin fondo corporativo genérico",
                    "Reúne al menos 4 clips de B-roll o capturas de demostración real del producto para cubrir el cuerpo",
                    "Edita en CapCut o Premiere en 9:16 (1080×1920) respetando zonas seguras para subtítulos y música entre -24 y -18 dB",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-video-cinematico",
        "title": "Image-to-Video y storytelling cinematográfico con IA",
        "summary": "Flujo profesional Keyframe-first (Image-to-Video) con Kling, Runway, Veo y Luma, prompts de movimiento limpio, continuidad y narrativa sonora.",
        "hours": 3,
        "theory": "Ver teoria/ed-video-cinematico.md",
        "exercises": [
            py(
                "ed-vc-py1",
                "Planificador de duración útil de un storyboard I2V",
                SK_VIDEO,
                "En Image-to-Video se suelen generar clips de 5 s pero aprovechar solo los 2–3,5 s más limpios. "
                "Escribe `planificar_storyboard(clips_segundos, segundos_utiles_por_clip=3.0)` que reciba una lista "
                "de duraciones crudas (en segundos) y devuelva `{'clips': int, 'duracion_cruda': float, "
                "'duracion_util': float, 'aprovechamiento_pct': float}` (redondeados a 1 decimal), donde cada clip aporta "
                "`min(d, segundos_utiles_por_clip)` segundos útiles. Lanza `ValueError` si la lista está vacía, "
                "algún clip es `<= 0` o `segundos_utiles_por_clip <= 0`.",
                starter="""
def planificar_storyboard(clips_segundos, segundos_utiles_por_clip=3.0):
    # tu código aquí
    pass
""",
                solution="""
def planificar_storyboard(clips_segundos, segundos_utiles_por_clip=3.0):
    if not clips_segundos or segundos_utiles_por_clip <= 0 or any(d <= 0 for d in clips_segundos):
        raise ValueError("Duraciones invalidas")
    cruda = sum(clips_segundos)
    util = sum(min(d, segundos_utiles_por_clip) for d in clips_segundos)
    pct = (util / cruda) * 100.0
    return {
        "clips": len(clips_segundos),
        "duracion_cruda": round(cruda, 1),
        "duracion_util": round(util, 1),
        "aprovechamiento_pct": round(pct, 1),
    }
""",
                tests="""
r = planificar_storyboard([5.0, 5.0, 5.0, 2.5], segundos_utiles_por_clip=3.0)
assert r == {"clips": 4, "duracion_cruda": 17.5, "duracion_util": 11.5, "aprovechamiento_pct": 65.7}, f"Obtuve {r}"
try:
    planificar_storyboard([])
except ValueError:
    pass
else:
    raise AssertionError("Lista vacia debe lanzar ValueError")
""",
                hint="Suma `min(d, segundos_utiles_por_clip)` para obtener la duración útil y calcula `(util / cruda) * 100`.",
            ),
            quiz(
                "ed-vc-q1",
                "Por qué Image-to-Video supera a Text-to-Video en proyectos de clientes",
                SK_VIDEO,
                "¿Cuál es la principal ventaja operativa de trabajar con un flujo Image-to-Video (diseñar keyframes primero) frente a Text-to-Video directo?",
                [
                    "No requiere edición posterior ni diseño sonoro",
                    "Permite aprobar encuadre, producto, rostro y paleta en fase estática antes de gastar créditos de video, logrando coherencia entre planos",
                    "Elimina automáticamente todos los artefactos de movimiento sin revisar",
                    "Solo funciona con videos en blanco y negro",
                ],
                1,
                "Aprobar fotogramas clave primero te da control total de dirección de arte y reduce drásticamente el desperdicio de créditos.",
            ),
            quiz(
                "ed-vc-q2",
                "Cómo escribir un prompt de movimiento efectivo en Kling o Runway",
                SK_VIDEO,
                "Ya tienes un keyframe limpio de una taza de café sobre una mesa de madera. ¿Qué prompt de video evita deformaciones (*morphing*)?",
                [
                    "Describir 5 acciones complejas a la vez: la cámara gira 360 grados, alguien entra corriendo, toma la taza y sale por la puerta",
                    "Indicar un solo movimiento de cámara suave y una acción física simple (ej. 'Slow dolly-in, gentle steam rising from the cup, background steady')",
                    "Volver a pegar 200 palabras de estilo sin mencionar movimiento",
                    "Pedir explícitamente que cambie el color de la mesa y el tipo de taza a mitad del clip",
                ],
                1,
                "Los modelos I2V ya ven la imagen inicial; enfocarte en un movimiento de cámara y una acción física simple mantiene la geometría intacta.",
            ),
            checklist(
                "ed-vc-chk1",
                "Crea un mini-comercial o storytelling de 15–20 segundos",
                SK_VIDEO,
                "Ejecuta el pipeline cinematográfico completo para una marca ficticia o para tu propio Reel:",
                [
                    "Redacta un shot list de 6 planos (plano general, medios y detalles) con duración objetivo por toma",
                    "Genera los 6 keyframes en Flux o Midjourney con paleta y estilo bloqueados, limpiando fallos en Photoshop",
                    "Anima cada keyframe en Kling, Runway, Veo o Luma usando un solo movimiento de cámara por clip",
                    "Recorta los 2–3,5 segundos más estables de cada toma y confórmalos a 24 fps o 30 fps constantes",
                    "Añade música coherente y al menos 4 capas de ambiente/foley para dar sensación física real",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-videos-tech-saas",
        "title": "Videos Tech, Demos de Software y Launch Videos para Startups (Screen + Motion + IA)",
        "summary": "Grabación de pantalla nítida en portátil, zooms suavizados, speed ramps, estructura de Launch Video de 45–60 s y alternancia pantalla + B-roll IA.",
        "hours": 3,
        "theory": "Ver teoria/ed-videos-tech-saas.md",
        "exercises": [
            py(
                "ed-vt-py1",
                "Generador de archivos de subtítulos .SRT desde marcas de tiempo",
                SK_VIDEO,
                "Escribe `construir_srt(segmentos)` donde `segmentos` es una lista de tuplas `(inicio_seg, fin_seg, texto)` "
                "(con tiempos en segundos, `int` o `float`). Convierte cada tiempo al formato SRT `HH:MM:SS,mmm` "
                "(por ejemplo `1.5` -> `'00:00:01,500'`, `65.25` -> `'00:01:05,250'`) y devuelve el contenido `.srt` completo "
                "con bloques numerados desde `1` separados por una línea en blanco (`\\n\\n`). "
                "Lanza `ValueError` si algún `inicio_seg < 0` o `fin_seg <= inicio_seg`.",
                starter="""
def construir_srt(segmentos):
    # tu código aquí
    pass
""",
                solution="""
def _fmt_srt(seg):
    ms_tot = round(seg * 1000)
    h, resto = divmod(ms_tot, 3600000)
    m, resto = divmod(resto, 60000)
    s, ms = divmod(resto, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def construir_srt(segmentos):
    bloques = []
    for idx, (ini, fin, texto) in enumerate(segmentos, start=1):
        if ini < 0 or fin <= ini:
            raise ValueError("Rango de tiempo invalido")
        bloques.append(f"{idx}\\n{_fmt_srt(ini)} --> {_fmt_srt(fin)}\\n{texto.strip()}")
    return "\\n\\n".join(bloques)
""",
                tests="""
srt = construir_srt([(0.0, 2.5, "Mira este agente en accion"), (2.5, 65.25, "Responde con citas reales.")])
esperado = (
    "1\\n00:00:00,000 --> 00:00:02,500\\nMira este agente en accion\\n\\n"
    "2\\n00:00:02,500 --> 00:01:05,250\\nResponde con citas reales."
)
assert srt == esperado, f"Obtuve:\\n{srt}"
try:
    construir_srt([(3.0, 2.0, "mal")])
except ValueError:
    pass
else:
    raise AssertionError("fin <= inicio debe lanzar ValueError")
""",
                hint="Convierte los segundos a milisegundos totales (`round(seg * 1000)`) y usa `divmod` para sacar horas, minutos, segundos y milisegundos.",
            ),
            quiz(
                "ed-vt-q1",
                "Por qué se pierde audiencia en demos técnicas de pantalla",
                SK_VIDEO,
                "Grabas tu monitor completo 1920×1080 al 100 % de zoom y dejas 7 segundos en tiempo real mientras tu agente de IA piensa la respuesta. ¿Qué dos mejoras elevan de inmediato la retención en móvil?",
                [
                    "Poner música más fuerte que tu voz y bajar el bitrate a 2 Mbps",
                    "Escalar la interfaz al 135–150 % antes de grabar, aplicar zooms suaves al área clave y acelerar el tiempo de espera (speed ramp 4x) hasta que sale la respuesta",
                    "Grabar a 10 fps para que el archivo pese menos",
                    "Leer en voz alta cada línea del menú de configuración",
                ],
                1,
                "En pantallas móviles la legibilidad exige escalar la UI + zooms enfocados, y acelerar tiempos muertos mantiene vivo el ritmo.",
            ),
            quiz(
                "ed-vt-q2",
                "Cómo narrar una demo o Launch Video para startups SaaS",
                SK_VIDEO,
                "Estás editando un Launch Video de 50 s para una startup de IA. ¿Qué enfoque vende mejor el producto?",
                [
                    "Recorrer cada pestaña de ajustes explicando qué hace cada botón en orden",
                    "Abrir con el caos/dolor actual (0–8 s), mostrar 3 flujos reales enfocados en el beneficio que logra el usuario y cerrar con prueba/integraciones y CTA claro",
                    "Mostrar 45 segundos de código en terminal sin explicar qué problema resuelve",
                    "Usar solo texto plano sin capturas reales de la aplicación",
                ],
                1,
                "Los compradores y usuarios conectan con el dolor resuelto y el resultado visible en acción, no con un inventario de botones.",
            ),
            checklist(
                "ed-vt-chk1",
                "Graba y edita una micro-demo tech de 30–40 segundos",
                SK_VIDEO,
                "Aplica el método sobre uno de tus propios proyectos (como DataPath o un agente/script):",
                [
                    "Limpia pestañas/notificaciones, sube el zoom de la interfaz al 135–150 % y graba en OBS/CapCut a 60 fps",
                    "Coloca la captura sobre un fondo limpio con bordes redondeados y sombra suave",
                    "Añade al menos 3 zooms suaves (ease in/out) hacia las acciones clave y acelera cualquier espera > 2 s",
                    "Abre con un gancho de 3 s (cámara o plano I2V) + audio en 3 capas con sutiles clics/whooshes de interfaz",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-repurposing-avatares",
        "title": "Repurposing, avatares y doblaje multilingüe (Lip-Sync)",
        "summary": "Conversión de podcasts y videos largos en Reels/Shorts, uso estratégico de avatares HeyGen y localización con ElevenLabs Dubbing y Lip-Sync.",
        "hours": 3,
        "theory": "Ver teoria/ed-repurposing-avatares.md",
        "exercises": [
            py(
                "ed-ra-py1",
                "Calculadora de entregables de repurposing y doblaje",
                SK_VIDEO,
                "Escribe `plan_repurposing(duracion_minutos, clips_por_hora=12, idiomas_extra=1)` que estime "
                "cuántos clips cortos base se obtienen (`max(1, round((duracion_minutos / 60) * clips_por_hora))`), "
                "los idiomas totales (`1 + idiomas_extra`) y los entregables totales (`clips_base * idiomas_totales`). "
                "Devuelve `{'clips_base': int, 'idiomas_totales': int, 'entregables_totales': int}`. "
                "Lanza `ValueError` si `duracion_minutos <= 0`, `clips_por_hora <= 0` o `idiomas_extra < 0`.",
                starter="""
def plan_repurposing(duracion_minutos, clips_por_hora=12, idiomas_extra=1):
    # tu código aquí
    pass
""",
                solution="""
def plan_repurposing(duracion_minutos, clips_por_hora=12, idiomas_extra=1):
    if duracion_minutos <= 0 or clips_por_hora <= 0 or idiomas_extra < 0:
        raise ValueError("Parametros invalidos")
    clips_base = max(1, round((duracion_minutos / 60.0) * clips_por_hora))
    idiomas_totales = 1 + idiomas_extra
    return {
        "clips_base": clips_base,
        "idiomas_totales": idiomas_totales,
        "entregables_totales": clips_base * idiomas_totales,
    }
""",
                tests="""
r = plan_repurposing(45, clips_por_hora=12, idiomas_extra=2)
assert r == {"clips_base": 9, "idiomas_totales": 3, "entregables_totales": 27}, f"Obtuve {r}"
r2 = plan_repurposing(2, clips_por_hora=6, idiomas_extra=0)
assert r2 == {"clips_base": 1, "idiomas_totales": 1, "entregables_totales": 1}, f"Obtuve {r2}"
try:
    plan_repurposing(30, idiomas_extra=-1)
except ValueError:
    pass
else:
    raise AssertionError("idiomas_extra < 0 debe lanzar ValueError")
""",
                hint="Asegura al menos 1 clip base con `max(1, round(...))` y multiplica por `1 + idiomas_extra`.",
            ),
            quiz(
                "ed-ra-q1",
                "Cuándo evitar aplicar Lip-Sync en un doblaje",
                SK_VIDEO,
                "Estás doblando un video de YouTube de inglés a español con sincronización labial (Lip-Sync). ¿En qué momento conviene cubrir con B-roll o diapositivas en lugar de forzar el Lip-Sync?",
                [
                    "Cuando el hablante está bien iluminado mirando directo a cámara",
                    "Cuando una mano, taza o micrófono cruza frente a la boca, o el hablante está de perfil extremo",
                    "Siempre que haya música instrumental en una pista separada",
                    "En el primer segundo del video aunque el rostro esté limpio",
                ],
                1,
                "Las oclusiones sobre la boca (manos, micrófonos) y los perfiles extremos generan borrosidad evidente en el Lip-Sync; un corte a B-roll lo resuelve con limpieza.",
            ),
            quiz(
                "ed-ra-q2",
                "El fallo más común en repurposing automático de podcasts",
                SK_VIDEO,
                "¿Por qué muchos clips extraídos automáticamente de un podcast tienen muy baja retención en Reels y TikTok?",
                [
                    "Porque están grabados en resolución 1080p en lugar de 8K",
                    "Porque empiezan a mitad de una conversación sin gancho ni contexto en los primeros 2 segundos y dejan errores en los subtítulos automáticos",
                    "Porque duran menos de 60 segundos",
                    "Porque usan reencuadre vertical 9:16",
                ],
                1,
                "La IA acelera la selección, pero el editor debe colocar un gancho claro al inicio, limpiar silencios y corregir manualmente los subtítulos.",
            ),
            checklist(
                "ed-ra-chk1",
                "Pipeline de repurposing + localización multilingüe",
                SK_VIDEO,
                "Aplica este flujo sobre una charla, entrevista o video propio de al menos 10 minutos:",
                [
                    "Transcribe el video (Whisper / Descript / CapCut) y selecciona 3 fragmentos con idea completa y cierre fuerte",
                    "Reencuadra a 9:16 asegurando seguimiento suave del rostro o pantalla dividida si hay dos personas",
                    "Coloca el gancho editorial en los primeros 2 segundos y revisa al 100 % la ortografía de los subtítulos",
                    "Separa o silencia la música antes de doblar uno de los clips a un segundo idioma (HeyGen o ElevenLabs Dubbing)",
                    "Revisa la traducción cultural (modismos y duración de frases) y cubre con B-roll cualquier tramo donde el Lip-Sync flaquee",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-postproduccion",
        "title": "Postproducción profesional: montaje, audio, color y limpieza de artefactos",
        "summary": "Ritmo de corte, mezcla de audio en 3 capas (-14 LUFS), igualación de color y grano unificador, y soluciones prácticas contra flickering y morphing.",
        "hours": 3,
        "theory": "Ver teoria/ed-postproduccion.md",
        "exercises": [
            py(
                "ed-pp-py1",
                "Estimador de peso de exportación de video (MB)",
                SK_POST,
                "Escribe `estimar_tamano_exportacion(duracion_seg, bitrate_video_mbps=12.0, bitrate_audio_kbps=192)` "
                "que calcule el tamaño aproximado en megabytes (MB) usando la fórmula "
                "`((bitrate_video_mbps * 1000 + bitrate_audio_kbps) * duracion_seg) / 8000` redondeado a 2 decimales. "
                "Lanza `ValueError` si algún parámetro es `<= 0`.",
                starter="""
def estimar_tamano_exportacion(duracion_seg, bitrate_video_mbps=12.0, bitrate_audio_kbps=192):
    # tu código aquí
    pass
""",
                solution="""
def estimar_tamano_exportacion(duracion_seg, bitrate_video_mbps=12.0, bitrate_audio_kbps=192):
    if duracion_seg <= 0 or bitrate_video_mbps <= 0 or bitrate_audio_kbps <= 0:
        raise ValueError("Todos los parametros deben ser positivos")
    mb = ((bitrate_video_mbps * 1000.0 + bitrate_audio_kbps) * duracion_seg) / 8000.0
    return round(mb, 2)
""",
                tests="""
assert estimar_tamano_exportacion(60, 12.0, 192) == 91.44
assert estimar_tamano_exportacion(30, 16.0, 256) == 60.96
try:
    estimar_tamano_exportacion(0, 12.0, 192)
except ValueError:
    pass
else:
    raise AssertionError("duracion_seg <= 0 debe lanzar ValueError")
""",
                hint="Convierte `bitrate_video_mbps` a kbps multiplicando por 1000, suma el audio, multiplica por segundos y divide entre 8000.",
            ),
            quiz(
                "ed-pp-q1",
                "Mezcla de audio en 3 capas para redes y clientes",
                SK_POST,
                "En una mezcla profesional de video vertical con locución, efectos de sonido (SFX) y música de fondo, ¿cuál relación de niveles mantiene la voz cristalina en altavoces de teléfono?",
                [
                    "Música a -6 dB y voz a -20 dB para que suene cinematográfico",
                    "Voz protagonista (picos -6 a -3 dB, ~-14 LUFS integrado), SFX sutiles (-18 a -12 dB) y música debajo (-24 a -18 dB)",
                    "Las tres capas exactamente al mismo volumen (0 dB)",
                    "Eliminar completamente los SFX y subir el limitador a +6 dB",
                ],
                1,
                "Separar niveles en 3 capas con la voz claramente al frente y música controlada asegura inteligibilidad tanto en audífonos como en teléfonos.",
            ),
            quiz(
                "ed-pp-q2",
                "Cómo unificar clips de distintos modelos de IA en una misma pieza",
                SK_POST,
                "Combinaste 3 clips de Kling, 2 de Runway y 1 toma real de cámara, y cada plano se siente de un video distinto. ¿Qué combinación en postproducción unifica el resultado?",
                [
                    "Aplicar un LUT distinto al 100 % en cada clip",
                    "Igualar exposición/contraste/balance de blancos por clip, añadir una capa de ajuste con un LUT sutil (20–40 %) y un grano fino uniforme sobre todo el montaje",
                    "Bajar el bitrate de exportación a 1 Mbps para que todo se vea igual de borroso",
                    "Poner transiciones de giro 3D entre todos los planos",
                ],
                1,
                "La igualación primaria + capa de ajuste moderada + grano fino constante funde fuentes heterogéneas en una estética coherente.",
            ),
            checklist(
                "ed-pp-chk1",
                "Control de calidad de postproducción antes de exportar",
                SK_POST,
                "Verifica estos 6 puntos en tu línea de tiempo (DaVinci, Premiere o CapCut) antes de entregar cualquier video:",
                [
                    "Recorta el tramo final de cualquier clip IA que empiece a deformarse (*morphing*) y suaviza cortes con J-cuts/L-cuts",
                    "Aplica filtro paso alto (80 Hz), compresión suave y limitador (-1 dBTP) a la pista de voz",
                    "Añade al menos una capa sutil de ambiente/SFX para quitar la sensación de clip mudo",
                    "Iguala balance de blancos y contraste entre todos los planos antes de aplicar color global",
                    "Aplica grano sutil unificador (3–8 %) y revisa si algún plano necesita *Deflicker* o *tracking* de logo",
                    "Reproduce el export final (10–16 Mbps en 1080×1920) desde tu propio teléfono para validar audio, texto y fluidez",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-flujos-lote",
        "title": "Flujos avanzados y producción en lote (ComfyUI, APIs y Python/FFmpeg)",
        "summary": "Cuándo pasar a ComfyUI y APIs serverless (Fal.ai/Replicate), automatización con Python y FFmpeg, control de costos y revisión en lote.",
        "hours": 3,
        "theory": "Ver teoria/ed-flujos-lote.md",
        "exercises": [
            py(
                "ed-fl-py1",
                "Generador de comandos FFmpeg para adaptación multiformato",
                SK_NEGOCIO,
                "Escribe `generar_comando_ffmpeg(entrada, salida, ancho=1080, alto=1920, fps=30, crf=18)` que devuelva "
                "la lista de argumentos para `subprocess.run`: "
                "`['ffmpeg', '-i', entrada, '-vf', f'scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},fps={fps}', "
                "'-c:v', 'libx264', '-crf', str(crf), '-c:a', 'aac', '-b:a', '192k', salida]`. "
                "Lanza `ValueError` si `ancho <= 0`, `alto <= 0`, `fps <= 0` o `crf` no está en `[0, 51]`.",
                starter="""
def generar_comando_ffmpeg(entrada, salida, ancho=1080, alto=1920, fps=30, crf=18):
    # tu código aquí
    pass
""",
                solution="""
def generar_comando_ffmpeg(entrada, salida, ancho=1080, alto=1920, fps=30, crf=18):
    if ancho <= 0 or alto <= 0 or fps <= 0 or not (0 <= crf <= 51):
        raise ValueError("Parametros de FFmpeg invalidos")
    vf = f"scale={ancho}:{alto}:force_original_aspect_ratio=increase,crop={ancho}:{alto},fps={fps}"
    return [
        "ffmpeg", "-i", entrada,
        "-vf", vf,
        "-c:v", "libx264", "-crf", str(crf),
        "-c:a", "aac", "-b:a", "192k",
        salida,
    ]
""",
                tests="""
cmd = generar_comando_ffmpeg("in.mp4", "out.mp4", 1080, 1920, 30, 18)
assert cmd == [
    "ffmpeg", "-i", "in.mp4",
    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
    "-c:v", "libx264", "-crf", "18",
    "-c:a", "aac", "-b:a", "192k",
    "out.mp4",
], f"Obtuve {cmd}"
try:
    generar_comando_ffmpeg("a.mp4", "b.mp4", crf=60)
except ValueError:
    pass
else:
    raise AssertionError("crf > 51 debe lanzar ValueError")
""",
                hint="Valida los rangos numéricos primero y devuelve los argumentos como lista de strings.",
            ),
            quiz(
                "ed-fl-q1",
                "Regla de oro antes de automatizar un flujo creativo en lote",
                SK_NEGOCIO,
                "Un cliente te encarga 120 imágenes de catálogo usando APIs de Flux/ComfyUI. ¿Qué debes hacer ANTES de lanzar el script sobre los 120 SKUs?",
                [
                    "Lanzar las 120 llamadas en paralelo sin límite para ahorrar tiempo",
                    "Validar la calidad del prompt y la iluminación en un lote piloto pequeño (n=3–5), medir el costo por pieza y fijar un tope de gasto",
                    "Evitar revisar las salidas porque la API garantiza 0 artefactos",
                    "Cobrar estrictamente por hora para ganar menos cuando automatices",
                ],
                1,
                "Validar en un piloto pequeño evita quemar presupuesto de API multiplicando un error de prompt o máscara por 120.",
            ),
            quiz(
                "ed-fl-q2",
                "Ventaja de Python + FFmpeg para agencias de anuncios",
                SK_NEGOCIO,
                "¿Qué tarea repetitiva de edición de video se beneficia más de automatizarse con Python y FFmpeg?",
                [
                    "Decidir la dirección artística emocional de un documental",
                    "Concatenar variaciones modulares (3 hooks × 2 cuerpos), normalizar audio a -14 LUFS y exportar versiones 9:16 y 4:5 con nomenclatura limpia",
                    "Reemplazar por completo la revisión humana de calidad",
                    "Pintar a mano reflejos complejos en vidrio",
                ],
                1,
                "FFmpeg brilla en tareas deterministas y repetitivas (recortes multiformato, normalización, concatenación y marcas de agua de borrador).",
            ),
            checklist(
                "ed-fl-chk1",
                "Monta tu primer mini-pipeline en lote",
                SK_NEGOCIO,
                "Construye una automatización simple y verificable para tu propio flujo de trabajo:",
                [
                    "Define una convención de nombres limpia (`cliente_campana_variante_formato_v1.mp4`)",
                    "Crea un script en Python que convierta una carpeta de clips con FFmpeg a 9:16 (1080×1920, 30 fps) y normalice audio",
                    "Añade una opción de marca de agua 'PREVIEW' para enviar borradores seguros antes de la aprobación final",
                    "Si usas APIs (Fal.ai/Replicate/ElevenLabs), registra el costo por llamada en un CSV y prueba primero con 3 elementos",
                    "Genera una hoja de contacto o revisión visual completa (*Human-in-the-Loop*) antes de marcar el lote como entregado",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-upwork-portafolio",
        "title": "Empaquetar, cotizar y conseguir clientes en Upwork y redes",
        "summary": "Servicios empaquetados (productized), cálculo de precios incluyendo créditos IA y comisiones, portafolio spec Antes/Después y propuestas ganadoras.",
        "hours": 3,
        "theory": "Ver teoria/ed-upwork-portafolio.md",
        "exercises": [
            py(
                "ed-up-py1",
                "Calculadora de cotización rentable para Upwork",
                SK_NEGOCIO,
                "Escribe `cotizar_paquete_upwork(horas, tarifa_hora, costo_creditos_ia, comision_upwork_pct=0.10, margen_extra_pct=0.15)` "
                "que calcule `costo_base = horas * tarifa_hora + costo_creditos_ia`, "
                "`neto_objetivo = costo_base * (1 + margen_extra_pct)` y el `precio_cliente` necesario para que, "
                "tras descontar la comisión de Upwork (`precio_cliente * (1 - comision_upwork_pct)`), te quede `neto_objetivo`. "
                "Devuelve `{'costo_base': ..., 'neto_objetivo': ..., 'precio_cliente': ...}` redondeado a 2 decimales. "
                "Lanza `ValueError` si algún monto es negativo o `comision_upwork_pct` no está en `[0, 0.5)`.",
                starter="""
def cotizar_paquete_upwork(horas, tarifa_hora, costo_creditos_ia, comision_upwork_pct=0.10, margen_extra_pct=0.15):
    # tu código aquí
    pass
""",
                solution="""
def cotizar_paquete_upwork(horas, tarifa_hora, costo_creditos_ia, comision_upwork_pct=0.10, margen_extra_pct=0.15):
    if min(horas, tarifa_hora, costo_creditos_ia, margen_extra_pct) < 0 or not (0 <= comision_upwork_pct < 0.5):
        raise ValueError("Parametros invalidos")
    costo_base = horas * tarifa_hora + costo_creditos_ia
    neto_objetivo = costo_base * (1.0 + margen_extra_pct)
    precio_cliente = neto_objetivo / (1.0 - comision_upwork_pct)
    return {
        "costo_base": round(costo_base, 2),
        "neto_objetivo": round(neto_objetivo, 2),
        "precio_cliente": round(precio_cliente, 2),
    }
""",
                tests="""
r = cotizar_paquete_upwork(8, 30, 30, comision_upwork_pct=0.10, margen_extra_pct=0.15)
assert r == {"costo_base": 270.0, "neto_objetivo": 310.5, "precio_cliente": 345.0}, f"Obtuve {r}"
try:
    cotizar_paquete_upwork(5, 25, 10, comision_upwork_pct=0.6)
except ValueError:
    pass
else:
    raise AssertionError("comision_upwork_pct >= 0.5 debe lanzar ValueError")
""",
                hint="Para cubrir la comisión de Upwork sin perder margen, divide `neto_objetivo` entre `(1 - comision_upwork_pct)`.",
            ),
            quiz(
                "ed-up-q1",
                "Cómo destacar en las primeras 2 líneas de una propuesta en Upwork",
                SK_NEGOCIO,
                "Un dueño de marca Shopify publica una oferta pidiendo 10 fotos lifestyle para sus termos. ¿Cuál apertura tiene mayor probabilidad de recibir respuesta?",
                [
                    "Dear Hiring Manager, I am a passionate AI artist with 5 years of experience in many tools...",
                    "Vi tu tienda de termos: mantengo el 100 % de tu etiqueta intacta con máscaras en Photoshop y genero los 10 entornos lifestyle en 48 h. Aquí tienes 2 antes/después de botellas similares: [enlace]",
                    "Hola, puedo hacerlo muy barato, dime cuánto pagas",
                    "Adjunto mi portafolio de 40 imágenes de ciencia ficción y retratos anime",
                ],
                1,
                "Hablar directamente del producto del cliente, resolver su mayor miedo (la etiqueta) y enlazar muestras del mismo nicho te separa del 90 % de propuestas genéricas.",
            ),
            quiz(
                "ed-up-q2",
                "Cómo proteger tu tiempo frente a cambios infinitos",
                SK_NEGOCIO,
                "¿Qué cláusula es imprescindible acordar por escrito antes de iniciar un proyecto de edición visual con IA?",
                [
                    "Ofrecer revisiones ilimitadas de concepto y guion para parecer más amable",
                    "Definir entregables exactos (formato, cantidad, resolución), incluir hasta 2 rondas de ajustes menores y cotizar aparte cambios de guion o concepto",
                    "Empezar a producir los 15 videos antes de financiar el primer Milestone en Upwork",
                    "No mencionar nunca qué herramientas se usarán ni pedir permiso para clonar voces",
                ],
                1,
                "Un alcance cerrado con rondas de revisión limitadas e hitos financiados evita el *scope creep* y mantiene el proyecto rentable.",
            ),
            checklist(
                "ed-up-chk1",
                "Lanza tu oferta y portafolio listo para vender",
                SK_NEGOCIO,
                "Prepara tus activos comerciales antes de enviar tus primeras 10 propuestas o publicar en redes:",
                [
                    "Elige 1 o 2 nichos principales (ej. E-commerce, Real Estate, AI UGC o Repurposing) y define 2 paquetes de precio fijo",
                    "Crea 3 piezas *spec* de Antes/Después (o un Showreel de 30 s) enfocadas exclusivamente en ese nicho",
                    "Calcula tu hoja de costos incluyendo horas reales, 2 rondas de revisión, créditos de IA y comisión de Upwork",
                    "Redacta una plantilla corta de propuesta (problema del cliente + 2 enlaces relevantes + micro-plan en 3 pasos)",
                    "Publica un Reel o carrusel *Behind the Scenes* mostrando tu proceso híbrido paso a paso para atraer clientes orgánicos",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "ed-proyecto-portafolio",
        "title": "Proyecto Integrador: Kit de Redes Propias + Portafolio Vendible",
        "summary": "Proyecto guiado en 5 fases para terminar con tu sistema de marca personal en Figma, 3 fotos híbridas Antes/Después, 2 videos editados, script FFmpeg y Showreel de 30 s.",
        "hours": 8,
        "theory": "Ver teoria/ed-proyecto-portafolio.md",
        "exercises": [
            checklist(
                "ed-proj-chk1",
                "Entregables verificados del Proyecto Integrador",
                SK_NEGOCIO,
                "Marca cada fase al completarla y revisarla en tu teléfono:",
                [
                    "Fase 0: Guía de dirección de arte de 1 página (paleta de 3 colores, 2 tipografías, nicho comercial y carpetas estándar)",
                    "Fase 1: Plantillas maestras en Figma (portada + carrusel) y 1 carrusel educativo de 6 láminas aprobado con la prueba del 10 %",
                    "Fase 2: 3 fotos híbridas (E-commerce con etiqueta 100 % intacta o Real Estate fiel) + comparativa visual Antes/Después",
                    "Fase 3 (Video 1): Demo Tech / Reel propio de 30–45 s (9:16) con UI legible, zooms suaves, subtítulos revisados y audio a -14 LUFS",
                    "Fase 3 (Video 2): Pieza comercial vendible (pack AI UGC con 2 hooks o mini-comercial I2V de 6 planos con diseño sonoro)",
                    "Fase 4: Script Python + FFmpeg (normalización -14 LUFS + marca de agua PREVIEW), Showreel de 25–30 s y 2 paquetes cotizados",
                ],
            ),
        ],
    },
]
