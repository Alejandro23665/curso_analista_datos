"""Temas y ejercicios del área de interés: Reto G-Talent (FastAPI y Limpieza de Datos)."""

from ..._helpers import checklist, parsons, predict, py, quiz

SK_PY = "G-Talent: Python práctico"
SK_ETL = "G-Talent: limpieza de datos (ETL)"
SK_API_EXT = "G-Talent: extracción desde APIs"
SK_FASTAPI = "G-Talent: FastAPI y Pydantic"
SK_COMBO = "G-Talent: FastAPI + datos"
SK_FA_ARQ = "G-Talent: FastAPI arquitectura y BD"
SK_FA_PROD = "G-Talent: FastAPI auth y producción"
SK_SIM = "G-Talent: simulacro y entrega"

_CAPITULO = ""

TOPICS = [
    # ------------------------------------------------------------------------------------------
    # TEMA 1: ARRANQUE EN PYTHON
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-python-arranque",
        "title": "Arranque rápido en Python: listas, diccionarios, funciones y errores",
        "summary": "Vuelve a escribir Python con soltura: diccionarios, listas de registros, funciones limpias, try/except y lectura de archivos.",
        "hours": 3,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-py-normalizar-texto",
                "Normalizar nombres y correos de usuarios",
                SK_PY,
                "Escribe una función `normalizar_usuario(nombre, correo)` que reciba dos strings y devuelva un diccionario "
                "`{'nombre': ..., 'correo': ...}` aplicando estas reglas:\n\n"
                "- En `nombre`: quita espacios al inicio y final, colapsa espacios repetidos internos a uno solo y aplica formato Título (`.title()`).\n"
                "- En `correo`: quita espacios extremos y conviértelo todo a minúsculas.\n"
                "- Si el correo limpio no contiene `'@'` o queda vacío, lanza `ValueError('correo invalido')`.",
                """
def normalizar_usuario(nombre, correo):
    # tu código aquí
    pass
""",
                """
def normalizar_usuario(nombre, correo):
    nombre_limpio = " ".join(nombre.split()).title()
    correo_limpio = correo.strip().lower()
    if not correo_limpio or "@" not in correo_limpio:
        raise ValueError("correo invalido")
    return {"nombre": nombre_limpio, "correo": correo_limpio}
""",
                """
assert normalizar_usuario("  ana   MARIA  ", "  Ana@GTalent.NET ") == {
    "nombre": "Ana Maria",
    "correo": "ana@gtalent.net",
}
assert normalizar_usuario("carlos", "CARLOS@mail.com") == {
    "nombre": "Carlos",
    "correo": "carlos@mail.com",
}
try:
    normalizar_usuario("Luis", "correo-sin-arroba")
except ValueError:
    pass
else:
    raise AssertionError("Debía lanzar ValueError si falta '@'")
""",
                hint="Usa `' '.join(nombre.split()).title()` para limpiar espacios internos y aplicar mayúscula inicial.",
            ),
            py(
                "gt-py-filtrar-registros",
                "Filtrar estudiantes activos desde una lista de diccionarios",
                SK_PY,
                "En pruebas técnicas casi todos los datos llegan como una **lista de diccionarios**. "
                "Implementa `filtrar_activos(estudiantes, progreso_minimo=50)` que reciba una lista de diccionarios "
                "`{'nombre': str, 'activo': bool, 'progreso': int|float}` y devuelva una lista con los **nombres** "
                "(en el mismo orden) de los estudiantes que cumplan:\n\n"
                "- `activo` es `True`\n"
                "- `progreso >= progreso_minimo` (si falta la clave `'progreso'` o es `None`, trátalo como `0`).",
                """
def filtrar_activos(estudiantes, progreso_minimo=50):
    # tu código aquí
    pass
""",
                """
def filtrar_activos(estudiantes, progreso_minimo=50):
    resultado = []
    for est in estudiantes:
        progreso = est.get("progreso")
        if progreso is None:
            progreso = 0
        if est.get("activo") is True and progreso >= progreso_minimo:
            resultado.append(est["nombre"])
    return resultado
""",
                """
datos = [
    {"nombre": "Ana", "activo": True, "progreso": 80},
    {"nombre": "Luis", "activo": False, "progreso": 95},
    {"nombre": "Sofia", "activo": True, "progreso": 40},
    {"nombre": "Pedro", "activo": True, "progreso": None},
    {"nombre": "Marta", "activo": True},
    {"nombre": "Diego", "activo": True, "progreso": 50},
]
assert filtrar_activos(datos) == ["Ana", "Diego"]
assert filtrar_activos(datos, progreso_minimo=30) == ["Ana", "Sofia", "Diego"]
assert filtrar_activos([]) == []
""",
                hint="Usa `est.get('progreso')` y comprueba `if progreso is None: progreso = 0` antes de comparar.",
            ),
            py(
                "gt-py-convertir-seguro",
                "Conversión segura de precios con try/except",
                SK_PY,
                "Implementa `sumar_precios_seguros(valores)` que reciba una lista con precios en distintos formatos "
                "(números, textos como `'19.99'`, textos rotos como `'N/A'`, `''` o `None`).\n\n"
                "- Intenta convertir cada elemento a `float` usando `try / except (ValueError, TypeError)`.\n"
                "- Ignora valores negativos (`< 0`) o inválidos.\n"
                "- Devuelve un diccionario `{'total': round(suma, 2), 'validos': int, 'invalidos': int}`.",
                """
def sumar_precios_seguros(valores):
    # tu código aquí
    pass
""",
                """
def sumar_precios_seguros(valores):
    total = 0.0
    validos = 0
    invalidos = 0
    for v in valores:
        try:
            num = float(v)
        except (ValueError, TypeError):
            invalidos += 1
            continue
        if num < 0:
            invalidos += 1
            continue
        total += num
        validos += 1
    return {"total": round(total, 2), "validos": validos, "invalidos": invalidos}
""",
                """
r = sumar_precios_seguros([10, "25.5", "N/A", None, -5, "4.50", ""])
assert r == {"total": 40.0, "validos": 3, "invalidos": 4}, f"Obtuve {r}"
assert sumar_precios_seguros([]) == {"total": 0.0, "validos": 0, "invalidos": 0}
""",
                hint="Envuelve `float(v)` en `try / except (ValueError, TypeError):` y descarta también los números menores que 0.",
            ),
            predict(
                "gt-py-predict1",
                "Rastrear diccionarios con .get()",
                SK_PY,
                "Sigue el código línea por línea y escribe exactamente qué imprime:",
                """
cursos = ["python", "sql", "python", "fastapi", "sql", "python"]
conteo = {}
for c in cursos:
    conteo[c] = conteo.get(c, 0) + 1
print(conteo["python"], conteo.get("excel", 0))
""",
                "3 0",
                "`conteo.get(c, 0)` devuelve `0` la primera vez que aparece una clave y evita un `KeyError`. `'python'` aparece 3 veces y `'excel'` no existe, por lo que devuelve `0`.",
                hint="Cuenta cuántas veces aparece `'python'` y qué devuelve `.get('excel', 0)`.",
            ),
            quiz(
                "gt-py-q1",
                "¿Para qué sirve un entorno virtual (venv) en una prueba técnica?",
                SK_PY,
                "Antes de empezar a programar tu prueba técnica en local, ¿por qué conviene crear un entorno virtual (`python -m venv .venv`)?",
                [
                    "Para que Python ejecute el código 10 veces más rápido",
                    "Para aislar las librerías del proyecto y generar un `requirements.txt` limpio con solo lo necesario",
                    "Porque FastAPI no puede funcionar sin Docker",
                    "Para cifrar las variables de entorno automáticamente",
                ],
                1,
                "Un entorno virtual aísla las dependencias de tu prueba del resto de tu sistema y evita entregar un `requirements.txt` lleno de paquetes irrelevantes.",
            ),
            checklist(
                "gt-py-chk1",
                "Prepara tu entorno local antes de la prueba",
                SK_PY,
                "Verifica que en tu computadora puedes hacer esto sin dudar:",
                [
                    "Abrir la terminal y comprobar tu versión de Python (`python --version`)",
                    "Crear una carpeta nueva, crear un entorno virtual (`python -m venv .venv`) y activarlo",
                    "Instalar `fastapi`, `uvicorn`, `pandas`, `requests` y `pytest` dentro del entorno virtual",
                    "Ejecutar un archivo `hola.py` desde la terminal y ver su salida sin errores",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 2: LIMPIEZA DE DATOS (ETL)
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-limpieza-datos",
        "title": "Limpieza y transformación de datos (ETL práctico)",
        "summary": "Las 6 operaciones que salen en casi toda prueba de datos: nulos, duplicados, texto, precios con símbolos, fechas y reporte de calidad.",
        "hours": 4,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-etl-limpiar-precio",
                "Limpiar precios sucios con símbolos y comas",
                SK_ETL,
                "En archivos reales los precios llegan como `'$1,250.50'`, `'USD 49.90'`, `' 120 '` o `'gratis'`.\n\n"
                "Escribe `limpiar_precio(valor)` que:\n"
                "- Si `valor` es `None`, devuelva `None`.\n"
                "- Si es `int` o `float`, lo devuelva como `float` redondeado a 2 decimales (si es `< 0`, devuelve `None`).\n"
                "- Si es `str`: elimine `'USD'`, `'$'`, `','` y espacios; si queda `'gratis'` o `'free'` (sin importar mayúsculas) devuelva `0.0`; "
                "si puede convertirse a `float >= 0`, lo devuelva redondeado a 2 decimales; en cualquier otro caso devuelva `None`.",
                """
def limpiar_precio(valor):
    # tu código aquí
    pass
""",
                """
def limpiar_precio(valor):
    if valor is None or isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        return round(float(valor), 2) if valor >= 0 else None
    texto = str(valor).strip().lower()
    if texto in ("gratis", "free"):
        return 0.0
    limpio = texto.replace("usd", "").replace("$", "").replace(",", "").strip()
    try:
        num = float(limpio)
    except ValueError:
        return None
    return round(num, 2) if num >= 0 else None
""",
                """
assert limpiar_precio("$1,250.50") == 1250.5
assert limpiar_precio(" USD 49.90 ") == 49.9
assert limpiar_precio("Gratis") == 0.0
assert limpiar_precio(100) == 100.0
assert limpiar_precio("-20") is None
assert limpiar_precio("sin definir") is None
assert limpiar_precio(None) is None
""",
                hint="Convierte el string a minúsculas, comprueba `'gratis'`/`'free'`, reemplaza `'usd'`, `'$'` y `','` y convierte con `float()` dentro de `try/except`.",
            ),
            py(
                "gt-etl-deduplicar",
                "Deduplicar clientes conservando el registro más reciente",
                SK_ETL,
                "Implementa `deduplicar_por_correo(registros)` que reciba una lista de diccionarios con las claves "
                "`'correo'`, `'nombre'` y `'fecha'` (string `'YYYY-MM-DD'`).\n\n"
                "- Normaliza `'correo'` con `.strip().lower()`.\n"
                "- Ignora registros sin correo válido (vacío o sin `'@'`).\n"
                "- Si un correo aparece más de una vez, conserva únicamente el registro con la `'fecha'` más reciente "
                "(en formato `'YYYY-MM-DD'`, los strings se pueden comparar directamente con `>`).\n"
                "- Devuelve la lista de diccionarios resultante ordenada alfabéticamente por `'correo'`, con el correo ya normalizado.",
                """
def deduplicar_por_correo(registros):
    # tu código aquí
    pass
""",
                """
def deduplicar_por_correo(registros):
    unicos = {}
    for reg in registros:
        correo = (reg.get("correo") or "").strip().lower()
        if not correo or "@" not in correo:
            continue
        nuevo = {
            "correo": correo,
            "nombre": (reg.get("nombre") or "").strip(),
            "fecha": reg.get("fecha", ""),
        }
        actual = unicos.get(correo)
        if actual is None or nuevo["fecha"] > actual["fecha"]:
            unicos[correo] = nuevo
    return [unicos[k] for k in sorted(unicos)]
""",
                """
datos = [
    {"correo": "Ana@mail.com ", "nombre": "Ana Old", "fecha": "2026-01-10"},
    {"correo": "luis@mail.com", "nombre": "Luis", "fecha": "2026-02-01"},
    {"correo": "ana@mail.com", "nombre": "Ana Nueva", "fecha": "2026-03-15"},
    {"correo": "invalido", "nombre": "X", "fecha": "2026-04-01"},
]
res = deduplicar_por_correo(datos)
assert res == [
    {"correo": "ana@mail.com", "nombre": "Ana Nueva", "fecha": "2026-03-15"},
    {"correo": "luis@mail.com", "nombre": "Luis", "fecha": "2026-02-01"},
], f"Obtuve {res}"
""",
                hint="Usa un diccionario `unicos` cuya clave sea el correo normalizado y reemplaza solo si `nuevo['fecha'] > actual['fecha']`.",
            ),
            py(
                "gt-etl-pipeline-reporte",
                "Pipeline completo de limpieza con reporte de calidad",
                SK_ETL,
                "Escribe `limpiar_inscripciones(filas)` que procese una lista de diccionarios `{'id', 'email', 'curso', 'monto'}`:\n\n"
                "- Un registro es **válido** si:\n"
                "  1. `'email'` (tras `.strip().lower()`) contiene `'@'`.\n"
                "  2. `'curso'` (tras `.strip()`) no está vacío.\n"
                "  3. `'monto'` (quitando `'$'` y `','`) se puede convertir a `float` y es `>= 0`.\n"
                "- Si el `'id'` ya apareció en un registro válido anterior, descártalo como duplicado.\n"
                "- Devuelve un diccionario:\n"
                "  `{'limpios': [...], 'reporte': {'total': int, 'validos': int, 'descartados': int, 'ingresos': float}}`\n"
                "  donde cada elemento en `'limpios'` tiene `'id'`, `'email'` normalizado, `'curso'` limpio y `'monto'` como `float` redondeado a 2 decimales, e `'ingresos'` es la suma de montos válidos redondeada a 2 decimales.",
                """
def limpiar_inscripciones(filas):
    # tu código aquí
    pass
""",
                """
def limpiar_inscripciones(filas):
    limpios = []
    ids_vistos = set()
    ingresos = 0.0
    for fila in filas:
        fid = fila.get("id")
        email = str(fila.get("email") or "").strip().lower()
        curso = str(fila.get("curso") or "").strip()
        monto_raw = fila.get("monto")
        if fid in ids_vistos or "@" not in email or not curso or monto_raw is None:
            continue
        try:
            monto = float(str(monto_raw).replace("$", "").replace(",", "").strip())
        except ValueError:
            continue
        if monto < 0:
            continue
        ids_vistos.add(fid)
        monto = round(monto, 2)
        ingresos += monto
        limpios.append({"id": fid, "email": email, "curso": curso, "monto": monto})
    return {
        "limpios": limpios,
        "reporte": {
            "total": len(filas),
            "validos": len(limpios),
            "descartados": len(filas) - len(limpios),
            "ingresos": round(ingresos, 2),
        },
    }
""",
                """
filas = [
    {"id": 1, "email": " Ana@Mail.com ", "curso": " FastAPI ", "monto": "$99.50"},
    {"id": 1, "email": "ana@mail.com", "curso": "FastAPI", "monto": "$99.50"},
    {"id": 2, "email": "malo", "curso": "SQL", "monto": "50"},
    {"id": 3, "email": "luis@mail.com", "curso": "Pandas", "monto": "1,200"},
    {"id": 4, "email": "pedro@mail.com", "curso": "Python", "monto": -10},
]
out = limpiar_inscripciones(filas)
assert len(out["limpios"]) == 2
assert out["limpios"][0] == {"id": 1, "email": "ana@mail.com", "curso": "FastAPI", "monto": 99.5}
assert out["reporte"] == {"total": 5, "validos": 2, "descartados": 3, "ingresos": 1299.5}, f"Obtuve {out['reporte']}"
""",
                hint="Lleva un `set()` llamado `ids_vistos` para detectar duplicados y valida email, curso y monto antes de agregar a `limpios`.",
            ),
            quiz(
                "gt-etl-q1",
                "Fechas rotas en Pandas",
                SK_ETL,
                "Tienes una columna `fecha` en un DataFrame de Pandas donde la mayoría de valores son `'2026-05-10'`, pero 3 filas dicen `'fecha desconocida'`. ¿Qué pasa si usas `pd.to_datetime(df['fecha'], errors='coerce')`?",
                [
                    "El script se detiene con un error fatal",
                    "Convierte las fechas válidas a tipo datetime y transforma las 3 filas rotas en `NaT` (nulo de fecha) para que puedas filtrarlas o reportarlas",
                    "Reemplaza las fechas rotas por la fecha de hoy automáticamente",
                    "Borra toda la columna `fecha` del DataFrame",
                ],
                1,
                "`errors='coerce'` evita que el pipeline se rompa por datos sucios y marca los valores imposibles de parsear como `NaT`.",
            ),
            quiz(
                "gt-etl-q2",
                "¿Qué hacer con registros inválidos en una prueba técnica?",
                SK_ETL,
                "Encuentras 12 filas con correos mal formados y montos negativos dentro de un CSV de 500 filas. ¿Cuál es la mejor práctica de ingeniería?",
                [
                    "Borrarlos en silencio sin avisar a nadie",
                    "Separar los registros inválidos (o registrar su conteo/motivo en un reporte o archivo de rechazados) y continuar limpiando los 488 válidos",
                    "Inventar correos y montos aleatorios para no perder filas",
                    "Dejar que el script falle en la primera fila mala",
                ],
                1,
                "Separar o reportar los rechazados demuestra criterio profesional: el pipeline no se cae y el equipo sabe exactamente qué datos fallaron.",
            ),
            checklist(
                "gt-etl-chk1",
                "Tu primer script ETL local en Pandas",
                SK_ETL,
                "Crea un archivo `limpiar_ventas.py` en tu PC y practica el flujo real:",
                [
                    "Crea un `ventas_sucias.csv` con 10 filas (incluye espacios, duplicados, 1 precio con `$`, 1 fecha rota y 1 nulo)",
                    "Léelo con `pd.read_csv('ventas_sucias.csv')` y muestra `df.isna().sum()`",
                    "Limpia texto, precios, fechas y duplicados, y guarda `ventas_limpias.csv` con `index=False`",
                    "Imprime en consola un resumen: filas de entrada, filas limpias, descartadas y total de ingresos",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 3: EXTRACCIÓN DESDE APIS EXTERNAS
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-extraccion-apis",
        "title": "Extracción de datos desde APIs externas (HTTP y JSON)",
        "summary": "Consume APIs REST con requests/httpx, maneja timeouts y errores HTTP, recorre paginación y aplana JSON anidado a tablas limpias.",
        "hours": 3,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-api-aplanar-json",
                "Aplanar JSON anidado de una API externa",
                SK_API_EXT,
                "Las APIs suelen devolver objetos anidados que debes convertir en filas planas para guardar en CSV o base de datos.\n\n"
                "Escribe `aplanar_usuarios(respuesta_json)` que reciba un diccionario con la clave `'data'` (lista de usuarios) "
                "donde cada usuario tiene la forma:\n"
                "`{'id': 1, 'profile': {'name': 'Ana', 'email': 'ana@mail.com'}, 'company': {'name': 'G-Talent'}}`\n\n"
                "Devuelve una lista de diccionarios planos con las claves `'id'`, `'nombre'`, `'email'` y `'empresa'`.\n"
                "- Si falta `'profile'` o `'company'` (o es `None`), usa `''` como valor por defecto sin lanzar `KeyError` ni `AttributeError`.",
                """
def aplanar_usuarios(respuesta_json):
    # tu código aquí
    pass
""",
                """
def aplanar_usuarios(respuesta_json):
    filas = []
    for item in respuesta_json.get("data") or []:
        profile = item.get("profile") or {}
        company = item.get("company") or {}
        filas.append({
            "id": item.get("id"),
            "nombre": profile.get("name", ""),
            "email": profile.get("email", ""),
            "empresa": company.get("name", ""),
        })
    return filas
""",
                """
payload = {
    "data": [
        {"id": 1, "profile": {"name": "Ana", "email": "ana@mail.com"}, "company": {"name": "G-Talent"}},
        {"id": 2, "profile": {"name": "Luis"}, "company": None},
    ]
}
res = aplanar_usuarios(payload)
assert res == [
    {"id": 1, "nombre": "Ana", "email": "ana@mail.com", "empresa": "G-Talent"},
    {"id": 2, "nombre": "Luis", "email": "", "empresa": ""},
], f"Obtuve {res}"
assert aplanar_usuarios({}) == []
""",
                hint="Usa `item.get('company') or {}` para cubrir tanto el caso de clave ausente como el de valor `None`.",
            ),
            py(
                "gt-api-paginacion",
                "Recorrer páginas de una API con límite seguro",
                SK_API_EXT,
                "Escribe `extraer_todas_las_paginas(obtener_pagina, max_paginas=5)` que simule la extracción paginada de una API:\n\n"
                "- `obtener_pagina(num_pagina)` recibe el número de página empezando en `1` y devuelve un diccionario "
                "`{'items': [...], 'has_more': bool}`.\n"
                "- Acumula todos los elementos de `'items'` en una sola lista.\n"
                "- Detente cuando `'has_more'` sea `False`, cuando `'items'` venga vacío, o al alcanzar `max_paginas` (para evitar bucles infinitos).\n"
                "- Devuelve `{'items': lista_total, 'paginas_leidas': int}`.",
                """
def extraer_todas_las_paginas(obtener_pagina, max_paginas=5):
    # tu código aquí
    pass
""",
                """
def extraer_todas_las_paginas(obtener_pagina, max_paginas=5):
    acumulado = []
    paginas_leidas = 0
    for pagina in range(1, max_paginas + 1):
        resp = obtener_pagina(pagina)
        paginas_leidas += 1
        items = resp.get("items") or []
        if not items:
            break
        acumulado.extend(items)
        if not resp.get("has_more"):
            break
    return {"items": acumulado, "paginas_leidas": paginas_leidas}
""",
                """
paginas = {
    1: {"items": [1, 2], "has_more": True},
    2: {"items": [3, 4], "has_more": True},
    3: {"items": [5], "has_more": False},
}
assert extraer_todas_las_paginas(lambda p: paginas[p], max_paginas=5) == {
    "items": [1, 2, 3, 4, 5],
    "paginas_leidas": 3,
}
assert extraer_todas_las_paginas(lambda p: {"items": [p], "has_more": True}, max_paginas=2) == {
    "items": [1, 2],
    "paginas_leidas": 2,
}
""",
                hint="Usa `for pagina in range(1, max_paginas + 1):`, suma los elementos con `.extend(items)` y haz `break` si no hay más páginas.",
            ),
            quiz(
                "gt-api-q1",
                "¿Por qué siempre debes pasar `timeout` en `requests.get()`?",
                SK_API_EXT,
                "En un script de extracción escribes `requests.get(url)` sin parámetro `timeout`. ¿Qué riesgo corres?",
                [
                    "Que la API devuelva XML en lugar de JSON",
                    "Que si el servidor externo se queda colgado, tu script espere indefinidamente sin lanzar error",
                    "Que Python ignore los códigos 404",
                    "Que se borren los headers de autenticación",
                ],
                1,
                "Sin `timeout` (por ejemplo `timeout=10`), una petición colgada puede bloquear tu script o endpoint para siempre.",
            ),
            quiz(
                "gt-api-q2",
                "Significado de los códigos HTTP más comunes",
                SK_API_EXT,
                "Tu script llama a una API y recibe código `429 Too Many Requests`. ¿Qué significa y cómo se maneja bien?",
                [
                    "El recurso no existe; hay que cambiar la URL",
                    "Estás enviando demasiadas peticiones en poco tiempo; conviene respetar `Retry-After` o aplicar espera progresiva (*backoff*)",
                    "Tu JSON tiene un error de sintaxis",
                    "La petición fue exitosa y devolvió contenido vacío",
                ],
                1,
                "El código 429 indica límite de tasa (*rate limit*). Pausar unos segundos antes de reintentar evita que te bloqueen la clave o la IP.",
            ),
            checklist(
                "gt-api-chk1",
                "Extrae datos reales desde una API pública",
                SK_API_EXT,
                "Haz este ejercicio corto de 10 minutos en tu computadora:",
                [
                    "Llama con `requests.get('https://jsonplaceholder.typicode.com/users', timeout=10)` y verifica `resp.raise_for_status()`",
                    "Aplana `id`, `name`, `email` y `company['name']` de cada usuario",
                    "Guarda el resultado en `usuarios_api.csv` y verifica que se abra limpio",
                    "Prueba a cambiar la URL a una inválida para comprobar que tu `try / except requests.RequestException` captura el fallo",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 4: FASTAPI DESDE CERO
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-fastapi-base",
        "title": "FastAPI desde cero: rutas, Pydantic y manejo de errores",
        "summary": "Crea tu API con FastAPI paso a paso: rutas GET y POST, validación con Pydantic, códigos HTTP correctos y pruebas en /docs.",
        "hours": 4,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-fa-validar-payload",
                "Validar un payload de entrada estilo Pydantic",
                SK_FASTAPI,
                "Antes de dejar que Pydantic lo haga por ti, entiende exactamente qué valida una API al recibir un `POST /cursos`.\n\n"
                "Escribe `validar_curso_payload(payload)` que reciba un diccionario y valide:\n"
                "- `'titulo'`: string no vacío tras `.strip()`, con al menos 3 caracteres.\n"
                "- `'precio'`: número (`int` o `float`, no `bool`) mayor o igual a `0`.\n"
                "- `'nivel'`: debe ser uno de `'basico'`, `'intermedio'`, `'avanzado'` (acepta mayúsculas normalizando a minúsculas).\n\n"
                "Si hay errores, devuelve `{'ok': False, 'errores': lista_de_campos}` (en orden `'titulo'`, `'precio'`, `'nivel'`).\n"
                "Si todo es válido, devuelve `{'ok': True, 'data': {'titulo': titulo_limpio, 'precio': float(precio), 'nivel': nivel_limpio}}`.",
                """
def validar_curso_payload(payload):
    # tu código aquí
    pass
""",
                """
def validar_curso_payload(payload):
    errores = []
    titulo = payload.get("titulo")
    if not isinstance(titulo, str) or len(titulo.strip()) < 3:
        errores.append("titulo")
    precio = payload.get("precio")
    if isinstance(precio, bool) or not isinstance(precio, (int, float)) or precio < 0:
        errores.append("precio")
    nivel = payload.get("nivel")
    niveles_validos = {"basico", "intermedio", "avanzado"}
    if not isinstance(nivel, str) or nivel.strip().lower() not in niveles_validos:
        errores.append("nivel")
    if errores:
        return {"ok": False, "errores": errores}
    return {
        "ok": True,
        "data": {
            "titulo": titulo.strip(),
            "precio": float(precio),
            "nivel": nivel.strip().lower(),
        },
    }
""",
                """
r1 = validar_curso_payload({"titulo": "  FastAPI Pro ", "precio": 49, "nivel": "Intermedio"})
assert r1 == {"ok": True, "data": {"titulo": "FastAPI Pro", "precio": 49.0, "nivel": "intermedio"}}, f"Obtuve {r1}"
r2 = validar_curso_payload({"titulo": "AI", "precio": -5, "nivel": "experto"})
assert r2 == {"ok": False, "errores": ["titulo", "precio", "nivel"]}, f"Obtuve {r2}"
r3 = validar_curso_payload({"titulo": "Python", "precio": True, "nivel": "basico"})
assert r3 == {"ok": False, "errores": ["precio"]}, f"Obtuve {r3}"
""",
                hint="En Python `isinstance(True, int)` es `True`, así que descarta `isinstance(precio, bool)` explícitamente.",
            ),
            py(
                "gt-fa-servicio-crud",
                "Lógica CRUD con códigos HTTP correctos",
                SK_FASTAPI,
                "En FastAPI es buena práctica separar la lógica en funciones puras. Implementa un pequeño servicio de cursos:\n\n"
                "- `crear_curso(db, curso_id, titulo)` donde `db` es un diccionario `{id: {'id': id, 'titulo': titulo}}`:\n"
                "  - Si `curso_id` ya existe en `db`, devuelve `(409, {'detail': 'curso ya existe'})`.\n"
                "  - Si no existe, lo guarda en `db` y devuelve `(201, db[curso_id])`.\n"
                "- `obtener_curso(db, curso_id)`:\n"
                "  - Si no existe, devuelve `(404, {'detail': 'curso no encontrado'})`.\n"
                "  - Si existe, devuelve `(200, db[curso_id])`.",
                """
def crear_curso(db, curso_id, titulo):
    # tu código aquí
    pass

def obtener_curso(db, curso_id):
    # tu código aquí
    pass
""",
                """
def crear_curso(db, curso_id, titulo):
    if curso_id in db:
        return 409, {"detail": "curso ya existe"}
    db[curso_id] = {"id": curso_id, "titulo": titulo}
    return 201, db[curso_id]

def obtener_curso(db, curso_id):
    if curso_id not in db:
        return 404, {"detail": "curso no encontrado"}
    return 200, db[curso_id]
""",
                """
db = {}
assert crear_curso(db, 1, "Python") == (201, {"id": 1, "titulo": "Python"})
assert crear_curso(db, 1, "Otro") == (409, {"detail": "curso ya existe"})
assert obtener_curso(db, 1) == (200, {"id": 1, "titulo": "Python"})
assert obtener_curso(db, 99) == (404, {"detail": "curso no encontrado"})
""",
                hint="Usa `201` para recurso creado, `409` para conflicto/duplicado, `200` para lectura correcta y `404` cuando no existe.",
            ),
            parsons(
                "gt-fa-parsons1",
                "Ordena el flujo de manejo de filtros y paginación de un endpoint GET",
                SK_FASTAPI,
                "Ordena estas líneas para construir una función que filtre por categoría opcional y aplique `offset` y `limit` (como en `GET /cursos?categoria=...&offset=0&limit=10`):",
                [
                    "def listar_cursos(cursos, categoria=None, offset=0, limit=10):",
                    "    filtrados = cursos",
                    "    if categoria:",
                    "        filtrados = [c for c in cursos if c['categoria'] == categoria]",
                    "    return filtrados[offset:offset + limit]",
                ],
                "Primero se aplica el filtro opcional y al final se recorta la ventana con `[offset:offset + limit]`.",
                hint="Si aplicaras `offset` y `limit` antes de filtrar, devolverías menos elementos de los esperados.",
            ),
            quiz(
                "gt-fa-q1",
                "¿Qué código HTTP devuelve FastAPI cuando un JSON no cumple tu modelo Pydantic?",
                SK_FASTAPI,
                "Defines un endpoint `POST /usuarios` con un modelo Pydantic donde `edad: int`, pero el cliente envía `{\"edad\": \"veinte\"}`. ¿Qué hace FastAPI automáticamente?",
                [
                    "Guarda `'veinte'` como texto y devuelve `200 OK`",
                    "Rechaza la petición antes de entrar a tu función y devuelve `422 Unprocessable Entity` con el detalle del campo erróneo",
                    "Cierra el servidor `uvicorn`",
                    "Devuelve `404 Not Found`",
                ],
                1,
                "FastAPI valida automáticamente el cuerpo contra el modelo Pydantic y responde `422` indicando exactamente qué campo falló.",
            ),
            quiz(
                "gt-fa-q2",
                "Path parameter vs. Query parameter",
                SK_FASTAPI,
                "En la URL `GET /cursos/42?moneda=USD&incluir_inactivos=false`, ¿cuál es un *path parameter* y cuáles son *query parameters*?",
                [
                    "`42` es query parameter; `moneda` e `incluir_inactivos` son path parameters",
                    "`42` es path parameter (identifica un recurso concreto); `moneda` e `incluir_inactivos` son query parameters (opciones/filtros)",
                    "Los tres son headers HTTP",
                    "Los tres van en el body JSON",
                ],
                1,
                "Los parámetros de ruta (`/cursos/{curso_id}`) identifican el recurso; los de consulta (`?clave=valor`) configuran filtros, orden o paginación.",
            ),
            checklist(
                "gt-fa-chk1",
                "Levanta tu primera API local con FastAPI",
                SK_FASTAPI,
                "Haz esta práctica rápida de 20 minutos en tu computadora:",
                [
                    "Crea `main.py` con `GET /health`, `GET /cursos`, `GET /cursos/{curso_id}` y `POST /cursos` usando Pydantic",
                    "Arranca el servidor con `uvicorn main:app --reload`",
                    "Abre `http://127.0.0.1:8000/docs` y prueba crear un curso válido (`201`) y uno inválido (`422`)",
                    "Prueba consultar un ID inexistente y confirma que recibes `404` mediante `HTTPException`",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 5: RETO COMBINADO (FASTAPI + DATOS)
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-fastapi-datos",
        "title": "El reto combinado: Endpoint FastAPI + Limpieza de CSV/JSON",
        "summary": "El escenario estrella de las pruebas de 2–3 horas: recibir un CSV o lote JSON en un endpoint, limpiarlo, validar columnas y devolver métricas.",
        "hours": 3,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-combo-parsear-csv",
                "Leer CSV recibido por texto, validar columnas y limpiar filas",
                SK_COMBO,
                "Cuando un endpoint recibe un archivo CSV (`UploadFile`), lees su contenido como texto (`contenido = (await file.read()).decode('utf-8')`) "
                "y lo pasas a tu módulo limpiador.\n\n"
                "Implementa `procesar_csv_texto(texto_csv)` usando `csv.DictReader` e `io.StringIO`:\n"
                "- Verifica que existan las columnas obligatorias `{'email', 'curso', 'monto'}`. Si falta alguna, lanza `ValueError('columnas faltantes')`.\n"
                "- Conserva solo filas donde `email` (limpio y en minúsculas) tenga `'@'`, `curso` limpio no esté vacío, y `monto` (quitando `'$'`) sea un `float >= 0`.\n"
                "- Devuelve `{'validos': [...], 'descartados': int}` donde cada válido es `{'email': str, 'curso': str, 'monto': float}`.",
                """
import csv
import io

def procesar_csv_texto(texto_csv):
    # tu código aquí
    pass
""",
                """
import csv
import io

def procesar_csv_texto(texto_csv):
    reader = csv.DictReader(io.StringIO(texto_csv.strip()))
    campos = set(reader.fieldnames or [])
    if not {"email", "curso", "monto"}.issubset(campos):
        raise ValueError("columnas faltantes")
    validos = []
    descartados = 0
    for fila in reader:
        email = (fila.get("email") or "").strip().lower()
        curso = (fila.get("curso") or "").strip()
        monto_raw = (fila.get("monto") or "").replace("$", "").strip()
        try:
            monto = float(monto_raw)
        except ValueError:
            descartados += 1
            continue
        if "@" not in email or not curso or monto < 0:
            descartados += 1
            continue
        validos.append({"email": email, "curso": curso, "monto": round(monto, 2)})
    return {"validos": validos, "descartados": descartados}
""",
                """
csv_ok = '''email,curso,monto
 Ana@Mail.com , Python , $50
malo,SQL,20
luis@mail.com,FastAPI,75.5
pedro@mail.com,Data,-10
'''
res = procesar_csv_texto(csv_ok)
assert res == {
    "validos": [
        {"email": "ana@mail.com", "curso": "Python", "monto": 50.0},
        {"email": "luis@mail.com", "curso": "FastAPI", "monto": 75.5},
    ],
    "descartados": 2,
}, f"Obtuve {res}"

try:
    procesar_csv_texto("email,curso\\nana@mail.com,Python\\n")
except ValueError:
    pass
else:
    raise AssertionError("Debía lanzar ValueError si falta la columna monto")
""",
                hint="Comprueba `{'email', 'curso', 'monto'}.issubset(set(reader.fieldnames or []))` antes de iterar las filas.",
            ),
            py(
                "gt-combo-metricas-categoria",
                "Agrupar ingresos y conteo por curso para la respuesta JSON",
                SK_COMBO,
                "Una vez limpias las filas, casi siempre piden devolver un resumen agregado en el JSON del endpoint.\n\n"
                "Escribe `resumen_por_curso(filas_limpias)` que reciba una lista de diccionarios `{'curso': str, 'monto': float}` "
                "y devuelva un diccionario `{curso: {'inscripciones': int, 'ingresos': float}}` "
                "(con `'ingresos'` redondeado a 2 decimales).",
                """
def resumen_por_curso(filas_limpias):
    # tu código aquí
    pass
""",
                """
def resumen_por_curso(filas_limpias):
    resumen = {}
    for fila in filas_limpias:
        curso = fila["curso"]
        if curso not in resumen:
            resumen[curso] = {"inscripciones": 0, "ingresos": 0.0}
        resumen[curso]["inscripciones"] += 1
        resumen[curso]["ingresos"] = round(resumen[curso]["ingresos"] + fila["monto"], 2)
    return resumen
""",
                """
datos = [
    {"curso": "Python", "monto": 50.0},
    {"curso": "FastAPI", "monto": 75.5},
    {"curso": "Python", "monto": 49.5},
]
assert resumen_por_curso(datos) == {
    "Python": {"inscripciones": 2, "ingresos": 99.5},
    "FastAPI": {"inscripciones": 1, "ingresos": 75.5},
}
assert resumen_por_curso([]) == {}
""",
                hint="Inicializa `resumen[curso] = {'inscripciones': 0, 'ingresos': 0.0}` la primera vez que aparece cada curso.",
            ),
            quiz(
                "gt-combo-q1",
                "Separar lógica de limpieza y rutas FastAPI",
                SK_COMBO,
                "¿Por qué es tan buena idea poner la limpieza en `cleaner.py` y los endpoints en `main.py` en lugar de meter todo dentro de la función del endpoint?",
                [
                    "Porque FastAPI prohíbe usar `if` y `for` dentro de un endpoint",
                    "Porque puedes probar la lógica de limpieza directamente con `pytest` sin levantar HTTP, el código es más legible y puedes reutilizarla tanto en API como en script CLI",
                    "Porque reduce el tamaño del archivo CSV automáticamente",
                    "Porque así no hace falta crear `requirements.txt`",
                ],
                1,
                "Separar `main.py` (capa HTTP) de `cleaner.py` (lógica de negocio/datos) es una de las señales más claras de código limpio para un evaluador.",
            ),
            quiz(
                "gt-combo-q2",
                "Archivo con extensión o columnas incorrectas en `UploadFile`",
                SK_COMBO,
                "Un cliente sube un `.txt` vacío o un CSV sin la columna obligatoria `email` a tu endpoint `POST /limpiar-csv`. ¿Qué código HTTP debes devolver?",
                [
                    "`200 OK` con lista vacía",
                    "`400 Bad Request` (vía `HTTPException`) explicando claramente qué columna falta o que el archivo no es un CSV válido",
                    "`500 Internal Server Error` dejando que la excepción rompa el servidor",
                    "`301 Moved Permanently`",
                ],
                1,
                "Un archivo mal formado es un error del cliente (`400 Bad Request`), no un fallo interno del servidor (`500`).",
            ),
            checklist(
                "gt-combo-chk1",
                "Construye tu mini-API de limpieza de CSV en local",
                SK_COMBO,
                "Integra lo aprendido en un proyecto de 3 archivos (`schemas.py`, `cleaner.py`, `main.py`):",
                [
                    "Instala `python-multipart` (necesario en FastAPI para recibir `UploadFile`)",
                    "Crea `POST /limpiar-csv` que acepte `file: UploadFile = File(...)` y valide que termine en `.csv`",
                    "Llama a tu función de `cleaner.py`, captura `ValueError` y conviértelo en `HTTPException(status_code=400, detail=str(e))`",
                    "Prueba subir un CSV sucio desde `http://127.0.0.1:8000/docs` y verifica el JSON con datos limpios y resumen",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 5B: FASTAPI ARQUITECTURA, CRUD COMPLETO, APIROUTER, DEPENDS Y BD
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-fastapi-arquitectura",
        "title": "FastAPI profesional: CRUD completo, APIRouter, Depends y Base de Datos",
        "summary": "Da el salto de un archivo a una API modular: PUT/PATCH/DELETE, response_model seguro, APIRouter, inyección de dependencias (Depends) y SQLAlchemy.",
        "hours": 4,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-arq-patch-delete",
                "Implementar PATCH (actualización parcial) y DELETE",
                SK_FA_ARQ,
                "En un CRUD completo, `PATCH` actualiza solo los campos enviados (sin borrar el resto) y `DELETE` elimina el recurso.\n\n"
                "Implementa dos funciones sobre un diccionario `db = {id: {'id': id, 'titulo': str, 'precio': float}}`:\n"
                "- `actualizar_parcial(db, curso_id, cambios)`: si `curso_id` no existe, devuelve `(404, {'detail': 'no encontrado'})`. "
                "Si existe, actualiza solo las claves presentes en `cambios` que pertenezcan a `{'titulo', 'precio'}` y cuyo valor no sea `None`, "
                "y devuelve `(200, db[curso_id])`.\n"
                "- `eliminar_curso(db, curso_id)`: si no existe, devuelve `(404, {'detail': 'no encontrado'})`; "
                "si existe, lo elimina de `db` y devuelve `(204, None)`.",
                """
def actualizar_parcial(db, curso_id, cambios):
    # tu código aquí
    pass

def eliminar_curso(db, curso_id):
    # tu código aquí
    pass
""",
                """
def actualizar_parcial(db, curso_id, cambios):
    if curso_id not in db:
        return 404, {"detail": "no encontrado"}
    for campo in ("titulo", "precio"):
        if campo in cambios and cambios[campo] is not None:
            db[curso_id][campo] = cambios[campo]
    return 200, db[curso_id]

def eliminar_curso(db, curso_id):
    if curso_id not in db:
        return 404, {"detail": "no encontrado"}
    del db[curso_id]
    return 204, None
""",
                """
db = {1: {"id": 1, "titulo": "Python", "precio": 50.0}}
status, data = actualizar_parcial(db, 1, {"precio": 39.9, "id": 999, "titulo": None})
assert status == 200
assert data == {"id": 1, "titulo": "Python", "precio": 39.9}, f"Obtuve {data}"
assert actualizar_parcial(db, 99, {"precio": 10}) == (404, {"detail": "no encontrado"})
assert eliminar_curso(db, 1) == (204, None)
assert 1 not in db
assert eliminar_curso(db, 1) == (404, {"detail": "no encontrado"})
""",
                hint="Ignora claves fuera de `('titulo', 'precio')` y valores `None` (igual que `payload.model_dump(exclude_unset=True)` en Pydantic).",
            ),
            py(
                "gt-arq-response-model",
                "Filtrar campos sensibles como lo hace response_model",
                SK_FA_ARQ,
                "En FastAPI, `response_model=UsuarioOut` garantiza que nunca devuelvas por accidente columnas internas como `password_hash` o `token_secreto`.\n\n"
                "Escribe `serializar_salida(registro, campos_publicos)` que reciba un diccionario `registro` y una lista/tupla `campos_publicos`, "
                "y devuelva un nuevo diccionario conteniendo **solo** las claves que estén en `campos_publicos` y existan en `registro`.",
                """
def serializar_salida(registro, campos_publicos):
    # tu código aquí
    pass
""",
                """
def serializar_salida(registro, campos_publicos):
    return {k: registro[k] for k in campos_publicos if k in registro}
""",
                """
usuario_db = {"id": 7, "email": "ana@gt.com", "password_hash": "secret123", "activo": True}
pub = serializar_salida(usuario_db, ("id", "email", "activo"))
assert pub == {"id": 7, "email": "ana@gt.com", "activo": True}
assert "password_hash" not in pub
assert serializar_salida(usuario_db, ("id", "inexistente")) == {"id": 7}
""",
                hint="Usa una comprensión de diccionario: `{k: registro[k] for k in campos_publicos if k in registro}`.",
            ),
            parsons(
                "gt-arq-parsons1",
                "Ordena el generador get_db() para inyección de dependencias con Depends",
                SK_FA_ARQ,
                "Ordena estas líneas para construir el patrón estándar de FastAPI que abre una sesión de base de datos, la entrega al endpoint y garantiza cerrarla al terminar:",
                [
                    "def get_db(crear_sesion):",
                    "    db = crear_sesion()",
                    "    try:",
                    "        yield db",
                    "    finally:",
                    "        db.close()",
                ],
                "Con `try / yield / finally`, FastAPI inyecta `db` en el endpoint y siempre ejecuta `db.close()` al terminar la petición, incluso si ocurre un error.",
                hint="Primero se crea la sesión, luego dentro de `try:` se entrega con `yield db`, y en `finally:` se cierra.",
            ),
            quiz(
                "gt-arq-q1",
                "¿Para qué sirve APIRouter en FastAPI?",
                SK_FA_ARQ,
                "Tu API creció y ya tiene endpoints de usuarios, cursos, inscripciones y pagos. ¿Cuál es la forma idiomática en FastAPI de organizarla?",
                [
                    "Dejar los 60 endpoints dentro de un solo archivo `main.py` de 2.000 líneas",
                    "Separar cada recurso en un módulo dentro de `routers/` usando `APIRouter(prefix=..., tags=[...])` e incluirlos en `main.py` con `app.include_router(...)`",
                    "Crear 4 servidores `uvicorn` distintos en 4 puertos diferentes",
                    "Poner todos los endpoints dentro del archivo de Pydantic",
                ],
                1,
                "`APIRouter` te permite modularizar por dominio (`/cursos`, `/usuarios`) y además agrupa automáticamente las rutas con `tags` en `/docs`.",
            ),
            quiz(
                "gt-arq-q2",
                "Diferencia entre modelo SQLAlchemy y esquema Pydantic",
                SK_FA_ARQ,
                "En una app FastAPI con base de datos, ¿por qué se suelen crear dos clases distintas (`Curso` en SQLAlchemy y `CursoCreate`/`CursoOut` en Pydantic)?",
                [
                    "Porque Python prohíbe usar la misma clase en dos archivos",
                    "El modelo SQLAlchemy representa la tabla real en la base de datos, mientras que los esquemas Pydantic definen el contrato HTTP de entrada y salida (qué se acepta y qué se expone)",
                    "Solo por estética; hacen exactamente lo mismo",
                    "Porque Pydantic no soporta números decimales",
                ],
                1,
                "Separar el modelo de BD del esquema de API evita exponer campos sensibles (`password_hash`) y permite validar entradas distintas a las columnas internas.",
            ),
            checklist(
                "gt-arq-chk1",
                "Modulariza tu API con APIRouter y SQLite",
                SK_FA_ARQ,
                "Da el salto a una estructura profesional en tu computadora:",
                [
                    "Crea `routers/cursos.py` con `router = APIRouter(prefix='/cursos', tags=['Cursos'])` y los 5 endpoints CRUD (`GET` lista, `GET` por ID, `POST`, `PATCH`, `DELETE`)",
                    "Registra el router en `main.py` con `app.include_router(cursos.router)` y revisa `/docs`",
                    "Define un `CursoOut(BaseModel)` y úsalo en `response_model=CursoOut`",
                    "Crea `database.py` con SQLAlchemy + SQLite (`sqlite:///./app.db`) y la dependencia `get_db()` con `Depends(get_db)`",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 5C: FASTAPI EN PRODUCCIÓN (AUTH, CORS, ASYNC, BACKGROUNDTASKS)
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-fastapi-produccion",
        "title": "FastAPI en producción: Auth (JWT / API Key), CORS, Async y BackgroundTasks",
        "summary": "Protege endpoints con Bearer token o API Key, configura CORS, evita bloquear el event loop con async/httpx y delega tareas lentas en segundo plano.",
        "hours": 4,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-prod-bearer-auth",
                "Validar encabezado Authorization: Bearer <token>",
                SK_FA_PROD,
                "Cuando proteges un endpoint con JWT o token, el cliente envía el header `Authorization: Bearer <token>`.\n\n"
                "Escribe `verificar_bearer(auth_header, tokens_validos)` donde `tokens_validos` es un diccionario `{token: {'user': str, 'rol': str}}`:\n"
                "- Si `auth_header` es `None`, vacío o no empieza por `'Bearer '` (exacto), devuelve `(401, {'detail': 'token faltante o mal formado'})`.\n"
                "- Extrae el token tras `'Bearer '` (quitando espacios extremos).\n"
                "- Si el token no está en `tokens_validos`, devuelve `(401, {'detail': 'token invalido'})`.\n"
                "- Si existe, devuelve `(200, tokens_validos[token])`.",
                """
def verificar_bearer(auth_header, tokens_validos):
    # tu código aquí
    pass
""",
                """
def verificar_bearer(auth_header, tokens_validos):
    if not auth_header or not auth_header.startswith("Bearer "):
        return 401, {"detail": "token faltante o mal formado"}
    token = auth_header[len("Bearer "):].strip()
    if not token or token not in tokens_validos:
        return 401, {"detail": "token invalido"}
    return 200, tokens_validos[token]
""",
                """
tokens = {"abc123": {"user": "ana", "rol": "admin"}}
assert verificar_bearer("Bearer abc123", tokens) == (200, {"user": "ana", "rol": "admin"})
assert verificar_bearer("Bearer malo", tokens) == (401, {"detail": "token invalido"})
assert verificar_bearer("Basic abc123", tokens) == (401, {"detail": "token faltante o mal formado"})
assert verificar_bearer(None, tokens) == (401, {"detail": "token faltante o mal formado"})
""",
                hint="Comprueba `auth_header.startswith('Bearer ')` y extrae el resto con `auth_header[7:].strip()`.",
            ),
            py(
                "gt-prod-background-runner",
                "Ejecutor seguro de tareas en segundo plano",
                SK_FA_PROD,
                "Las `BackgroundTasks` en FastAPI se ejecutan después de responder al cliente; si una tarea falla, debe quedar registrada sin detener las demás.\n\n"
                "Escribe `ejecutar_tareas_fondo(tareas)` donde `tareas` es una lista de tuplas `(nombre, funcion)`:\n"
                "- Ejecuta cada `funcion()` en orden dentro de `try / except Exception as exc:`.\n"
                "- Construye y devuelve una lista de resultados: `{'tarea': nombre, 'ok': True, 'error': None}` si salió bien, "
                "o `{'tarea': nombre, 'ok': False, 'error': str(exc)}` si lanzó una excepción.",
                """
def ejecutar_tareas_fondo(tareas):
    # tu código aquí
    pass
""",
                """
def ejecutar_tareas_fondo(tareas):
    resultados = []
    for nombre, funcion in tareas:
        try:
            funcion()
            resultados.append({"tarea": nombre, "ok": True, "error": None})
        except Exception as exc:
            resultados.append({"tarea": nombre, "ok": False, "error": str(exc)})
    return resultados
""",
                """
log = []
def ok_fn():
    log.append("enviado")
def fail_fn():
    raise RuntimeError("smtp caido")

res = ejecutar_tareas_fondo([("correo", ok_fn), ("webhook", fail_fn), ("auditoria", ok_fn)])
assert res == [
    {"tarea": "correo", "ok": True, "error": None},
    {"tarea": "webhook", "ok": False, "error": "smtp caido"},
    {"tarea": "auditoria", "ok": True, "error": None},
], f"Obtuve {res}"
assert len(log) == 2
""",
                hint="Envuelve `funcion()` en `try / except Exception as exc:` dentro del bucle para que una falla no aborte las tareas siguientes.",
            ),
            quiz(
                "gt-prod-q1",
                "La trampa más común con `async def` en FastAPI",
                SK_FA_PROD,
                "Defines un endpoint como `async def consultar_externo():` y adentro llamas a `requests.get(url)` (que es síncrono y bloqueante). ¿Qué ocurre bajo concurrencia?",
                [
                    "FastAPI lo convierte mágicamente en asíncrono sin ningún problema",
                    "Bloquea todo el *event loop* de Python mientras espera la respuesta, congelando otras peticiones simultáneas; debes usar `def` normal o `httpx.AsyncClient` con `await`",
                    "Lanza un error de sintaxis al arrancar `uvicorn`",
                    "Duplica automáticamente las respuestas",
                ],
                1,
                "Regla de oro de FastAPI: usa `async def` solo si haces llamadas `await` reales (como `httpx.AsyncClient`); si usas librerías síncronas (`requests`, SQLAlchemy síncrono), usa `def` normal para que FastAPI las corra en su pool de hilos.",
            ),
            quiz(
                "gt-prod-q2",
                "¿Cuándo usar `401 Unauthorized` vs `403 Forbidden`?",
                SK_FA_PROD,
                "Un usuario ya inició sesión con un token JWT válido, pero intenta acceder a `DELETE /admin/usuarios/5` sin tener rol de administrador. ¿Qué código HTTP corresponde?",
                [
                    "`401 Unauthorized` (no sabemos quién eres)",
                    "`403 Forbidden` (sabemos quién eres, pero no tienes permiso para esta acción)",
                    "`404 Not Found`",
                    "`200 OK` con mensaje de error en texto",
                ],
                1,
                "`401` significa falta de autenticación o token inválido; `403` significa autenticado correctamente pero sin autorización/permisos.",
            ),
            checklist(
                "gt-prod-chk1",
                "Añade seguridad y CORS a tu API local",
                SK_FA_PROD,
                "Completa estas 4 mejoras de producción en tu proyecto FastAPI:",
                [
                    "Agrega `CORSMiddleware` en `main.py` permitiendo el origen de tu frontend (ej. `http://localhost:5173`)",
                    "Crea una dependencia `verificar_api_key(x_api_key: str = Header(...))` y protege un endpoint `POST` con `Depends(verificar_api_key)`",
                    "Agrega un endpoint que use `BackgroundTasks` para registrar un log o enviar un resumen tras devolver `202 Accepted`",
                    "Mueve tus secretos (`API_KEY`, `DATABASE_URL`) a un archivo `.env` leído con `os.getenv` o `pydantic-settings`",
                ],
            ),
        ],
    },
    # ------------------------------------------------------------------------------------------
    # TEMA 6: CALIDAD, ESTRATEGIA Y SIMULACROS
    # ------------------------------------------------------------------------------------------
    {
        "slug": "gt-simulacro-prueba",
        "title": "Calidad de entrega y 2 Simulacros Cronometrados (2.5 h)",
        "summary": "Administra las 2–3 horas sin bloquearte, añade tests rápidos con pytest, redacta un README ganador y resuelve 2 simulacros reales tipo G-Talent.",
        "hours": 5,
        "theory": _CAPITULO,
        "exercises": [
            py(
                "gt-sim-umbral-calidad",
                "Evaluador de calidad de lote (Data Quality Gate)",
                SK_SIM,
                "En pipelines reales se verifica si el porcentaje de filas rechazadas supera un umbral antes de aprobar el lote.\n\n"
                "Escribe `evaluar_calidad_lote(total, validos, max_rechazo_pct=20.0)` que:\n"
                "- Si `total <= 0`, lance `ValueError('total debe ser mayor a 0')`.\n"
                "- Calcule `rechazados = total - validos` y `tasa_rechazo_pct = round((rechazados / total) * 100, 2)`.\n"
                "- Determine `aprobado = tasa_rechazo_pct <= max_rechazo_pct`.\n"
                "- Devuelva `{'aprobado': bool, 'rechazados': int, 'tasa_rechazo_pct': float}`.",
                """
def evaluar_calidad_lote(total, validos, max_rechazo_pct=20.0):
    # tu código aquí
    pass
""",
                """
def evaluar_calidad_lote(total, validos, max_rechazo_pct=20.0):
    if total <= 0:
        raise ValueError("total debe ser mayor a 0")
    rechazados = total - validos
    tasa = round((rechazados / total) * 100, 2)
    return {
        "aprobado": tasa <= max_rechazo_pct,
        "rechazados": rechazados,
        "tasa_rechazo_pct": tasa,
    }
""",
                """
assert evaluar_calidad_lote(100, 85) == {"aprobado": True, "rechazados": 15, "tasa_rechazo_pct": 15.0}
assert evaluar_calidad_lote(100, 70) == {"aprobado": False, "rechazados": 30, "tasa_rechazo_pct": 30.0}
assert evaluar_calidad_lote(10, 8, max_rechazo_pct=20.0) == {"aprobado": True, "rechazados": 2, "tasa_rechazo_pct": 20.0}
try:
    evaluar_calidad_lote(0, 0)
except ValueError:
    pass
else:
    raise AssertionError("total <= 0 debía lanzar ValueError")
""",
                hint="Calcula `rechazados = total - validos` y `(rechazados / total) * 100` redondeado a 2 decimales.",
            ),
            py(
                "gt-sim-mini-etl",
                "Mini-simulacro integrador: limpiar, deduplicar y resumir",
                SK_SIM,
                "Combina todo lo practicado en una sola función `ejecutar_etl(registros)` donde cada elemento es "
                "`{'correo': str, 'curso': str, 'precio': any}`:\n\n"
                "- Normaliza `correo` (`.strip().lower()`) y `curso` (`.strip()`).\n"
                "- Limpia `precio` (acepta números o strings con `'$'` y `','`; debe ser `>= 0`).\n"
                "- Descarta registros con correo sin `'@'`, curso vacío o precio inválido/negativo.\n"
                "- Evita inscripciones duplicadas usando la pareja `(correo, curso)` (conserva la primera aparición válida).\n"
                "- Devuelve:\n"
                "  `{'registros_limpios': [...], 'total_entrada': int, 'total_limpios': int, 'ingresos_totales': float}`.",
                """
def ejecutar_etl(registros):
    # tu código aquí
    pass
""",
                """
def ejecutar_etl(registros):
    limpios = []
    vistos = set()
    ingresos = 0.0
    for r in registros:
        correo = str(r.get("correo") or "").strip().lower()
        curso = str(r.get("curso") or "").strip()
        raw_p = r.get("precio")
        if "@" not in correo or not curso or raw_p is None or isinstance(raw_p, bool):
            continue
        try:
            precio = float(str(raw_p).replace("$", "").replace(",", "").strip())
        except ValueError:
            continue
        if precio < 0:
            continue
        clave = (correo, curso)
        if clave in vistos:
            continue
        vistos.add(clave)
        precio = round(precio, 2)
        ingresos += precio
        limpios.append({"correo": correo, "curso": curso, "precio": precio})
    return {
        "registros_limpios": limpios,
        "total_entrada": len(registros),
        "total_limpios": len(limpios),
        "ingresos_totales": round(ingresos, 2),
    }
""",
                """
entrada = [
    {"correo": " Ana@GT.com ", "curso": " Python ", "precio": "$100"},
    {"correo": "ana@gt.com", "curso": "Python", "precio": "$100"},
    {"correo": "ana@gt.com", "curso": "FastAPI", "precio": "150.50"},
    {"correo": "sin-arroba", "curso": "SQL", "precio": "80"},
    {"correo": "luis@gt.com", "curso": "SQL", "precio": "N/A"},
]
res = ejecutar_etl(entrada)
assert res["total_entrada"] == 5
assert res["total_limpios"] == 2
assert res["ingresos_totales"] == 250.5
assert res["registros_limpios"][0] == {"correo": "ana@gt.com", "curso": "Python", "precio": 100.0}
""",
                hint="Usa una tupla `(correo, curso)` dentro de un `set()` llamado `vistos` para deduplicar por usuario y curso.",
            ),
            quiz(
                "gt-sim-q1",
                "Gestión del tiempo en una prueba de 2.5 horas",
                SK_SIM,
                "Llevas 1 hora y 40 minutos de una prueba de 2.5 horas. Ya tienes el endpoint o script principal funcionando, pero aún no tienes tests ni README. ¿Qué conviene hacer ahora?",
                [
                    "Reescribir todo desde cero con Docker, Redis y autenticación OAuth para impresionar",
                    "Asegurar casos borde críticos, escribir 2–3 tests básicos con `pytest`, limpiar el código y redactar un `README.md` claro con instrucciones de ejecución",
                    "Seguir agregando funciones extra que nadie pidió hasta el último segundo",
                    "Entregar sin probar si `requirements.txt` instala bien",
                ],
                1,
                "En una prueba corta, un MVP sólido con casos borde cubiertos, tests básicos y un README impecable vale mucho más que un proyecto gigante a medio terminar.",
            ),
            quiz(
                "gt-sim-q2",
                "Qué debe incluir un buen README de prueba técnica",
                SK_SIM,
                "¿Qué información busca primero el evaluador cuando abre tu repositorio?",
                [
                    "Una biografía larga y capturas de tu editor",
                    "Cómo instalar y ejecutar el proyecto en 3 comandos, cómo correr los tests, qué supuestos tomaste y qué mejorarías con más tiempo",
                    "Copiar y pegar todo el código fuente dentro del README",
                    "No hace falta README si el código está en Python",
                ],
                1,
                "Un evaluador suele revisar varias pruebas seguidas: si puede levantar tu código en 30 segundos y entiende tus decisiones técnicas, ya llevas enorme ventaja.",
            ),
            checklist(
                "gt-sim-chk1",
                "Checklist oficial antes de entregar la prueba de G-Talent",
                SK_SIM,
                "Completa ambos simulacros de la teoría y usa esta lista el día real de la prueba:",
                [
                    "Simulacro 1 completado con cronómetro (2.5 h): Script ETL de inscripciones con reporte de calidad y 3 tests",
                    "Simulacro 2 completado con cronómetro (2.5 h): API FastAPI con validación Pydantic, carga de CSV y TestClient",
                    "El proyecto arranca desde cero siguiendo los comandos exactos del `README.md`",
                    "No subiste `.env`, contraseñas, `.venv/` ni archivos temporales (revisado con `git status`)",
                    "Ejecutaste `pytest` justo antes del último commit y todas las pruebas pasan en verde",
                ],
            ),
        ],
    },
]
