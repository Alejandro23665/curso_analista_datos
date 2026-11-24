"""Área de interés: Ventas B2B Tech y Forward Deployed Engineering."""

from ..._helpers import checklist, py, quiz

SK_FDE = "Ventas: FDE y roles B2B"
SK_ICP = "Ventas: ICP y valor"
SK_REVOPS = "Ventas: MQL/SQL, Enablement y RevOps"
SK_PROSP = "Ventas: prospección"
SK_MEDD = "Ventas: Discovery y MEDDPICC"
SK_PRECIO = "Ventas: precios y ROI"
SK_DEMO = "Ventas: demos y propuestas"
SK_CIERRE = "Ventas: objeciones y cierre"
SK_SEG = "Ventas: seguimiento"
SK_EXP = "Ventas: retención y expansión"

AREA = {
    "slug": "ventas-b2b",
    "title": "Ventas B2B Tech y Forward Deployed Engineering",
    "order": 2,
    "description": "Ventas consultivas B2B a nivel profesional para perfiles técnicos: Forward Deployed Engineer, ICP, MQL vs. SQL, "
                   "Sales Enablement, Sales Ops vs. RevOps, prospección, MEDDPICC, precios por valor, demos, objeciones y expansión.",
    "blocks": [
        {
            "label": "A",
            "title": "El ecosistema de ventas tech y el perfil híbrido",
            "description": "Roles comerciales en tech (SDR, AE, SE, FDE, CS), ICP, mapa de decisores, MQL vs. SQL, Sales Enablement y RevOps.",
            "topics": ["vt-fde-roles", "vt-icp-valor", "vt-motor-ingresos"],
        },
        {
            "label": "B",
            "title": "Prospección y calificación Enterprise",
            "description": "Prospección basada en señales, llamadas de Discovery con SPIN y calificación rigurosa con MEDDIC / MEDDPICC.",
            "topics": ["vt-prospeccion", "vt-discovery-meddpicc"],
        },
        {
            "label": "C",
            "title": "Precio, demos técnicas, objeciones y cierre",
            "description": "Precios por valor y Business Case, demos estilo SE/FDE, propuestas con Mutual Action Plan, LAER y negociación Give–Get.",
            "topics": ["vt-precio-roi", "vt-demos-propuestas", "vt-objeciones-cierre"],
        },
        {
            "label": "D",
            "title": "Seguimiento, adopción y expansión",
            "description": "Seguimiento de valor, correo de cierre limpio, onboarding sin fricción, NRR, Land & Expand y sistema de referidos.",
            "topics": ["vt-seguimiento", "vt-expansion-retencion"],
        },
    ],
}

