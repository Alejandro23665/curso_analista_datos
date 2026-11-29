"""Bloques C (de la audiencia a los clientes) y D (medir, iterar y el reto de 30 días) del área de marketing."""
from ..._helpers import checklist, py, quiz

SK_REDES = "Marketing: redes sociales"
SK_CONTENIDO = "Marketing: contenido"
SK_DIVULGAR = "Marketing: divulgación"
SK_METRICAS = "Marketing: métricas"
SK_CONVERSION = "Marketing: conversión y clientes"

_PENDIENTE = "Capítulo en preparación. " * 60

TOPICS = [
    # ------------------------------------------------------------------------------------------ bloque C
    {
        "slug": "mk-perfil-embudo",
        "title": "Perfil que convierte y embudo simple en redes",
        "summary": "Transforma tu biografía, enlace y vídeos fijados en una página de aterrizaje conectada a un embudo sencillo de 4 pasos.",
        "hours": 3,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mkpe-tasas", "Tasas de paso de un embudo simple", SK_METRICAS,
                "Escribe `tasas_embudo(vistas, visitas_perfil, dms, clientes)` que devuelva un diccionario con tres porcentajes "
                "redondeados a 2 decimales:\n\n"
                "- `'perfil_pct'`: porcentaje de `vistas` que visitaron el perfil,\n"
                "- `'dm_pct'`: porcentaje de `visitas_perfil` que escribieron un DM,\n"
                "- `'cierre_pct'`: porcentaje de `dms` que se convirtieron en clientes.\n\n"
                "Si el denominador de alguna etapa es `0`, esa tasa debe ser `0.0`.",
                """
def tasas_embudo(vistas, visitas_perfil, dms, clientes):
    pass
""",
                """
def tasas_embudo(vistas, visitas_perfil, dms, clientes):
    perfil_pct = round(visitas_perfil / vistas * 100, 2) if vistas else 0.0
    dm_pct = round(dms / visitas_perfil * 100, 2) if visitas_perfil else 0.0
    cierre_pct = round(clientes / dms * 100, 2) if dms else 0.0
    return {
        "perfil_pct": perfil_pct,
        "dm_pct": dm_pct,
        "cierre_pct": cierre_pct,
    }
""",
                """
assert tasas_embudo(10000, 300, 30, 3) == {"perfil_pct": 3.0, "dm_pct": 10.0, "cierre_pct": 10.0}
assert tasas_embudo(0, 0, 0, 0) == {"perfil_pct": 0.0, "dm_pct": 0.0, "cierre_pct": 0.0}
assert tasas_embudo(5000, 125, 0, 0) == {"perfil_pct": 2.5, "dm_pct": 0.0, "cierre_pct": 0.0}
assert tasas_embudo(3000, 100, 7, 1) == {"perfil_pct": 3.33, "dm_pct": 7.0, "cierre_pct": 14.29}
""",
            ),
            quiz(
                "mkpe-quiz-bio", "La biografía que convierte", SK_CONVERSION,
                "Eres desarrollador freelance de automatizaciones con IA para clínicas. ¿Qué biografía explica mejor tu propuesta en 3 segundos?",
                [
                    "Apasionado de la tecnología, la IA y el emprendimiento 🚀",
                    "Automatizo citas y atención por WhatsApp con IA para clínicas · +8 bots activos · Escríbeme «CITA» por DM",
                    "Ingeniero de software | Python | Docker | SQL | FastAPI | AWS",
                    "Bienvenidos a mi perfil, aquí subo un poco de todo sobre el futuro digital",
                ],
                1,
                "Una bio orientada a conversión deja claro qué problema resuelves, para quién, alguna señal de credibilidad y un único siguiente paso concreto.",
            ),
            quiz(
                "mkpe-quiz-enlaces", "Cuántos enlaces poner en el perfil", SK_CONVERSION,
                "¿Por qué suele convertir mejor tener un solo enlace principal en tu biografía que una página con ocho botones distintos?",
                [
                    "Porque Instagram penaliza los enlaces externos múltiples",
                    "Porque reduce la parálisis por elección y dirige toda la atención al objetivo prioritario de tu embudo",
                    "Porque los enlaces largos no cargan en móvil",
                    "Porque solo puedes medir clics si hay un único enlace",
                ],
                1,
                "Cuantas más opciones das a alguien que acaba de conocerte, más probable es que cierre la ventana sin elegir ninguna.",
            ),
            checklist(
                "mkpe-check-perfil", "Audita tu perfil en 15 minutos", SK_CONVERSION,
                "Revisa tu perfil de Instagram o TikTok como si fueras un cliente potencial que llega por primera vez.",
                [
                    "Mi nombre visible incluye mi especialidad (por ejemplo, «Nombre · Automatización IA»)",
                    "La primera línea de mi bio dice qué problema resuelvo y para quién",
                    "Incluyo una señal real de credibilidad (proyectos, clientes o producto en construcción)",
                    "Tengo una sola llamada a la acción clara y un único enlace principal",
                    "Definí o fijé 3 piezas clave: quién soy, una demo práctica y cómo trabajar conmigo",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "mk-lead-magnet",
        "title": "Lead magnets, comentarios clave y captación por DM",
        "summary": "Crea recursos gratuitos rápidos que filtren a tu cliente ideal y usa comentarios clave para abrir conversaciones sin fricción.",
        "hours": 3,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mklm-comentarios", "Detectar comentarios clave únicos", SK_CONVERSION,
                "Escribe `filtrar_comentarios_clave(comentarios, palabra_clave)`. `comentarios` es una lista de diccionarios con "
                "`'usuario'` y `'texto'`. Devuelve una lista con los nombres de usuario **sin repetir** (manteniendo el orden en que "
                "aparecen) cuyo `'texto'` contenga `palabra_clave` sin distinguir mayúsculas ni minúsculas (ignora espacios sobrantes "
                "alrededor de `palabra_clave`).",
                """
def filtrar_comentarios_clave(comentarios, palabra_clave):
    pass
""",
                """
def filtrar_comentarios_clave(comentarios, palabra_clave):
    clave = palabra_clave.strip().lower()
    vistos = set()
    resultado = []
    for item in comentarios:
        if clave and clave in item["texto"].lower():
            usuario = item["usuario"]
            if usuario not in vistos:
                vistos.add(usuario)
                resultado.append(usuario)
    return resultado
""",
                """
datos = [
    {"usuario": "@ana", "texto": "Quiero el AGENTE porfa"},
    {"usuario": "@luis", "texto": "Buenísimo el vídeo"},
    {"usuario": "@ana", "texto": "agente!!"},
    {"usuario": "@sofia", "texto": "Me interesa mucho el agente de facturas"},
]
assert filtrar_comentarios_clave(datos, " AGENTE ") == ["@ana", "@sofia"]
assert filtrar_comentarios_clave([], "BOT") == []
assert filtrar_comentarios_clave([{"usuario": "@pedro", "texto": "Hola"}], "BOT") == []
""",
            ),
            quiz(
                "mklm-quiz-recurso", "Elegir el mejor lead magnet", SK_CONVERSION,
                "Vendes sistemas de automatización de soporte con IA para agencias y pymes. ¿Qué lead magnet filtrará mejor a posibles clientes?",
                [
                    "Un PDF con 150 herramientas gratuitas de IA para todo tipo de tareas",
                    "Una guía de 1 página + plantilla de flujo para automatizar respuestas frecuentes de clientes en 15 minutos",
                    "Un libro de 90 páginas sobre la historia de las redes neuronales",
                    "Un sorteo de una suscripción mensual a una herramienta de diseño",
                ],
                1,
                "Un recurso rápido y directamente ligado al problema que resuelves atrae a personas con esa necesidad real y filtra a los meros curiosos.",
            ),
            quiz(
                "mklm-quiz-dm", "Qué hacer al entregar el recurso", SK_CONVERSION,
                "Alguien comenta tu palabra clave y le envías el enlace al lead magnet por DM. ¿Cuál es el mejor siguiente paso en ese mismo intercambio?",
                [
                    "Enviar inmediatamente tu tarifa de 2 500 € y pedirle que pague hoy",
                    "No escribir nada más para no molestar",
                    "Hacer una pregunta breve y abierta de contexto, como si lo está mirando para su propio negocio o para un cliente",
                    "Mandarle cinco audios de tres minutos explicando toda tu trayectoria",
                ],
                2,
                "Una pregunta ligera tras entregar valor abre una conversación natural y te permite descubrir si existe una necesidad real.",
            ),
            checklist(
                "mklm-check-magnet", "Lanza tu primer lead magnet", SK_CONVERSION,
                "Diseña y publica un recurso gratuito mínimo viable conectado a un comentario clave.",
                [
                    "Elegí un problema concreto de mi cliente ideal que se entiende o aplica en menos de 10 minutos",
                    "Preparé el recurso en un formato sencillo (Notion, Google Drive, plantilla o checklist)",
                    "Comprobé que el enlace se abre bien desde el móvil sin pedir permisos extra",
                    "Definí una palabra clave corta y fácil de escribir para los comentarios",
                    "Redacté el mensaje de entrega por DM más una pregunta natural de contexto",
                    "Publiqué al menos un vídeo o carrusel invitando a comentar esa palabra",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "mk-dm-llamada",
        "title": "De la conversación por DM a la llamada de diagnóstico",
        "summary": "Cualifica leads con conversaciones naturales por mensaje directo, agenda llamadas de diagnóstico sin presión y haz seguimiento profesional.",
        "hours": 3,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mkdm-cualificar", "Cualificar un lead antes de la llamada", SK_CONVERSION,
                "Escribe `cualificar_lead(lead)` donde `lead` es un diccionario con tres booleanos: `problema_urgente`, `es_decisor` y "
                "`encaje_tecnico`. Devuelve:\n\n"
                "- `'agendar'` si los tres son `True`,\n"
                "- `'nutrir'` si `encaje_tecnico` es `True` y exactamente uno de los otros dos es `True`,\n"
                "- `'descartar'` en cualquier otro caso.",
                """
def cualificar_lead(lead):
    pass
""",
                """
def cualificar_lead(lead):
    urgente = bool(lead.get("problema_urgente"))
    decisor = bool(lead.get("es_decisor"))
    encaje = bool(lead.get("encaje_tecnico"))
    if encaje and urgente and decisor:
        return "agendar"
    if encaje and (urgente or decisor):
        return "nutrir"
    return "descartar"
""",
                """
assert cualificar_lead({"problema_urgente": True, "es_decisor": True, "encaje_tecnico": True}) == "agendar"
assert cualificar_lead({"problema_urgente": True, "es_decisor": False, "encaje_tecnico": True}) == "nutrir"
assert cualificar_lead({"problema_urgente": False, "es_decisor": True, "encaje_tecnico": True}) == "nutrir"
assert cualificar_lead({"problema_urgente": True, "es_decisor": True, "encaje_tecnico": False}) == "descartar"
assert cualificar_lead({"problema_urgente": False, "es_decisor": False, "encaje_tecnico": True}) == "descartar"
""",
            ),
            quiz(
                "mkdm-quiz-objetivo", "El objetivo real del DM", SK_CONVERSION,
                "En servicios técnicos de IA o software B2B, ¿cuál es el objetivo principal de la conversación por mensaje directo?",
                [
                    "Explicar toda la arquitectura técnica y cerrar el pago directamente en el chat",
                    "Confirmar si existe un problema real que sabes resolver y proponer una breve llamada de diagnóstico",
                    "Enviar tu currículum completo en el primer mensaje",
                    "Conseguir que el usuario comparta tus publicaciones con sus amigos",
                ],
                1,
                "El DM sirve para cualificar encaje y reducir fricción hacia una llamada breve, donde se pueden entender matices y resolver dudas con claridad.",
            ),
            quiz(
                "mkdm-quiz-llamada", "Cómo conducir la llamada de diagnóstico", SK_CONVERSION,
                "Tienes una llamada de diagnóstico de 25 minutos con el dueño de una empresa interesado en automatizar sus reportes. ¿Qué enfoque funciona mejor?",
                [
                    "Dedicar 20 minutos a presentar diapositivas sobre tu experiencia y las librerías que dominas",
                    "Dedicar la mayor parte del tiempo a preguntar por su proceso actual, resumir el problema y proponer un camino claro sin jerga innecesaria",
                    "Dar un precio cerrado en el minuto 2 para ahorrar tiempo",
                    "Improvisar sin agenda y esperar a que el cliente dirija toda la reunión",
                ],
                1,
                "Escuchar primero te permite diagnosticar bien el impacto real y presentar una propuesta alineada con resultados de negocio, no con jerga técnica.",
            ),
            checklist(
                "mkdm-check-dm", "Guion operativo de DM y llamada", SK_CONVERSION,
                "Prepara tu flujo básico antes de recibir tus primeros leads por mensaje directo.",
                [
                    "Escribí 3 preguntas cortas para entender situación actual, dolor y objetivo por DM",
                    "Definí mis 3 criterios mínimos de cualificación antes de ofrecer una llamada",
                    "Tengo listo un enlace de calendario o la costumbre de proponer dos horarios concretos",
                    "Preparé una guía de 1 página para conducir una llamada de diagnóstico de 20–30 minutos",
                    "Redacté 2 mensajes breves de seguimiento profesional (día +2 y día +7) sin sonar agresivo",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "mk-oferta-prueba",
        "title": "Casos de estudio, prueba social y tu primera oferta",
        "summary": "Empaqueta una oferta productizada con resultado claro y genera prueba social honesta incluso antes de tener muchos clientes.",
        "hours": 3,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mkop-ahorro", "Calcular ahorro y ROI de una oferta", SK_METRICAS,
                "Escribe `resumen_roi(horas_semanales, coste_hora, precio_proyecto, semanas=12)` para cuantificar el impacto de una "
                "automatización. Devuelve una tupla `(ahorro_total, beneficio_neto, roi_pct)` donde:\n\n"
                "- `ahorro_total = horas_semanales * coste_hora * semanas`,\n"
                "- `beneficio_neto = ahorro_total - precio_proyecto`,\n"
                "- `roi_pct = round(beneficio_neto / precio_proyecto * 100, 1)` (si `precio_proyecto <= 0`, devuelve `0.0` como `roi_pct`).",
                """
def resumen_roi(horas_semanales, coste_hora, precio_proyecto, semanas=12):
    pass
""",
                """
def resumen_roi(horas_semanales, coste_hora, precio_proyecto, semanas=12):
    ahorro_total = horas_semanales * coste_hora * semanas
    beneficio_neto = ahorro_total - precio_proyecto
    roi_pct = round(beneficio_neto / precio_proyecto * 100, 1) if precio_proyecto > 0 else 0.0
    return (ahorro_total, beneficio_neto, roi_pct)
""",
                """
assert resumen_roi(10, 25, 1500, semanas=12) == (3000, 1500, 100.0)
assert resumen_roi(5, 20, 1500, semanas=12) == (1200, -300, -20.0)
assert resumen_roi(8, 30, 0, semanas=10) == (2400, 2400, 0.0)
assert resumen_roi(6, 20, 1000, semanas=10) == (1200, 200, 20.0)
""",
            ),
            quiz(
                "mkop-quiz-oferta", "Oferta productizada frente a horas sueltas", SK_CONVERSION,
                "¿Cuál de estas propuestas reduce mejor la incertidumbre de un primer cliente?",
                [
                    "«Cobro 40 €/hora para programar lo que necesites con inteligencia artificial»",
                    "«En 14 días implemento un asistente de WhatsApp conectado a tu catálogo y calendario por 1 200 €, pago 50/50 y 15 días de soporte»",
                    "«Hago proyectos de IA a medida, dime tu presupuesto y lo vemos»",
                    "«Soy desarrollador full-stack con experiencia en Python y APIs»",
                ],
                1,
                "Una oferta productizada deja claros el entregable, el plazo, el precio y la reducción de riesgo, facilitando la decisión de compra.",
            ),
            quiz(
                "mkop-quiz-sin-clientes", "Prueba social cuando empiezas de cero", SK_CONVERSION,
                "Aún no tienes clientes pagados de automatización con IA. ¿Cuál es la forma más honesta y efectiva de crear tu primer caso de estudio?",
                [
                    "Inventar el nombre de una empresa y publicar métricas estimadas como si fueran reales",
                    "Esperar seis meses sin publicar ofertas hasta conseguir clientes por recomendación",
                    "Construir un prototipo funcional documentado o hacer 1–2 pilotos a precio reducido a cambio de datos reales y testimonio",
                    "Copiar casos de éxito de otras agencias cambiando los colores",
                ],
                2,
                "Los prototipos reales bien medidos y los proyectos piloto honestos demuestran tu capacidad de ejecución sin comprometer tu credibilidad.",
            ),
            checklist(
                "mkop-check-oferta", "Empaqueta tu primera oferta y caso", SK_CONVERSION,
                "Define una oferta concreta y una pieza de prueba verificable antes de salir a vender.",
                [
                    "Definí a qué tipo de cliente concreto va dirigida mi primera oferta",
                    "Escribí en una frase el resultado medible, el entregable y el plazo cerrado",
                    "Incluí una condición de reducción de riesgo (hitos de pago, piloto o soporte inicial)",
                    "Documenté al menos una demo funcional o caso en 4 bloques: contexto, solución, resultado y CTA",
                    "Preparé una captura o vídeo corto enseñando el sistema funcionando en tiempo real",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------ bloque D
    {
        "slug": "mk-metricas-embudo",
        "title": "Métricas que importan: de vistas a ingresos",
        "summary": "Distingue métricas de vanidad de métricas de negocio, detecta el cuello de botella de tu embudo y mantén un tablero semanal simple.",
        "hours": 3,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mkme-cuello", "Detectar el cuello de botella del embudo", SK_METRICAS,
                "Escribe `cuello_de_botella(etapas)`. `etapas` es una lista de al menos dos tuplas `(nombre, cantidad)` en orden del "
                "embudo (por ejemplo `[('vistas', 10000), ('perfil', 300), ('dms', 15), ('llamadas', 6)]`). Calcula la tasa de paso "
                "`cantidad_siguiente / cantidad_actual` para cada par consecutivo (si `cantidad_actual == 0`, la tasa es `0.0`). "
                "Devuelve `(f'{origen} -> {destino}', round(tasa * 100, 1))` de la transición con **menor** tasa de paso; en caso de "
                "empate, la primera que aparezca.",
                """
def cuello_de_botella(etapas):
    pass
""",
                """
def cuello_de_botella(etapas):
    peor_nombre = ""
    peor_tasa = None
    for (origen, cant_a), (destino, cant_b) in zip(etapas, etapas[1:]):
        tasa = (cant_b / cant_a) if cant_a else 0.0
        if peor_tasa is None or tasa < peor_tasa:
            peor_tasa = tasa
            peor_nombre = f"{origen} -> {destino}"
    return (peor_nombre, round(peor_tasa * 100, 1))
""",
                """
embudo = [("vistas", 10000), ("perfil", 400), ("dms", 8), ("llamadas", 4)]
assert cuello_de_botella(embudo) == ("perfil -> dms", 2.0)
embudo_cero = [("vistas", 5000), ("perfil", 0), ("dms", 0)]
assert cuello_de_botella(embudo_cero) == ("vistas -> perfil", 0.0)
empate = [("a", 100), ("b", 10), ("c", 1)]
assert cuello_de_botella(empate) == ("a -> b", 10.0)
""",
            ),
            quiz(
                "mkme-quiz-vanidad", "Métricas de vanidad frente a negocio", SK_METRICAS,
                "El vídeo A tuvo 90 000 vistas, 4 000 «me gusta» y 0 DMs. El vídeo B tuvo 3 200 vistas, 95 guardados, 11 DMs cualificados y 2 llamadas. ¿Cuál aportó más a tu negocio?",
                [
                    "El vídeo A porque generó mucho más alcance bruto",
                    "El vídeo B porque atrajo a audiencia con intención real y movió el embudo hacia clientes",
                    "Ambos igual, porque las vistas siempre se convierten en ventas después",
                    "Ninguno, porque ambos tuvieron menos de 100 000 vistas",
                ],
                1,
                "Las vistas sin intención de compra son una métrica de vanidad; los guardados, DMs cualificados y llamadas están directamente ligados a ingresos.",
            ),
            quiz(
                "mkme-quiz-diagnostico", "Diagnosticar un cuello de botella", SK_METRICAS,
                "Tus vídeos consiguen 25 000 vistas al mes y 1 000 visitas al perfil (4 %), pero solo recibes 3 DMs (0,3 %). ¿Qué conviene ajustar primero?",
                [
                    "Comprar una cámara nueva para subir las visualizaciones",
                    "Revisar tu biografía, vídeos fijados, enlace y CTA/lead magnet para que quien entra al perfil sepa qué paso dar",
                    "Cambiar tu guion de llamada de diagnóstico",
                    "Subir tus precios al doble",
                ],
                1,
                "La atracción y el paso al perfil funcionan bien; el cuello de botella está justo entre la visita al perfil y el inicio de conversación.",
            ),
            checklist(
                "mkme-check-tablero", "Monta tu tablero semanal de 6 columnas", SK_METRICAS,
                "Crea una hoja de seguimiento sencilla que puedas actualizar en menos de 10 minutos cada viernes.",
                [
                    "Creé una hoja con 6 columnas por semana: piezas, vistas, visitas al perfil, DMs/leads, llamadas e ingresos",
                    "Anoté una columna extra para registrar de qué vídeo vino cada DM o llamada",
                    "Calculé mis tasas de paso de las últimas 2–4 semanas (o dejé listas las fórmulas)",
                    "Identifiqué cuál es hoy mi principal cuello de botella en el embudo",
                    "Bloqueé 10 minutos cada viernes en mi calendario para actualizar el tablero",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "mk-iteracion",
        "title": "Experimentación rápida: doblar lo que funciona",
        "summary": "Aplica la regla 70-20-10, prueba una sola variable por experimento y convierte cada tema ganador en múltiples piezas.",
        "hours": 2,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mkit-ganadores", "Identificar piezas ganadoras para doblar", SK_METRICAS,
                "Escribe `piezas_para_doblar(piezas, umbral=1.3)`. `piezas` es una lista de diccionarios con `'titulo'` y `'metrica'` "
                "(por ejemplo guardados o DMs). Calcula la media de `'metrica'` de todas las piezas y devuelve una lista con los "
                "`'titulo'` cuya `'metrica'` sea mayor o igual que `media * umbral`, ordenados de mayor a menor `'metrica'`. Si "
                "`piezas` está vacía, devuelve `[]`.",
                """
def piezas_para_doblar(piezas, umbral=1.3):
    pass
""",
                """
def piezas_para_doblar(piezas, umbral=1.3):
    if not piezas:
        return []
    media = sum(p["metrica"] for p in piezas) / len(piezas)
    corte = media * umbral
    ganadoras = [p for p in piezas if p["metrica"] >= corte]
    ganadoras.sort(key=lambda p: p["metrica"], reverse=True)
    return [p["titulo"] for p in ganadoras]
""",
                """
datos = [
    {"titulo": "Demo WhatsApp", "metrica": 40},
    {"titulo": "Noticia semanal", "metrica": 10},
    {"titulo": "Caso facturas", "metrica": 30},
    {"titulo": "Opinión general", "metrica": 20},
]
# media = 25, corte = 32.5 -> solo Demo WhatsApp
assert piezas_para_doblar(datos) == ["Demo WhatsApp"]
assert piezas_para_doblar(datos, umbral=1.2) == ["Demo WhatsApp", "Caso facturas"]
assert piezas_para_doblar([]) == []
""",
            ),
            quiz(
                "mkit-quiz-variable", "Diseñar un experimento limpio", SK_CONTENIDO,
                "Quieres comprobar si empezar tus demos de IA enseñando el resultado final mejora la retención. ¿Cuál es la mejor forma de probarlo?",
                [
                    "Cambiar a la vez el gancho, la duración, el horario, la música y el tema en un solo vídeo",
                    "Publicar 4 vídeos manteniendo formato y tema similares, cambiando solo el plano inicial para mostrar primero el resultado",
                    "Probarlo en un único vídeo y, si no se hace viral, descartarlo para siempre",
                    "Preguntar a dos amigos qué les parece sin publicar nada",
                ],
                1,
                "Aislar una sola variable en una muestra mínima de 3–4 piezas evita sacar conclusiones del ruido estadístico.",
            ),
            quiz(
                "mkit-quiz-doblar", "Cómo aprovechar un tema ganador", SK_CONTENIDO,
                "Un vídeo sobre «cómo automatizar facturas con Python» triplica tu media de guardados y trae 8 DMs. ¿Qué deberías hacer las próximas dos semanas?",
                [
                    "No volver a hablar de facturas en tres meses para no repetirte",
                    "Reempaquetar el tema en 3–4 ángulos distintos: errores comunes, objeción de privacidad, carrusel con arquitectura y demo real",
                    "Borrar tus otros vídeos para dejar solo ese",
                    "Cambiar completamente de nicho a diseño gráfico",
                ],
                1,
                "Tu audiencia solo ve una fracción de tus posts y los nuevos espectadores no vieron el original; doblar un ganador multiplica los resultados.",
            ),
            checklist(
                "mkit-check-iteracion", "Tu revisión de iteración semanal", SK_METRICAS,
                "Aplica un ciclo corto de 20 minutos tras tus últimas publicaciones para decidir qué repetir.",
                [
                    "Ordené mis últimas publicaciones por mi métrica prioritaria (retención, guardados o DMs)",
                    "Marqué las 2 mejores y las 2 peores y anoté qué tenían en común",
                    "Elegí 1 tema ganador para crear al menos 3 ángulos o formatos derivados",
                    "Definí 1 experimento concreto cambiando una sola variable para las próximas 4 piezas",
                    "Anoté 1 hábito o formato que voy a dejar de hacer esta semana",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "mk-reto-30-dias",
        "title": "Sistema y reto de 30 días publicando sin abandonar",
        "summary": "Sustituye la motivación por un sistema semanal de 3–4 horas por lotes, un plan B de bajo esfuerzo y un reto guiado de 30 días.",
        "hours": 3,
        "theory": _PENDIENTE,
        "exercises": [
            py(
                "mk30-racha", "Evaluar tu constancia en el reto", SK_METRICAS,
                "Escribe `resumen_reto(publicaciones_por_semana, meta_semanal=3)` donde `publicaciones_por_semana` es una lista de "
                "enteros con las piezas publicadas cada semana. Devuelve un diccionario con:\n\n"
                "- `'total'`: suma total de publicaciones,\n"
                "- `'semanas_cumplidas'`: cuántas semanas alcanzaron al menos `meta_semanal`,\n"
                "- `'racha_maxima'`: mayor número de semanas consecutivas cumpliendo `meta_semanal`,\n"
                "- `'completado'`: `True` si hay al menos 4 semanas registradas y `'total'` es al menos `meta_semanal * len(publicaciones_por_semana)`, `False` en caso contrario.",
                """
def resumen_reto(publicaciones_por_semana, meta_semanal=3):
    pass
""",
                """
def resumen_reto(publicaciones_por_semana, meta_semanal=3):
    total = sum(publicaciones_por_semana)
    cumplidas = 0
    racha_actual = 0
    racha_maxima = 0
    for n in publicaciones_por_semana:
        if n >= meta_semanal:
            cumplidas += 1
            racha_actual += 1
            if racha_actual > racha_maxima:
                racha_maxima = racha_actual
        else:
            racha_actual = 0
    completado = len(publicaciones_por_semana) >= 4 and total >= meta_semanal * len(publicaciones_por_semana)
    return {
        "total": total,
        "semanas_cumplidas": cumplidas,
        "racha_maxima": racha_maxima,
        "completado": completado,
    }
""",
                """
assert resumen_reto([4, 3, 2, 4]) == {
    "total": 13,
    "semanas_cumplidas": 3,
    "racha_maxima": 2,
    "completado": True,
}
assert resumen_reto([3, 3, 3]) == {
    "total": 9,
    "semanas_cumplidas": 3,
    "racha_maxima": 3,
    "completado": False,
}
assert resumen_reto([1, 2, 1, 2], meta_semanal=3) == {
    "total": 6,
    "semanas_cumplidas": 0,
    "racha_maxima": 0,
    "completado": False,
}
assert resumen_reto([]) == {
    "total": 0,
    "semanas_cumplidas": 0,
    "racha_maxima": 0,
    "completado": False,
}
""",
            ),
            quiz(
                "mk30-quiz-frecuencia", "Frecuencia sostenible frente a maratón", SK_REDES,
                "Trabajas a jornada completa desarrollando software y quieres empezar el reto de 30 días. ¿Qué plan tiene más probabilidades de éxito?",
                [
                    "Publicar 2 vídeos largos editados al día desde el lunes",
                    "Comprometerte a 3–4 piezas semanales producidas por lotes en bloques fijos y tener un Plan B para semanas complicadas",
                    "Publicar solo cuando te llegue la inspiración",
                    "Esperar a tener vacaciones para grabar 60 vídeos seguidos",
                ],
                1,
                "Un sistema acotado de 3–4 horas semanales con producción por lotes es repetible durante meses y evita el agotamiento de la semana 2.",
            ),
            quiz(
                "mk30-quiz-planb", "Cómo reaccionar en una semana caótica", SK_CONTENIDO,
                "Llevas dos semanas cumpliendo tu calendario, pero en la tercera surge una entrega urgente y casi no tienes tiempo. ¿Qué hace un sistema anti-abandono?",
                [
                    "Dejar de publicar todo el mes hasta que vuelva la calma",
                    "Activar tu Plan B de bajo esfuerzo (por ejemplo un carrusel sencillo o una demo corta de pantalla) para mantener el hábito sin quemarte",
                    "Pasar la madrugada grabando 5 vídeos complejos sin dormir",
                    "Borrar la cuenta y empezar otra más adelante",
                ],
                1,
                "El Plan B protege tu constancia y evita que una semana difícil rompa por completo el hábito construido.",
            ),
            checklist(
                "mk30-check-sistema", "Arranca tu reto de 30 días", SK_REDES,
                "Deja montado tu sistema semanal antes del día 1 para no depender de la fuerza de voluntad.",
                [
                    "Definí mi meta semanal realista (3 a 5 publicaciones por semana durante 4 semanas)",
                    "Bloqueé en mi calendario 3 sesiones fijas: guiones, grabación por lotes y edición/revisión",
                    "Creé un banco inicial con al menos 15 ideas reales de problemas, demos y preguntas de mi nicho",
                    "Definí mi Plan B de bajo esfuerzo para semanas con poco tiempo",
                    "Agendé el objetivo de cada semana del reto (base, lead magnet, prueba/DMs, iteración y oferta)",
                    "Me comprometí a completar los 30 días antes de juzgar los resultados",
                ],
            ),
        ],
    },
]
