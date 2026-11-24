"""Tema: Text-to-SQL (módulo "Contexto y RAG de producción" de la ruta AI Engineer)."""

from .._helpers import checklist, parsons, predict, py, quiz, sql

SKILL = "IA: text-to-SQL"

TOPIC = {
    "slug": "ia-text-to-sql",
    "phase": "ai-engineer",
    "title": "Text-to-SQL: asistentes que consultan la base de datos",
    "summary": "Asistentes de \"pregunta a tus datos\": contexto de esquema, definiciones de métricas, ejecución segura en capas "
               "(rol de solo lectura, límites, validación), autocorrección y exactitud de ejecución.",
    "hours": 6,
    "theory": "Ver backend/app/content/teoria/ia-text-to-sql.md.",
    "exercises": [
        py(
            "t2s-contexto-esquema",
            "Construir el contexto de esquema",
            SKILL,
            "Escribe `describir_esquema(tablas)`, que convierte un diccionario en el texto que irá en el prompt.\n\n"
            "`tablas` tiene esta forma: `{nombre_tabla: {\"descripcion\": texto, \"columnas\": [(nombre, tipo, nota), ...]}}`.\n\n"
            "Formato exacto del texto:\n\n"
            "- Por cada tabla, una línea `Tabla NOMBRE: DESCRIPCION`.\n"
            "- Debajo, una línea por columna: `- NOMBRE (TIPO): NOTA`. Si la nota es una cadena vacía, la línea es solo "
            "`- NOMBRE (TIPO)`, sin dos puntos.\n"
            "- Las tablas van en el orden del diccionario, separadas por **una línea en blanco**. Sin salto de línea al final.",
            starter="""
def describir_esquema(tablas):
    bloques = []
    for nombre, info in tablas.items():
        lineas = ["Tabla " + nombre + ": " + info["descripcion"]]
        # Añade a `lineas` una línea por cada columna de info["columnas"]

        bloques.append("\\n".join(lineas))
    # Une los bloques con una línea en blanco entre ellos
    return ""
""",
            solution="""
def describir_esquema(tablas):
    bloques = []
    for nombre, info in tablas.items():
        lineas = ["Tabla " + nombre + ": " + info["descripcion"]]
        for columna, tipo, nota in info["columnas"]:
            linea = "- " + columna + " (" + tipo + ")"
            if nota:
                linea = linea + ": " + nota
            lineas.append(linea)
        bloques.append("\\n".join(lineas))
    return "\\n\\n".join(bloques)
""",
            tests="""
una = {
    "products": {
        "descripcion": "catalogo de productos",
        "columnas": [("id", "integer", "clave primaria"), ("name", "text", "")],
    }
}
esperado = "Tabla products: catalogo de productos\\n- id (integer): clave primaria\\n- name (text)"
assert describir_esquema(una) == esperado, "Con una tabla se esperaba:\\n" + esperado + "\\ny se obtuvo:\\n" + str(describir_esquema(una))

dos = {
    "orders": {
        "descripcion": "un pedido de un cliente",
        "columnas": [("status", "text", "uno de 'completado', 'cancelado', 'pendiente'")],
    },
    "customers": {"descripcion": "clientes", "columnas": [("id", "integer", "")]},
}
texto = describir_esquema(dos)
assert texto.split("\\n\\n") == [
    "Tabla orders: un pedido de un cliente\\n- status (text): uno de 'completado', 'cancelado', 'pendiente'",
    "Tabla customers: clientes\\n- id (integer)",
], "Las tablas deben ir en el orden del diccionario y separadas por una linea en blanco"
assert not texto.endswith("\\n"), "El texto no debe terminar con un salto de linea"
assert "(integer):" not in texto, "Si la nota esta vacia, la linea no lleva dos puntos"
assert describir_esquema({}) == "", "Sin tablas, el resultado es una cadena vacia"
""",
            hint="Cada columna es una tupla de tres elementos: desempaquétala en el for (for columna, tipo, nota in ...). "
                 "Una cadena vacía es falsa en un if. Para la línea en blanco entre tablas, une los bloques con \"\\n\\n\".",
        ),
        py(
            "t2s-validar-lectura",
            "Filtro temprano: una sola sentencia de lectura",
            SKILL,
            "Escribe `es_solo_lectura(consulta)`, que devuelve `True` solo si el texto parece una única consulta de lectura. "
            "Es la capa de validación de texto: rechaza pronto lo obviamente incorrecto (la defensa real sigue siendo el rol "
            "de la base de datos).\n\n"
            "Reglas, sin distinguir mayúsculas de minúsculas:\n\n"
            "1. Quita los espacios de los extremos y, si lo hay, **un** `;` final.\n"
            "2. Si queda vacío, o todavía contiene algún `;`, devuelve `False`.\n"
            "3. La primera palabra debe ser `SELECT` o `WITH`.\n"
            "4. No puede aparecer, **como palabra completa**, ninguna de las de `PROHIBIDAS`. Ojo: `updated_at` o "
            "`created_at` son nombres de columna válidos y no deben rechazarse.",
            starter="""
import re

PROHIBIDAS = ["insert", "update", "delete", "drop", "alter", "create", "truncate", "grant", "into"]

def es_solo_lectura(consulta):
    texto = consulta.strip().lower()
    # 1. quita un ';' final   2. vacio o con ';' -> False
    # 3. primera palabra select o with   4. ninguna palabra prohibida completa
    return True
""",
            solution="""
import re

PROHIBIDAS = ["insert", "update", "delete", "drop", "alter", "create", "truncate", "grant", "into"]

def es_solo_lectura(consulta):
    texto = consulta.strip().lower()
    if texto.endswith(";"):
        texto = texto[:-1].strip()
    if not texto or ";" in texto:
        return False
    if not re.match(r"(select|with)\\b", texto):
        return False
    for palabra in PROHIBIDAS:
        if re.search(r"\\b" + palabra + r"\\b", texto):
            return False
    return True
""",
            tests="""
assert es_solo_lectura("SELECT name FROM customers") is True, "Un SELECT simple es valido"
assert es_solo_lectura("  select name from customers ;  ") is True, "Se admite un ';' final y espacios alrededor"
assert es_solo_lectura("WITH t AS (SELECT 1 AS n) SELECT n FROM t") is True, "Una consulta que empieza por WITH es valida"
assert es_solo_lectura("SELECT id, updated_at, created_at FROM orders") is True, "updated_at y created_at no son palabras prohibidas: compara palabras completas"
assert es_solo_lectura("") is False, "Una cadena vacia no es una consulta"
assert es_solo_lectura(" ; ") is False, "Solo un ';' no es una consulta"
assert es_solo_lectura("SELECT 1; DROP TABLE orders") is False, "Dos sentencias separadas por ';' deben rechazarse"
assert es_solo_lectura("SELECT 1; SELECT 2;") is False, "Solo se quita UN ';' final; si queda otro, se rechaza"
assert es_solo_lectura("DELETE FROM orders") is False, "Debe empezar por SELECT o WITH"
assert es_solo_lectura("selection FROM x") is False, "'selection' no es la palabra SELECT"
assert es_solo_lectura("WITH b AS (DELETE FROM orders RETURNING *) SELECT * FROM b") is False, "Un CTE con DELETE modifica datos"
assert es_solo_lectura("SELECT * INTO copia FROM orders") is False, "SELECT ... INTO crea una tabla"
assert es_solo_lectura("select 1 from t where x = 1 Update") is False, "La comparacion no distingue mayusculas"
""",
            hint="En una expresión regular, \\b marca el borde de una palabra: r\"\\bupdate\\b\" encuentra 'update' pero no "
                 "'updated_at'. re.match busca solo al principio del texto y re.search en cualquier parte.",
        ),
        py(
            "t2s-lista-blanca",
            "Lista blanca de tablas",
            SKILL,
            "Escribe `tablas_no_permitidas(consulta, permitidas)`, que devuelve la **lista ordenada alfabéticamente y sin "
            "repetidos** de las tablas que la consulta usa y que no están en el conjunto `permitidas`.\n\n"
            "Versión simplificada (en un proyecto real usarías un analizador de SQL):\n\n"
            "- Una tabla es el nombre que va justo después de `FROM` o de `JOIN`. El nombre puede llevar esquema "
            "(`pg_catalog.pg_user`): en ese caso se toma completo, con el punto.\n"
            "- Trabaja en minúsculas.\n"
            "- Los nombres de CTE definidos en la propia consulta (`nombre AS (`) no son tablas: no los informes.\n\n"
            "Si todo está permitido, devuelve `[]`.",
            starter="""
import re

def tablas_no_permitidas(consulta, permitidas):
    texto = consulta.lower()
    usadas = re.findall(r"\\bfrom\\s+([a-z_][a-z0-9_.]*)", texto)
    # Falta: tener en cuenta JOIN, descartar los nombres de CTE y las tablas permitidas,
    # quitar repetidos y ordenar
    return usadas
""",
            solution="""
import re

def tablas_no_permitidas(consulta, permitidas):
    texto = consulta.lower()
    usadas = re.findall(r"\\b(?:from|join)\\s+([a-z_][a-z0-9_.]*)", texto)
    ctes = re.findall(r"\\b([a-z_][a-z0-9_]*)\\s+as\\s*\\(", texto)
    fuera = set()
    for tabla in usadas:
        if tabla not in permitidas and tabla not in ctes:
            fuera.add(tabla)
    return sorted(fuera)
""",
            tests="""
PERMITIDAS = {"customers", "orders", "order_items", "products"}

assert tablas_no_permitidas("SELECT name FROM customers", PERMITIDAS) == [], "customers esta permitida"
assert tablas_no_permitidas("SELECT name, salary FROM employees", PERMITIDAS) == ["employees"], "employees no esta en la lista blanca"
assert tablas_no_permitidas(
    "SELECT c.name FROM customers c JOIN orders o ON o.customer_id = c.id", PERMITIDAS
) == [], "Las tablas despues de JOIN tambien cuentan, y estas estan permitidas"
assert tablas_no_permitidas(
    "SELECT * FROM orders o JOIN employees e ON e.id = o.id", PERMITIDAS
) == ["employees"], "Hay que revisar tambien la tabla que va despues de JOIN"
assert tablas_no_permitidas(
    "select * from Users u join Employees e on e.id = u.id join users x on x.id = u.id", PERMITIDAS
) == ["employees", "users"], "Resultado en minusculas, sin repetidos y en orden alfabetico"
assert tablas_no_permitidas("SELECT usename FROM pg_catalog.pg_user", PERMITIDAS) == ["pg_catalog.pg_user"], "Un nombre con esquema se informa completo"
assert tablas_no_permitidas(
    "WITH gasto AS (SELECT customer_id FROM orders) SELECT * FROM gasto", PERMITIDAS
) == [], "gasto es un CTE definido en la consulta, no una tabla"
assert tablas_no_permitidas(
    "WITH g AS (SELECT id FROM employees) SELECT * FROM g JOIN sesiones s ON s.id = g.id", PERMITIDAS
) == ["employees", "sesiones"], "Las tablas usadas dentro de un CTE tambien se revisan"
assert isinstance(tablas_no_permitidas("SELECT 1 FROM orders", PERMITIDAS), list), "Debe devolver una lista"
""",
            hint="En el patrón, (?:from|join) acepta cualquiera de las dos palabras sin crear un grupo de captura. Busca los CTE "
                 "con otro re.findall (un nombre seguido de 'as' y un paréntesis). Un set quita repetidos y sorted() lo "
                 "devuelve como lista ordenada.",
        ),
        py(
            "t2s-exactitud-ejecucion",
            "Exactitud de ejecución",
            SKILL,
            "Para evaluar un asistente text-to-SQL se comparan **resultados**, no el texto de las consultas. Escribe dos funciones:\n\n"
            "- `mismo_resultado(filas_a, filas_b)`: recibe dos listas de filas (cada fila es una lista de valores) y devuelve "
            "`True` si contienen las mismas filas **sin importar el orden de las filas**. El orden de los valores dentro de "
            "cada fila sí importa, y las filas repetidas cuentan (dos filas iguales no equivalen a una). Los `float` se "
            "comparan redondeados a 2 decimales. Puede haber valores `None`.\n"
            "- `exactitud_ejecucion(casos)`: `casos` es una lista de tuplas `(filas_generadas, filas_referencia)`. Devuelve la "
            "proporción (entre 0 y 1) de casos en los que coinciden. Con una lista vacía devuelve `0.0`.",
            starter="""
def mismo_resultado(filas_a, filas_b):
    return filas_a == filas_b


def exactitud_ejecucion(casos):
    # proporcion de casos en los que mismo_resultado(...) es True
    return 0.0
""",
            solution="""
def _normalizar(filas):
    normalizadas = []
    for fila in filas:
        nueva = []
        for valor in fila:
            if isinstance(valor, float):
                valor = round(valor, 2)
            nueva.append(valor)
        normalizadas.append(tuple(nueva))
    return sorted(normalizadas, key=repr)


def mismo_resultado(filas_a, filas_b):
    return _normalizar(filas_a) == _normalizar(filas_b)


def exactitud_ejecucion(casos):
    if not casos:
        return 0.0
    aciertos = 0
    for generadas, referencia in casos:
        if mismo_resultado(generadas, referencia):
            aciertos += 1
    return aciertos / len(casos)
""",
            tests="""
a = [["Hogar", 358.0], ["Libros", 236.0], ["Deportes", 2688.0]]
b = [["Deportes", 2688.0], ["Hogar", 358.0], ["Libros", 236.0]]
assert mismo_resultado(a, a) is True, "Dos resultados identicos coinciden"
assert mismo_resultado(a, b) is True, "El orden de las filas no debe importar"
assert a[0] == ["Hogar", 358.0] and b[0] == ["Deportes", 2688.0], "No modifiques las listas que recibes"
assert mismo_resultado([["Hogar", 358.0]], [[358.0, "Hogar"]]) is False, "El orden de los valores dentro de la fila si importa"
assert mismo_resultado([[1], [1], [2]], [[1], [2], [2]]) is False, "Las filas repetidas cuentan"
assert mismo_resultado([[1], [1]], [[1]]) is False, "Distinto numero de filas no coincide"
assert mismo_resultado([["x", 10.004]], [["x", 10.0]]) is True, "Los float se comparan redondeados a 2 decimales"
assert mismo_resultado([["x", 10.5]], [["x", 10.6]]) is False, "10.5 y 10.6 son distintos"
assert mismo_resultado([[None, 2], ["a", 1]], [["a", 1], [None, 2]]) is True, "Debe funcionar con valores None (ordenar con key=repr evita el error de comparar None con texto)"
assert mismo_resultado([], []) is True, "Dos resultados vacios coinciden"

casos = [(a, b), ([[1]], [[2]]), ([[5.0]], [[5.001]]), ([], [[1]])]
assert exactitud_ejecucion(casos) == 0.5, "Coinciden 2 de 4 casos: se esperaba 0.5"
assert exactitud_ejecucion([(a, b)]) == 1.0, "Un caso que coincide: 1.0"
assert exactitud_ejecucion([]) == 0.0, "Sin casos, 0.0"
""",
            hint="Convierte cada fila en una tupla (redondeando los float con round(valor, 2)) y ordena la lista de tuplas con "
                 "sorted(..., key=repr): así puedes ordenar filas que mezclan None, textos y números. Luego compara las dos "
                 "listas ordenadas.",
        ),
        sql(
            "t2s-sql-mejores-clientes",
            "Consulta de referencia: \"mis mejores clientes\"",
            SKILL,
            "Ahora el modelo eres tú. El dueño pregunta: **\"¿Quiénes son mis mejores clientes?\"**\n\n"
            "La pregunta es ambigua, pero el glosario acordado con el cliente dice:\n\n"
            "- **Ventas**: suma de `quantity * unit_price` de los pedidos con estado `completado`.\n"
            "- **Mejores clientes**: los **5** clientes con más ventas en todo el historial.\n\n"
            "Escribe la consulta de referencia: nombre del cliente y sus ventas (redondeadas a 2 decimales), de mayor a menor.",
            """
SELECT c.name, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS ventas
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN order_items oi ON oi.order_id = o.id
WHERE o.status = 'completado'
GROUP BY c.id, c.name
ORDER BY ventas DESC
LIMIT 5
""",
            starter="SELECT c.name, \nFROM customers c\n",
            ordered=True,
            hint="Une customers con orders y order_items, filtra los pedidos completados antes de agrupar, agrupa por cliente, "
                 "ordena por la suma de mayor a menor y quédate con 5 filas.",
        ),
        sql(
            "t2s-sql-ventas-mes",
            "Consulta de referencia: \"¿qué se vendió este mes?\"",
            SKILL,
            "El dueño pregunta: **\"¿Qué categorías vendieron más este mes?\"**\n\n"
            "Tu código le pasó al modelo la fecha de hoy, **15 de junio de 2025**, y el glosario acordado dice:\n\n"
            "- **Este mes**: el mes calendario en curso, del día 1 al último día (no \"los últimos 30 días\").\n"
            "- **Ventas**: suma de `quantity * unit_price` de los pedidos con estado `completado`, según la fecha del pedido.\n\n"
            "Escribe la consulta de referencia: una fila por categoría de producto con sus ventas del mes (redondeadas a 2 "
            "decimales), de mayor a menor.",
            """
SELECT p.category, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS ventas
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products p ON p.id = oi.product_id
WHERE o.status = 'completado'
  AND o.order_date BETWEEN '2025-06-01' AND '2025-06-30'
GROUP BY p.category
ORDER BY ventas DESC
""",
            starter="SELECT p.category, \nFROM orders o\n",
            ordered=True,
            hint="La categoría está en products y la fecha y el estado en orders: necesitas order_items para unirlas. "
                 "Junio tiene 30 días; BETWEEN incluye los dos extremos.",
        ),
        quiz(
            "t2s-q-defensa-real",
            "La capa que no se puede saltar",
            SKILL,
            "Tu asistente text-to-SQL valida con expresiones regulares que la consulta empiece por SELECT y no contenga "
            "palabras como DELETE. Un usuario consigue que el modelo genere una variante que tu filtro no había previsto. "
            "¿Qué medida habría impedido el daño aunque el filtro fallara?",
            [
                "Añadir al prompt del sistema: \"Nunca generes consultas que modifiquen datos\"",
                "Ampliar la lista de palabras prohibidas con todas las variantes conocidas",
                "Bajar la temperatura del modelo a 0 para que sea determinista",
                "Conectarse con un rol de base de datos que solo tenga SELECT sobre las tablas necesarias",
            ],
            3,
            "El permiso lo aplica la base de datos a cualquier consulta, sin importar cómo esté escrita: un rol sin permiso de "
            "escritura no puede escribir. El prompt puede ser ignorado o manipulado, una lista de palabras siempre queda "
            "incompleta y la temperatura no tiene relación con la seguridad. La validación de texto es útil como filtro "
            "temprano, pero no es la defensa real.",
        ),
        quiz(
            "t2s-q-evaluacion",
            "Cómo medir si acierta",
            SKILL,
            "Tienes 30 preguntas de negocio, cada una con su consulta de referencia verificada. El asistente genera, para una "
            "de ellas, una consulta con una subconsulta donde la referencia usa un JOIN; el texto es muy distinto. ¿Cómo "
            "decides si ese caso es un acierto?",
            [
                "Es un fallo: el texto de la consulta generada no coincide con el de la referencia",
                "Ejecutas ambas consultas y comparas las filas que devuelven, ignorando el orden si la pregunta no lo exige",
                "Es un acierto si la consulta generada se ejecuta sin errores",
                "Mides qué porcentaje de palabras comparten las dos consultas",
            ],
            1,
            "Es la exactitud de ejecución: se comparan los resultados, porque dos consultas con texto muy distinto pueden ser "
            "igual de correctas y dos casi idénticas pueden dar resultados diferentes. Que una consulta se ejecute sin "
            "errores no dice nada sobre si responde a la pregunta.",
        ),
    ],
}
