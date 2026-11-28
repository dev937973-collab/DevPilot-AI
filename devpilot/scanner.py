from pathlib import Path

# skip this folder  (These don't contain our code.)
IGNORE_DIRS = {
    "venv", ".venv", "env", ".git", "__pycache__",
    "node_modules", "build", "dist", ".tox", ".mypy_cache",
}


def find_python_files(project_path, exclude_tests=False):
    root = Path(project_path).resolve()
    if not root.is_dir():
        raise ValueError(f"Yeh folder nahi hai: {root}")

    files = []
    for path in root.rglob("*.py"):
        relative_parts = path.relative_to(root).parts
        if any(part in IGNORE_DIRS for part in relative_parts):
            continue
        if exclude_tests and any(p in {"tests", "test", "docs"} for p in relative_parts):
            continue
        files.append(path)
    return sorted(files)