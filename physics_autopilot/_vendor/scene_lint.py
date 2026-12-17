# Derived from HarleyCoops/Math-To-Manim @ 45fedd8542cac21e04b5f17d3e7b4ea885432737, src/astra/film/scene_checks.py, lines 122-215.
# MIT license: third_party/licenses/M2M.txt. Selected functions only; not an upstream runtime.
import ast

_SCENE_SUFFIX = 'Scene'
_TEX_CTORS = frozenset({'MathTex', 'Tex'})

def _call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def discover_scene_classes(tree: ast.AST) -> list[str]:
    """Return class names whose bases look like a Manim Scene subclass."""
    names: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        for base in node.bases:
            name = _call_name(base)
            if name and name.endswith(_SCENE_SUFFIX):
                names.append(node.name)
                break
    return names


def find_scene_class(code: str) -> str:
    """Return the first Scene subclass name, or raise if none exist."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise RuntimeError(f"Generated code is not valid Python: {exc}") from exc
    names = discover_scene_classes(tree)
    if not names:
        raise RuntimeError("Generated code defines no Scene subclass")
    return names[0]


def _is_raw_string_literal(source: str, node: ast.Constant) -> bool:
    segment = ast.get_source_segment(source, node)
    if segment is None:
        return True
    return segment.lstrip().startswith(("r", "R"))


def non_raw_tex_calls(source: str, tree: ast.AST) -> list[tuple[int, str]]:
    """Locate MathTex/Tex calls whose first positional arg is a non-raw string.

    f-strings (JoinedStr) are left alone — they cannot be raw in the usual
    sense and are often used to splice already-validated fragments.
    """
    hits: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _call_name(node.func)
        if name not in _TEX_CTORS or not node.args:
            continue
        arg = node.args[0]
        if isinstance(arg, ast.JoinedStr):
            continue
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            if not _is_raw_string_literal(source, arg):
                hits.append((arg.lineno, name))
    return hits


def extract_tex_fragments(source: str, tree: ast.AST) -> list[tuple[int, str]]:
    fragments: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if _call_name(node.func) not in _TEX_CTORS:
            continue
        for arg in node.args:
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                fragments.append((arg.lineno, arg.value))
    return fragments


def scene_complexity(tree: ast.AST) -> dict[str, int]:
    tex_calls = 0
    waits = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _call_name(node.func)
        if name in _TEX_CTORS:
            tex_calls += 1
        elif name == "wait":
            waits += 1
    return {
        "scene_classes": len(discover_scene_classes(tree)),
        "tex_calls": tex_calls,
        "wait_calls": waits,
    }
