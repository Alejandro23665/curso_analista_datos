// Ejecuta el código Python del alumno en un Web Worker con Pyodide (Python en WebAssembly).
// Así el navegador no se congela con un bucle infinito y el código nunca toca el servidor.
const PYODIDE_VERSION = "0.26.4";
importScripts("https://cdn.jsdelivr.net/pyodide/v" + PYODIDE_VERSION + "/full/pyodide.js");

const WRAPPER = `
import ast, inspect, sys, io, json, traceback

async def __exec(source, name, ns):
    # Permite "await" en el nivel superior (ejercicios de asyncio): si lo hay, eval devuelve una corrutina
    code = compile(source, name, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    pending = eval(code, ns)
    if inspect.iscoroutine(pending):
        await pending

async def __eval_expr(expr_node, ns):
    expr = ast.fix_missing_locations(ast.Expression(body=expr_node))
    code = compile(expr, "<prueba>", "eval", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    val = eval(code, ns)
    if inspect.iscoroutine(val):
        val = await val
    return val

def __node_source(source, lines, node):
    seg = ast.get_source_segment(source, node)
    if seg:
        return seg.strip()
    start = max(0, (getattr(node, "lineno", 1) or 1) - 1)
    end = getattr(node, "end_lineno", start + 1) or (start + 1)
    return "\\n".join(lines[start:end]).strip()

def __short_repr(value, limit=180):
    text = repr(value)
    return text if len(text) <= limit else text[:limit - 1] + "…"

async def __run_tests(tests, ns):
    cases = []
    if not tests or not tests.strip():
        return cases, True, None

    tree = ast.parse(tests, "<pruebas>", "exec")
    lines = tests.splitlines()
    has_structured = any(isinstance(n, (ast.Assert, ast.Try)) for n in tree.body)

    if not has_structured:
        try:
            await __exec(tests, "<pruebas>", ns)
            return cases, True, None
        except AssertionError as exc:
            return cases, False, str(exc) or "Alguna comprobación no se cumplió."
        except BaseException as exc:
            return cases, False, f"{type(exc).__name__}: {exc}"

    all_passed = True
    first_feedback = None

    for node in tree.body:
        snippet = __node_source(tests, lines, node)
        is_case = isinstance(node, (ast.Assert, ast.Try))

        if isinstance(node, ast.Assert):
            try:
                test_expr = node.test
                if (
                    isinstance(test_expr, ast.Compare)
                    and len(test_expr.ops) == 1
                    and isinstance(test_expr.ops[0], ast.Eq)
                    and len(test_expr.comparators) == 1
                ):
                    left_val = await __eval_expr(test_expr.left, ns)
                    right_val = await __eval_expr(test_expr.comparators[0], ns)
                    if left_val == right_val:
                        cases.append({"code": snippet, "passed": True, "detail": ""})
                    else:
                        msg = ""
                        if node.msg is not None:
                            try:
                                msg = str(await __eval_expr(node.msg, ns))
                            except BaseException:
                                msg = ""
                        detail = f"Obtenido: {__short_repr(left_val)}  |  Esperado: {__short_repr(right_val)}"
                        if msg and "Obtuve" not in msg:
                            detail = msg + " — " + detail
                        cases.append({"code": snippet, "passed": False, "detail": detail})
                        all_passed = False
                        if first_feedback is None:
                            first_feedback = detail
                else:
                    mod = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
                    code_obj = compile(mod, "<pruebas>", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                    pending = eval(code_obj, ns)
                    if inspect.iscoroutine(pending):
                        await pending
                    cases.append({"code": snippet, "passed": True, "detail": ""})
            except AssertionError as exc:
                detail = str(exc) or "La condición de la prueba fue False."
                cases.append({"code": snippet, "passed": False, "detail": detail})
                all_passed = False
                if first_feedback is None:
                    first_feedback = detail
            except BaseException as exc:
                detail = f"{type(exc).__name__}: {exc}"
                cases.append({"code": snippet, "passed": False, "detail": detail})
                all_passed = False
                if first_feedback is None:
                    first_feedback = detail
        else:
            try:
                mod = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
                code_obj = compile(mod, "<pruebas>", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                pending = eval(code_obj, ns)
                if inspect.iscoroutine(pending):
                    await pending
                if is_case:
                    cases.append({"code": snippet, "passed": True, "detail": ""})
            except AssertionError as exc:
                detail = str(exc) or "La prueba no se cumplió."
                cases.append({"code": snippet, "passed": False, "detail": detail})
                all_passed = False
                if first_feedback is None:
                    first_feedback = detail
            except BaseException as exc:
                detail = f"{type(exc).__name__}: {exc}"
                cases.append({"code": snippet, "passed": False, "detail": detail})
                all_passed = False
                if first_feedback is None:
                    first_feedback = detail
                if not is_case:
                    break

    return cases, all_passed, first_feedback

async def __run(user_code, tests):
    ns = {"__name__": "__main__"}
    buffer = io.StringIO()
    previous = sys.stdout
    sys.stdout = buffer
    result = {"passed": False, "error": None, "feedback": None, "cases": []}
    try:
        await __exec(user_code, "<tu_codigo>", ns)
    except BaseException:
        result["error"] = traceback.format_exc(limit=-3)
    else:
        try:
            cases, passed, feedback = await __run_tests(tests, ns)
            result["cases"] = cases
            result["passed"] = passed
            result["feedback"] = feedback
        except BaseException:
            result["error"] = traceback.format_exc(limit=-3)
    finally:
        sys.stdout = previous
    result["output"] = buffer.getvalue()
    return json.dumps(result)
`;

let ready = null;
const loaded = new Set();

async function init() {
  const pyodide = await loadPyodide();
  pyodide.runPython('import os\nos.environ["MPLBACKEND"] = "agg"');
  pyodide.runPython(WRAPPER);
  return pyodide;
}

self.onmessage = async (event) => {
  const { id, code, tests, packages } = event.data;
  try {
    if (!ready) ready = init();
    const pyodide = await ready;
    const needed = (packages || []).filter((p) => !loaded.has(p));
    if (needed.length) {
      self.postMessage({ id, status: "loading", message: "Cargando " + needed.join(", ") + "…" });
      await pyodide.loadPackage(needed);
      needed.forEach((p) => loaded.add(p));
    }
    self.postMessage({ id, status: "running" });
    pyodide.globals.set("__user_code", code);
    pyodide.globals.set("__tests", tests);
    const raw = await pyodide.runPythonAsync("await __run(__user_code, __tests)");
    self.postMessage({ id, status: "done", result: JSON.parse(raw) });
  } catch (error) {
    ready = ready && null;
    self.postMessage({ id, status: "error", error: String(error) });
  }
};