TOPICS = [
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-fde-roles",
        "title": "Ventas B2B modernas y el rol del Forward Deployed Engineer (FDE)",
        "summary": "Mapa de roles tech (SDR, AE, SE, FDE, CS), por qué explotó el FDE en IA, psicología de compra B2B y venta consultiva.",
        "hours": 3,
        "theory": "Ver teoria/vt-fde-roles.md",
        "exercises": [
            quiz(
                "vt-fde-q1",
                "Qué distingue al Forward Deployed Engineer (FDE)",
                SK_FDE,
                "¿Cuál describe con mayor precisión el trabajo diario de un Forward Deployed Engineer (FDE) en una empresa de IA B2B?",
                [
                    "Enviar correos masivos en frío y agendar reuniones para el equipo comercial",
                    "Sentarse con el cliente, diagnosticar su problema de negocio, construir/integrar el piloto en producción en su entorno real y asegurar adopción",
                    "Responder únicamente tickets de soporte de nivel 1 después de la venta",
                    "Diseñar campañas de anuncios en redes sociales para generar tráfico",
                ],
                1,
                "El FDE combina ingeniería real (despliegue e integración en el terreno) con diagnóstico de negocio y adopción directa con el cliente.",
            ),
            quiz(
                "vt-fde-q2",
                "Traducir características técnicas a resultado de negocio",
                SK_FDE,
                "Estás hablando con el director de operaciones (no técnico) de una empresa de logística. ¿Cuál frase comunica mejor el valor de tu sistema RAG?",
                [
                    "Usamos PostgreSQL con pgvector, búsqueda híbrida BM25 + RRF y reranking con cross-encoder",
                    "El backend corre en FastAPI asíncrono sobre Docker con latencia p95 de 1,8 s",
                    "Tu equipo responderá consultas sobre envíos y políticas un 50 % más rápido, recuperando unas 60 horas al mes con citas verificables",
                    "El modelo tiene una ventana de contexto de 200 000 tokens y temperatura 0.1",
                ],
                2,
                "El comprador de negocio evalúa resultados medibles (tiempo, dinero, riesgo). Los detalles de arquitectura se presentan al evaluador técnico o cuando los pidan.",
            ),
            quiz(
                "vt-fde-q3",
                "El mayor competidor en ventas B2B",
                SK_FDE,
                "En ventas B2B de tecnología e IA, ¿cuál suele ser el competidor que hace perder más oportunidades?",
                [
                    "La startup más grande del mercado",
                    "El status quo (que el cliente decida no hacer nada y seguir como está por inercia o miedo al riesgo)",
                    "Tener un precio 5 % más alto que otro proveedor",
                    "No tener una presentación de 40 diapositivas",
                ],
                1,
                "Más oportunidades mueren por inacción (*no decision*) que frente a un competidor directo; por eso cuantificar el costo de no actuar es clave.",
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-icp-valor",
        "title": "ICP, mapa de decisores y propuesta de valor cuantificable",
        "summary": "Cómo definir tu ICP y Anti-ICP, mapear Champion vs. Economic Buyer y calcular el impacto económico real con datos del cliente.",
        "hours": 3,
        "theory": "Ver teoria/vt-icp-valor.md",
        "exercises": [
            py(
                "vt-icp-ahorro",
                "Calculadora de impacto económico anual del cliente",
                SK_ICP,
                "Escribe `impacto_anual(personas, horas_semana_por_persona, costo_hora, reduccion_pct, semanas_anio=48)` "
                "que calcule el costo actual anual (`personas * horas_semana_por_persona * semanas_anio * costo_hora`) "
                "y el ahorro anual estimado aplicando `reduccion_pct` (entre `0` y `1`, p. ej. `0.5` para 50 %). "
                "Devuelve `{'costo_actual_anual': ..., 'ahorro_anual': ...}` redondeado a 2 decimales. "
                "Lanza `ValueError` si `reduccion_pct` no está en `[0, 1]` o algún valor es negativo.",
                starter="""
def impacto_anual(personas, horas_semana_por_persona, costo_hora, reduccion_pct, semanas_anio=48):
    # tu código aquí
    pass
""",
                solution="""
def impacto_anual(personas, horas_semana_por_persona, costo_hora, reduccion_pct, semanas_anio=48):
    if min(personas, horas_semana_por_persona, costo_hora, semanas_anio) < 0 or not (0 <= reduccion_pct <= 1):
        raise ValueError("Parametros invalidos")
    actual = personas * horas_semana_por_persona * semanas_anio * costo_hora
    ahorro = actual * reduccion_pct
    return {"costo_actual_anual": round(actual, 2), "ahorro_anual": round(ahorro, 2)}
""",
                tests="""
r = impacto_anual(4, 10, 18, 0.5, semanas_anio=48)
assert r == {"costo_actual_anual": 34560.0, "ahorro_anual": 17280.0}, f"Obtuve {r}"
try:
    impacto_anual(4, 10, 18, 1.5)
except ValueError:
    pass
else:
    raise AssertionError("reduccion_pct > 1 debe lanzar ValueError")
""",
                hint="Valida primero que ningún número sea negativo y que `0 <= reduccion_pct <= 1`.",
            ),
            quiz(
                "vt-icp-q1",
                "Champion vs. Economic Buyer",
                SK_ICP,
                "Una gerente de soporte está encantada con tu demo y quiere implementar tu sistema, pero el presupuesto de software lo aprueba el CFO. ¿Qué rol tiene cada uno?",
                [
                    "Ambos son usuarios finales",
                    "La gerente es tu potencial Champion y el CFO es el Economic Buyer",
                    "La gerente es el Economic Buyer y el CFO es el SDR",
                    "El CFO es el evaluador de código y la gerente es legal",
                ],
                1,
                "La gerente sufre el dolor y te impulsa internamente (Champion), pero el CFO controla el presupuesto y la aprobación final (Economic Buyer).",
            ),
            checklist(
                "vt-icp-lista",
                "Define tu ICP y propuesta de valor en 1 página",
                SK_ICP,
                "Completa estos elementos antes de lanzar tu próxima campaña de prospección:",
                [
                    "Industria, rango de tamaño (empleados/facturación) y 2 señales observables públicamente de tu ICP",
                    "Lista de 3 criterios claros de Anti-ICP (clientes a los que dirás que no desde el día 1)",
                    "Mapa de decisores típico de tu ICP (usuario, Champion, Economic Buyer, evaluador técnico)",
                    "Propuesta de valor en una sola frase cuantificable (para quién, qué métrica mejora, en qué plazo y sin qué fricción)",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-motor-ingresos",
        "title": "El motor de ingresos: MQL vs. SQL, Sales Enablement y Sales Ops vs. RevOps",
        "summary": "Diferencia entre Lead, MQL, SAL y SQL, qué produce Sales Enablement, Sales Ops vs. RevOps y métricas de pipeline y velocidad de ventas.",
        "hours": 4,
        "theory": "Ver teoria/vt-motor-ingresos.md",
        "exercises": [
            py(
                "vt-rev-pipeline",
                "Valor ponderado, cobertura de pipeline y velocidad de ventas",
                SK_REVOPS,
                "Escribe `metricas_pipeline(oportunidades, meta_trimestre, win_rate, ciclo_dias)` donde `oportunidades` es una lista de dicts "
                "`{'valor': num, 'prob': float}` (con `prob` entre 0 y 1).\n"
                "Calcula y devuelve:\n"
                "- `'total'`: suma de `valor` de todas las oportunidades (redondeado a 2)\n"
                "- `'ponderado'`: suma de `valor * prob` (redondeado a 2)\n"
                "- `'cobertura'`: `total / meta_trimestre` (redondeado a 2; `0.0` si `meta_trimestre <= 0`)\n"
                "- `'velocidad_diaria'`: `(len(oportunidades) * ticket_promedio * win_rate) / ciclo_dias` (redondeado a 2; `0.0` si no hay oportunidades o `ciclo_dias <= 0`).",
                starter="""
def metricas_pipeline(oportunidades, meta_trimestre, win_rate, ciclo_dias):
    # tu código aquí
    pass
""",
                solution="""
def metricas_pipeline(oportunidades, meta_trimestre, win_rate, ciclo_dias):
    total = sum(o["valor"] for o in oportunidades)
    ponderado = sum(o["valor"] * o["prob"] for o in oportunidades)
    cobertura = total / meta_trimestre if meta_trimestre > 0 else 0.0
    if oportunidades and ciclo_dias > 0:
        ticket = total / len(oportunidades)
        velocidad = (len(oportunidades) * ticket * win_rate) / ciclo_dias
    else:
        velocidad = 0.0
    return {
        "total": round(total, 2),
        "ponderado": round(ponderado, 2),
        "cobertura": round(cobertura, 2),
        "velocidad_diaria": round(velocidad, 2),
    }
""",
                tests="""
ops = [
    {"valor": 10000, "prob": 0.2},
    {"valor": 20000, "prob": 0.5},
    {"valor": 10000, "prob": 0.8},
]
r = metricas_pipeline(ops, meta_trimestre=10000, win_rate=0.25, ciclo_dias=40)
assert r == {"total": 40000.0, "ponderado": 20000.0, "cobertura": 4.0, "velocidad_diaria": 250.0}, f"Obtuve {r}"
assert metricas_pipeline([], 10000, 0.25, 40) == {"total": 0.0, "ponderado": 0.0, "cobertura": 0.0, "velocidad_diaria": 0.0}
""",
                hint="Observa que `len(oportunidades) * ticket_promedio` equivale exactamente a `total`.",
            ),
            quiz(
                "vt-rev-q1",
                "Diferencia real entre MQL y SQL",
                SK_REVOPS,
                "Una directora de operaciones que encaja en tu ICP descarga tu guía de automatización con IA y visita la página de precios. Aún no ha hablado con nadie de ventas. ¿En qué etapa está?",
                [
                    "SQL (Sales Qualified Lead)",
                    "MQL (Marketing Qualified Lead)",
                    "Cerrado ganado",
                    "Customer Success",
                ],
                1,
                "Cumple ICP y mostró intención en canales de marketing (MQL). Solo pasa a SQL después de que ventas confirma dolor real, encaje y voluntad de avanzar en una conversación.",
            ),
            quiz(
                "vt-rev-q2",
                "Sales Ops vs. Revenue Ops (RevOps)",
                SK_REVOPS,
                "¿Cuál es la diferencia fundamental entre Sales Ops y Revenue Ops (RevOps)?",
                [
                    "Sales Ops solo existe en empresas B2C y RevOps solo en B2B",
                    "Sales Ops optimiza procesos y CRM únicamente dentro del equipo de Ventas; RevOps unifica datos, herramientas y procesos de Marketing, Ventas y Customer Success sobre todo el ciclo de ingresos",
                    "RevOps se encarga de escribir correos en frío",
                    "Son exactamente el mismo puesto con distinto nombre",
                ],
                1,
                "RevOps elimina los silos entre Marketing, Ventas y Customer Success para optimizar el motor de ingresos completo de punta a punta.",
            ),
            quiz(
                "vt-rev-q3",
                "Qué pertenece a Sales Enablement",
                SK_REVOPS,
                "¿Cuál de los siguientes entregables es responsabilidad directa de **Sales Enablement**?",
                [
                    "Configurar las reglas de facturación en contabilidad",
                    "Crear playbooks de venta, battlecards contra competidores, casos de éxito cuantificados y formación para reducir el tiempo de arranque de nuevos vendedores",
                    "Desarrollar el backend de producción del producto",
                    "Aprobar vacaciones del equipo comercial",
                ],
                1,
                "Sales Enablement equipa a los vendedores con contenido, guías, battlecards y capacitación para vender con mayor consistencia y velocidad.",
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-prospeccion",
        "title": "Prospección profesional (Outbound e Inbound)",
        "summary": "Prospección basada en señales (triggers), estructura de mensajes en frío de < 110 palabras con soft CTA y cadencias multitoque sin spam.",
        "hours": 4,
        "theory": "Ver teoria/vt-prospeccion.md",
        "exercises": [
            quiz(
                "vt-prosp-q1",
                "Encuentra el fallo en este mensaje en frío",
                SK_PROSP,
                "Lee este correo en frío:\n\n"
                "`Hola, somos una agencia innovadora de IA con experiencia en Python, FastAPI, RAG y agentes. Transformamos negocios con soluciones 360°. ¿Tienes 45 minutos mañana a las 10 am para que te presente nuestros servicios?`\n\n"
                "¿Cuál es el fallo principal?",
                [
                    "Le falta mencionar más librerías técnicas",
                    "Habla solo del remitente sin ninguna señal específica del cliente, no conecta con un dolor concreto y pide 45 minutos (alta fricción) antes de generar interés",
                    "Es demasiado corto y debería incluir un PDF de 15 páginas adjunto",
                    "Debería enviarse a 5 000 personas idéntico para compensar",
                ],
                1,
                "Un correo en frío efectivo empieza por una observación real del prospecto, plantea una hipótesis de dolor concreto y cierra con un soft CTA de baja fricción.",
            ),
            quiz(
                "vt-prosp-q2",
                "Señales de compra (triggers)",
                SK_PROSP,
                "¿Cuál de estas es una señal de compra (*trigger*) fuerte para ofrecer un sistema de automatización/RAG de soporte?",
                [
                    "La empresa tiene un logo azul",
                    "La empresa tiene 3 vacantes abiertas para agentes de soporte y reseñas recientes mencionando demoras de respuesta",
                    "El CEO compartió una foto de sus vacaciones",
                    "La empresa fue fundada en 2010",
                ],
                1,
                "Contrataciones activas en el área y fricciones públicas verificables indican un cuello de botella real y presupuesto en movimiento hoy.",
            ),
            checklist(
                "vt-prosp-lista",
                "Lanza tu primera mini-campaña de prospección de precisión",
                SK_PROSP,
                "Aplica el método en 10 cuentas reales de tu ICP (calidad > volumen):",
                [
                    "Lista de 10 empresas de tu ICP con al menos 1 señal observable (trigger) documentada por cada una",
                    "Identificado el contacto decisor (Champion o Economic Buyer) en cada empresa",
                    "Primer mensaje personalizado de < 110 palabras con observación específica + hipótesis de dolor + soft CTA",
                    "Cadencia de 4 toques programada en 17 días donde cada seguimiento aporta contexto nuevo (y cierra limpio en el último toque)",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-discovery-meddpicc",
        "title": "Discovery y calificación con SPIN, MEDDIC y MEDDPICC",
        "summary": "Llamadas de Discovery (upfront contract, regla 70/30), preguntas SPIN y calificación enterprise con MEDDIC y MEDDPICC.",
        "hours": 4,
        "theory": "Ver teoria/vt-discovery-meddpicc.md",
        "exercises": [
            py(
                "vt-medd-score",
                "Scorecard automatizado de MEDDPICC",
                SK_MEDD,
                "Escribe `evaluar_meddpicc(puntuaciones)` que reciba un dict con las 8 claves exactas: "
                "`'metrics'`, `'economic_buyer'`, `'decision_criteria'`, `'decision_process'`, `'paper_process'`, `'identify_pain'`, `'champion'`, `'competition'`, "
                "cada una puntuada con `0`, `1` o `2` (si falta alguna clave, trátala como `0`).\n"
                "Devuelve un dict con:\n"
                "- `'puntaje'`: suma total (0 a 16)\n"
                "- `'huecos_criticos'`: lista ordenada alfabéticamente de las claves con valor `0`\n"
                "- `'estado'`: `'solido'` si `puntaje >= 12` y `'economic_buyer'` y `'identify_pain'` son `>= 1`; `'en_desarrollo'` si `puntaje >= 7`; o `'debil'` en otro caso.",
                starter="""
def evaluar_meddpicc(puntuaciones):
    # tu código aquí
    pass
""",
                solution="""
CLAVES = (
    "metrics", "economic_buyer", "decision_criteria", "decision_process",
    "paper_process", "identify_pain", "champion", "competition",
)

def evaluar_meddpicc(puntuaciones):
    vals = {k: puntuaciones.get(k, 0) for k in CLAVES}
    total = sum(vals.values())
    huecos = sorted(k for k, v in vals.items() if v == 0)
    if total >= 12 and vals["economic_buyer"] >= 1 and vals["identify_pain"] >= 1:
        estado = "solido"
    elif total >= 7:
        estado = "en_desarrollo"
    else:
        estado = "debil"
    return {"puntaje": total, "huecos_criticos": huecos, "estado": estado}
""",
                tests="""
fuerte = {
    "metrics": 2, "economic_buyer": 2, "decision_criteria": 2, "decision_process": 2,
    "paper_process": 1, "identify_pain": 2, "champion": 2, "competition": 1,
}
assert evaluar_meddpicc(fuerte) == {"puntaje": 14, "huecos_criticos": [], "estado": "solido"}

sin_eb = dict(fuerte, economic_buyer=0)  # suma 12 pero sin economic_buyer
assert evaluar_meddpicc(sin_eb) == {"puntaje": 12, "huecos_criticos": ["economic_buyer"], "estado": "en_desarrollo"}

debil = {"identify_pain": 2, "metrics": 1}
r = evaluar_meddpicc(debil)
assert r["puntaje"] == 3 and r["estado"] == "debil" and len(r["huecos_criticos"]) == 6
""",
                hint="Asegúrate de comprobar `vals['economic_buyer'] >= 1 and vals['identify_pain'] >= 1` antes de marcar `'solido'`.",
            ),
            quiz(
                "vt-medd-q1",
                "Qué añade la P de MEDDPICC frente a MEDDIC",
                SK_MEDD,
                "En ventas B2B enterprise, ¿qué representa la **P** adicional en **MEDDPICC**?",
                [
                    "Product Pricing (lista de precios)",
                    "Paper Process: los pasos legales, de seguridad/privacidad (NDA, DPA), compras y facturación necesarios para firmar y cobrar",
                    "Pitch Presentation (diapositivas de venta)",
                    "Publicity (campañas de prensa)",
                ],
                1,
                "Muchos tratos supuestamente ganados se retrasan meses o mueren en legal, compras o revisión de seguridad por no mapear a tiempo el Paper Process.",
            ),
            quiz(
                "vt-medd-q2",
                "Identificar una pregunta de Implicación (SPIN)",
                SK_MEDD,
                "¿Cuál de las siguientes es una pregunta de **Implicación** según el método SPIN?",
                [
                    "¿Qué CRM usan actualmente?",
                    "¿Tienen problemas respondiendo cotizaciones rápido?",
                    "Cuando tardan más de 6 horas en responder una cotización, ¿cuántas ventas estiman que pierden al mes frente a competidores más rápidos?",
                    "¿Quieren ver una demo de nuestra herramienta hoy?",
                ],
                2,
                "Las preguntas de Implicación conectan un problema operativo con su impacto económico real, creando urgencia genuina.",
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-precio-roi",
        "title": "Estrategia de precios, Business Case y anclaje de valor",
        "summary": "Por qué evitar cobrar por hora, pilotos pagados, retainers, Business Case de ROI/Payback y arquitectura de precios en 3 opciones.",
        "hours": 4,
        "theory": "Ver teoria/vt-precio-roi.md",
        "exercises": [
            py(
                "vt-precio-business-case",
                "Calculadora de Payback y ROI a 12 meses",
                SK_PRECIO,
                "Escribe `business_case(ahorro_mensual, inversion_inicial, costo_operativo_mensual)` que calcule:\n"
                "- `'beneficio_mensual_neto'`: `ahorro_mensual - costo_operativo_mensual`\n"
                "- `'payback_meses'`: `round(inversion_inicial / beneficio_mensual_neto, 2)` si `beneficio_mensual_neto > 0`, si no `None`\n"
                "- `'roi_anio1_pct'`: `round(((ahorro_mensual * 12 - costo_total_anio1) / costo_total_anio1) * 100, 2)` donde `costo_total_anio1 = inversion_inicial + costo_operativo_mensual * 12`.",
                starter="""
def business_case(ahorro_mensual, inversion_inicial, costo_operativo_mensual):
    # tu código aquí
    pass
""",
                solution="""
def business_case(ahorro_mensual, inversion_inicial, costo_operativo_mensual):
    neto_mes = ahorro_mensual - costo_operativo_mensual
    payback = round(inversion_inicial / neto_mes, 2) if neto_mes > 0 else None
    costo_anio1 = inversion_inicial + costo_operativo_mensual * 12
    ahorro_anio1 = ahorro_mensual * 12
    roi = round(((ahorro_anio1 - costo_anio1) / costo_anio1) * 100.0, 2) if costo_anio1 > 0 else 0.0
    return {
        "beneficio_mensual_neto": round(neto_mes, 2),
        "payback_meses": payback,
        "roi_anio1_pct": roi,
    }
""",
                tests="""
r = business_case(1440, 4500, 400)
assert r == {"beneficio_mensual_neto": 1040.0, "payback_meses": 4.33, "roi_anio1_pct": 85.81}, f"Obtuve {r}"
r_mal = business_case(300, 4500, 400)
assert r_mal["payback_meses"] is None and r_mal["roi_anio1_pct"] < 0
""",
                hint="Calcula `costo_anio1 = inversion_inicial + costo_operativo_mensual * 12` y protege la división cuando `neto_mes <= 0`.",
            ),
            quiz(
                "vt-precio-q1",
                "Para qué sirve presentar 3 opciones de precio",
                SK_PRECIO,
                "¿Por qué suele cerrar mejor una propuesta con 3 opciones (Piloto / Producción / Enterprise) que una propuesta con un único precio?",
                [
                    "Para confundir al comprador con muchos números",
                    "Porque desplaza la decisión de '¿compro o no?' a '¿qué opción encaja mejor?', y la opción alta actúa como ancla de valor para la opción recomendada",
                    "Porque permite regalar la opción 1 gratis",
                    "Porque evita tener que definir el alcance del proyecto",
                ],
                1,
                "Las 3 opciones reducen la fricción binaria de compra, dan control al comprador y anclan la percepción de valor.",
            ),
            quiz(
                "vt-precio-q2",
                "Por qué evitar pilotos (PoC) gratuitos",
                SK_PRECIO,
                "Un prospecto te pide que construyas una prueba de concepto gratis de 3 semanas 'y si les gusta, luego hablan de presupuesto'. ¿Cuál es el riesgo principal?",
                [
                    "Que el cliente no tiene compromiso real (ni skin in the game), suele retrasar accesos/datos y puedes perder 3 semanas sin siquiera saber si hay presupuesto",
                    "Que el código gratis corre más lento",
                    "Que no podrás usar Python",
                    "Ninguno: siempre hay que trabajar gratis primero",
                ],
                0,
                "Un piloto pagado acotado (con criterios claros de éxito) filtra a los curiosos de los compradores reales y asegura colaboración activa del equipo cliente.",
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-demos-propuestas",
        "title": "Demos técnicas (estilo SE / FDE) y propuestas ejecutivas",
        "summary": "Demos invertidas centradas en el resultado, check-ins activos, propuesta ejecutiva de 2–4 páginas, Mutual Action Plan y presentación en vivo.",
        "hours": 4,
        "theory": "Ver teoria/vt-demos-propuestas.md",
        "exercises": [
            quiz(
                "vt-demo-q1",
                "Orden correcto de una demo técnica B2B",
                SK_DEMO,
                "Tienes 25 minutos para hacer una demo a un director de operaciones y a su líder técnico. ¿Cómo deberías empezar?",
                [
                    "Mostrando el código de Docker, la pantalla de login y cada pestaña de configuración en orden",
                    "Recapitulando en 2 minutos el dolor descubierto en Discovery y mostrando de inmediato el resultado principal resuelto con datos realistas de su negocio",
                    "Leyendo 15 diapositivas sobre la historia de la inteligencia artificial",
                    "Preguntando qué quieren ver sin haber preparado nada",
                ],
                1,
                "La atención es máxima en los primeros minutos: mostrar primero el resultado conectado a su dolor capta el interés y luego permite profundizar en lo técnico a demanda.",
            ),
            quiz(
                "vt-demo-q2",
                "Por qué no enviar una propuesta en frío por correo",
                SK_DEMO,
                "Terminas una buena demo y el cliente dice: 'Genial, mándame la propuesta por correo y la reviso'. ¿Cuál es la mejor respuesta profesional?",
                [
                    "Enviarla sin fecha de seguimiento y esperar a que llame",
                    "Confirmar que la enviarás y agendar en ese mismo instante una reunión breve de 15–20 minutos para revisarla juntos en vivo y resolver dudas",
                    "Negarte a escribir una propuesta",
                    "Darle un 25 % de descuento en el correo para que responda",
                ],
                1,
                "Presentar la propuesta en vivo evita que el comprador salte directo al precio fuera de contexto y te permite detectar objeciones en el momento.",
            ),
            checklist(
                "vt-demo-lista",
                "Checklist de propuesta ejecutiva + Mutual Action Plan",
                SK_DEMO,
                "Verifica que tu próxima propuesta incluya estas 6 piezas clave:",
                [
                    "Resumen ejecutivo escrito con el dolor y las cifras exactas que dio el cliente en Discovery",
                    "Métricas objetivas de éxito del proyecto o piloto",
                    "Sección explícita de alcance incluido y elementos que quedan FUERA del alcance",
                    "Tabla con 3 opciones de inversión y condiciones de pago claras",
                    "Mutual Action Plan (MAP) con fechas y responsables tanto tuyos como del cliente",
                    "Reunión agendada para presentarla en vivo",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-objeciones-cierre",
        "title": "Manejo de objeciones, negociación y cierre",
        "summary": "Método LAER, las 5 objeciones universales en IA/B2B, negociación Give–Get, gestión del Paper Process y cierres naturales.",
        "hours": 4,
        "theory": "Ver teoria/vt-objeciones-cierre.md",
        "exercises": [
            quiz(
                "vt-obj-q1",
                "Primer paso al escuchar 'Está caro'",
                SK_CIERRE,
                "Presentas la Opción 2 ($6 500) y el cliente responde: 'Uf, se nos hace caro'. Aplicando el método **LAER**, ¿qué haces primero?",
                [
                    "Bajar el precio a $4 500 inmediatamente para no perder el trato",
                    "Validar su comentario y explorar la causa raíz ('¿supera el presupuesto del trimestre o no ves claro el retorno frente al ahorro calculado?') antes de proponer cambios",
                    "Explicarle durante 10 minutos lo difícil que es programar en Python",
                    "Dar por perdida la reunión y colgar",
                ],
                1,
                "Nunca respondas ni concedas nada antes de explorar qué significa realmente 'caro' para ese comprador.",
            ),
            quiz(
                "vt-obj-q2",
                "Aplicar la regla Give–Get en negociación",
                SK_CIERRE,
                "Un cliente convencido te pide un 10 % de descuento para aprobar hoy. ¿Cuál respuesta aplica correctamente la negociación **Give–Get**?",
                [
                    "Aceptar el 10 % sin cambiar ninguna condición",
                    "Ofrecer el 10 % únicamente a cambio de una contrapartida concreta (p. ej. pago 100 % por adelantado, firma esta semana o permiso para publicar caso de éxito medido)",
                    "Subir el precio un 10 % como castigo",
                    "Decir que sí y luego entregar menos calidad en silencio",
                ],
                1,
                "Give–Get protege tu posicionamiento y asegura que cada concesión tuya genere valor recíproco para tu negocio.",
            ),
            quiz(
                "vt-obj-q3",
                "Responder a 'Lo vamos a construir con nuestro equipo interno'",
                SK_CIERRE,
                "¿Cuál es el ángulo más sólido ante la objeción 'Tenemos desarrolladores internos, lo haremos nosotros'?",
                [
                    "Decirles que sus desarrolladores no tienen suficiente nivel",
                    "Explorar el costo de oportunidad (qué proyecto clave del roadmap tendrían que pausar 2 meses) y ofrecer acelerar el arranque trabajando junto a su equipo con transferencia total del código",
                    "Bajar tu precio a la mitad",
                    "Cambiar de tema y hablar de otro producto",
                ],
                1,
                "Confrontar a su equipo genera rechazo; plantear el costo de oportunidad y posicionarte como acelerador colaborativo abre la puerta a cerrar.",
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-seguimiento",
        "title": "Seguimiento profesional y recuperación de tratos fríos",
        "summary": "Seguimiento de valor post-propuesta, cadencia sin perseguir, correo de cierre limpio (break-up email) y reactivación con nuevos disparadores.",
        "hours": 3,
        "theory": "Ver teoria/vt-seguimiento.md",
        "exercises": [
            quiz(
                "vt-seg-q1",
                "Mejor seguimiento 2 días después de la propuesta",
                SK_SEG,
                "Han pasado 2 días desde que revisaste la propuesta y no recibes respuesta. ¿Cuál mensaje tiene mayor probabilidad de recibir respuesta útil?",
                [
                    "Hola, ¿pudiste revisar la propuesta? Quedo atento.",
                    "Hola Carlos, pensando en la duda sobre sus PDFs escaneados, probé una muestra y el extractor validó todos los totales en 1,8 s (te adjunto captura). ¿Alguna duda pendiente del lado de IT?",
                    "Hola, solo pasaba a subir este correo arriba en tu bandeja.",
                    "¿Por qué no me has respondido?",
                ],
                1,
                "Aportar una prueba concreta vinculada a una duda real de la llamada demuestra profesionalismo y facilita responder sin sentirse perseguido.",
            ),
            quiz(
                "vt-seg-q2",
                "Objetivo real del correo de cierre limpio (Break-up Email)",
                SK_SEG,
                "Tras 3 semanas sin respuesta después de una propuesta, envías un correo de cierre limpio avisando que cerrarás la solicitud por ahora. ¿Por qué funciona tan bien?",
                [
                    "Porque amenaza al cliente con subirle el precio",
                    "Porque elimina la presión, respeta su tiempo y provoca que te respondan rápido si el proyecto sigue vivo — o te permite limpiar tu pipeline si murió",
                    "Porque obliga al cliente a firmar por culpa",
                    "Solo sirve para empresas de más de 1 000 empleados",
                ],
                1,
                "El break-up email protege tu autoridad y te da claridad binaria (vivo o archivado) en vez de mantener esperanzas falsas en el pipeline.",
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    {
        "slug": "vt-expansion-retencion",
        "title": "Postventa, adopción (FDE / CS), Land & Expand y referidos",
        "summary": "Onboarding con quick wins, métricas de Churn y NRR, revisiones QBR, estrategia Land & Expand y obtención sistemática de casos de éxito y referidos.",
        "hours": 3,
        "theory": "Ver teoria/vt-expansion-retencion.md",
        "exercises": [
            py(
                "vt-exp-nrr",
                "Calcular Churn y Net Revenue Retention (NRR)",
                SK_EXP,
                "Escribe `metricas_retencion(mrr_inicial, expansion, contraccion, churn)` que devuelva un dict con:\n"
                "- `'mrr_final'`: `round(mrr_inicial + expansion - contraccion - churn, 2)`\n"
                "- `'churn_pct'`: `round((churn / mrr_inicial) * 100, 2)`\n"
                "- `'nrr_pct'`: `round((mrr_final / mrr_inicial) * 100, 2)`\n"
                "- `'salud'`: `'crecimiento_compuesto'` si `nrr_pct >= 110`, `'estable'` si `nrr_pct >= 95`, o `'alerta_fuga'` si es menor.\n"
                "Lanza `ValueError` si `mrr_inicial <= 0`.",
                starter="""
def metricas_retencion(mrr_inicial, expansion, contraccion, churn):
    # tu código aquí
    pass
""",
                solution="""
def metricas_retencion(mrr_inicial, expansion, contraccion, churn):
    if mrr_inicial <= 0:
        raise ValueError("mrr_inicial debe ser positivo")
    mrr_final = mrr_inicial + expansion - contraccion - churn
    churn_pct = round((churn / mrr_inicial) * 100.0, 2)
    nrr_pct = round((mrr_final / mrr_inicial) * 100.0, 2)
    if nrr_pct >= 110:
        salud = "crecimiento_compuesto"
    elif nrr_pct >= 95:
        salud = "estable"
    else:
        salud = "alerta_fuga"
    return {
        "mrr_final": round(mrr_final, 2),
        "churn_pct": churn_pct,
        "nrr_pct": nrr_pct,
        "salud": salud,
    }
""",
                tests="""
r1 = metricas_retencion(10000, 2500, 300, 700)
assert r1 == {"mrr_final": 11500.0, "churn_pct": 7.0, "nrr_pct": 115.0, "salud": "crecimiento_compuesto"}, f"Obtuve {r1}"
r2 = metricas_retencion(10000, 200, 500, 1200)
assert r2["nrr_pct"] == 85.0 and r2["salud"] == "alerta_fuga"
try:
    metricas_retencion(0, 0, 0, 0)
except ValueError:
    pass
else:
    raise AssertionError("mrr_inicial <= 0 debe lanzar ValueError")
""",
                hint="NRR = (mrr_inicial + expansion - contraccion - churn) / mrr_inicial * 100.",
            ),
            quiz(
                "vt-exp-q1",
                "En qué consiste la estrategia Land & Expand",
                SK_EXP,
                "¿Cómo aplica un Forward Deployed Engineer la estrategia **Land & Expand**?",
                [
                    "Intentando vender desde el día 1 un contrato gigante que reemplace todos los sistemas de la empresa",
                    "Aterrizando con un piloto acotado de alto impacto en un departamento, demostrando resultados con datos reales y usando esa prueba para expandir a retainers y nuevas áreas",
                    "Ofreciendo descuentos cada mes para que el cliente no se vaya",
                    "Cambiando de cliente cada semana sin hacer seguimiento",
                ],
                1,
                "Land & Expand reduce la fricción inicial de compra y construye confianza demostrable antes de escalar el contrato.",
            ),
            checklist(
                "vt-exp-lista",
                "Sistema postventa para tu próximo cliente",
                SK_EXP,
                "Asegura retención, expansión y referidos desde el día 1 de un proyecto:",
                [
                    "Kickoff en las primeras 48 h confirmando hitos y entregando un quick win en la semana 1–2",
                    "Reporte semanal de 5 líneas (avance, métricas, bloqueos, siguiente paso)",
                    "Sesión de revisión de resultados con métricas reales (antes vs. después) al cierre del piloto",
                    "Propuesta de Fase 2 o retainer mensual basada en nuevos cuellos de botella observados",
                    "Caso de éxito documentado en 3 bloques + solicitud específica de 1–2 referidos en el pico de satisfacción",
                ],
            ),
        ],
    },
]
