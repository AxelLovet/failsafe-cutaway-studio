"""Agent-written scene code runs on this machine, so it is limited to geometry: no files, network, processes or introspection."""
import ast

MODULES = {"math", "random", "kit", "fx"}
NAMES = {"eval", "exec", "compile", "open", "input", "breakpoint", "globals", "locals", "vars", "getattr", "setattr", "delattr", "bpy", "kit", "fx", "memoryview", "type", "object", "super", "exit", "quit", "help", "print"}
NODES = (ast.While, ast.ClassDef, ast.AsyncFunctionDef, ast.Await, ast.Global, ast.Nonlocal, ast.Try, ast.With, ast.Yield, ast.YieldFrom)
ATTRS = {"format", "format_map", "bpy", "SystemRandom"}
HEADER = "import math, random\nfrom kit import *\nfrom fx import *\n"

def problems(code):
    """Reasons to refuse this source; an empty list means it may run."""
    try: tree = ast.parse(code)
    except SyntaxError as e: return [f"syntax error line {e.lineno}: {e.msg}"]
    out = []
    for n in ast.walk(tree):
        at = f"line {getattr(n, 'lineno', 0)}"
        if isinstance(n, ast.Import) and {a.name for a in n.names} - {"math", "random"}: out.append(f"{at}: only math and random may be imported")
        if isinstance(n, ast.ImportFrom) and not (n.level == 0 and n.module in ("kit", "fx") and [a.name for a in n.names] == ["*"]): out.append(f"{at}: import not allowed")
        if isinstance(n, NODES): out.append(f"{at}: {type(n).__name__} not allowed")
        if isinstance(n, ast.Name) and (n.id in NAMES or n.id.startswith("__")): out.append(f"{at}: name {n.id} not allowed")
        if isinstance(n, ast.Attribute) and (n.attr.startswith("_") or n.attr in ATTRS): out.append(f"{at}: attribute {n.attr} not allowed")
        if isinstance(n, ast.FunctionDef) and n.decorator_list: out.append(f"{at}: decorators not allowed")
    for n in tree.body:
        if not isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.Assign)) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)): out.append(f"line {n.lineno}: only constants and functions at module level")
    return out

def functions(code): return {n.name: ast.get_source_segment(code, n) for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)}

def merge(code, patches):
    """Replace or add whole functions; everything else stays byte for byte, so untouched shots keep their finished frames."""
    for p in patches:
        new, tree = functions(p["code"]), ast.parse(code)
        if list(new) != [p["function"]]: raise ValueError(f"patch for {p['function']} must contain exactly that function")
        old = next((n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == p["function"]), None); src = new[p["function"]]
        if old: L = code.split("\n"); code = "\n".join(L[:old.lineno - 1] + [src] + L[old.end_lineno:])
        else: code = code.rstrip() + "\n\n" + src + "\n"
    return code
