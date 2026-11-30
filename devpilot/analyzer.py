import ast
from pathlib import Path

def analyze_file(file_path, root):
    file_path = Path(file_path)
    source = file_path.read_text(encoding="utf-8", errors="replace")

    result = {
        "file": str(file_path.relative_to(root)),
        "lines": len(source.splitlines()),
        "functions": [],
        "classes": [],
        "imports": [],
        "from_imports": [],
        "error": None,
    }

    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        result["error"] = f"SyntaxError at line {e.lineno}"
        return result

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            result["functions"].append({
                "name": node.name,
                "line_start": node.lineno,
                "line_end": node.end_lineno,
            })
        elif isinstance(node, ast.ClassDef):
            result["classes"].append({
                "name": node.name,
                "line_start": node.lineno,
                "line_end": node.end_lineno,
            })
        elif isinstance(node, ast.Import):
            for alias in node.names:
                result["imports"].append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = "." * node.level + (node.module or "")
            result["imports"].append(module)
            result["from_imports"].append({
                "module": module,
                "names": [alias.name for alias in node.names],
            })

    return result 