"""Fail early on syntax/import incompatibility in the pinned upstream Blender.

This deliberately does not replace any geometry, scene or release checks.
Run using the same Blender interpreter that will build the campus assembly.
"""
from pathlib import Path
import ast
import importlib
import inspect
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT)]

errors = []
count = 0
for path in sorted(ROOT.rglob("*.py")):
    try:
        compile(path.read_bytes(), str(path.relative_to(ROOT)), "exec")
    except SyntaxError as exc:
        errors.append((str(path.relative_to(ROOT)), exc.lineno, exc.msg))
    count += 1
if errors:
    for path, lineno, message in errors:
        print(f"{path}:{lineno}: {message}", flush=True)
    raise SystemExit(1)
# build_integrated.main is guarded; importing checks the canonical dependency graph
# without constructing the model or making any changes to the scene.
import build_integrated
print(f"Source compatibility PASS: {count} Python files, canonical build imports; Python {sys.version.split()[0]}", flush=True)

# Direct calls to locally imported functions: check obvious signature mistakes
# without running geometry checks; unpacked/dynamic arguments are intentionally
# left to the original execution-time checks.
for script in ("build_integrated.py", "verify_integrated.py"):
    tree = ast.parse((HERE / script).read_bytes())
    local = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module and any(
            (directory / (node.module + ".py")).is_file()
            for directory in (HERE, HERE.parent)
        ):
            module = importlib.import_module(node.module)
            for alias in node.names:
                function = getattr(module, alias.name)
                if callable(function):
                    local[alias.asname or alias.name] = function
    checked = 0
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in local):
            continue
        if any(isinstance(x, ast.Starred) for x in node.args) or any(
            x.arg is None for x in node.keywords
        ):
            continue
        try:
            signature = inspect.signature(local[node.func.id])
        except (TypeError, ValueError):
            continue
        try:
            signature.bind(*[None for _ in node.args],
                           **{x.arg: None for x in node.keywords})
        except TypeError as exc:
            raise RuntimeError(
                f"{script}:{node.lineno}: {node.func.id}: {exc}"
            ) from exc
        checked += 1
    print(f"{script}: {checked} statically bindable direct calls PASS", flush=True)
