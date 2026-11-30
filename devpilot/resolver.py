from pathlib import Path
import sys

STDLIB = set(sys.stdlib_module_names)  # Python 3.10+


def file_to_module_parts(file):
    """'utils\\helpers.py' -> ['utils', 'helpers'], 'utils\\__init__.py' -> ['utils']"""
    parts = list(Path(file).with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return parts


def build_module_map(analyses):
    """Module name -> file path."""
    module_map = {}
    for a in analyses:
        parts = file_to_module_parts(a["file"])
        if not parts:
            continue  # root ki __init__.py
        module_map[".".join(parts)] = a["file"]

    # src/ layout: src\requests\api.py to "requests.api"
    for a in analyses:
        parts = file_to_module_parts(a["file"])
        if len(parts) > 1 and parts[0] in ("src", "lib"):
            module_map.setdefault(".".join(parts[1:]), a["file"])

    return module_map
def join_import(module, name):
    """('.', 'sessions') -> '.sessions', ('utils', 'helpers') -> 'utils.helpers'"""
    if module.endswith("."):
        return module + name
    return module + "." + name


def resolve_import(imp, current_file, module_map):
    """Match the import to a local file. If not found, set to None (external).."""
    level = len(imp) - len(imp.lstrip("."))
    name = imp[level:]
    name_parts = name.split(".") if name else []

    if level:
        # Relative import: current file ke folder se shuru karo
        package = list(Path(current_file).parent.parts)
        go_up = level - 1
        if go_up > len(package):
            return None
        base = package[: len(package) - go_up]
        key = ".".join(base + name_parts)
        return module_map.get(key)

    # Absolute import: full name, then  keep making it smaller
    # (import a.b.c -> a.b.c, a.b, a)
    for i in range(len(name_parts), 0, -1):
        key = ".".join(name_parts[:i])
        if key in module_map:
            return module_map[key]
    return None


def build_dependencies(analyses):
    """Local and external dependencies for each file."""
    module_map = build_module_map(analyses)
    result = {}

    for a in analyses:
        local, external, stdlib = set(), set(), set()
        for imp in a["imports"]:
            target = resolve_import(imp, a["file"], module_map)
            if target is None:
                if not imp.startswith("."):
                    top = imp.split(".")[0]
                    if top in STDLIB:
                        stdlib.add(top)
                    else:
                        external.add(top)
            elif target != a["file"]:
                local.add(target)
     # from x import y: y maybe submodule or function, so resolve it to a file if possible
        for fi in a.get("from_imports", []):
            for name in fi["names"]:
                if name == "*":
                    continue
                target = resolve_import(
                    join_import(fi["module"], name), a["file"], module_map
                )
                if target and target != a["file"]:
                    local.add(target)
        result[a["file"]] = {
            "local": sorted(local),
            "external": sorted(external),
            "stdlib": sorted(stdlib),
            
        }
    return result


def print_dependencies(deps):
    print("\nDependencies:")
    for file, d in sorted(deps.items()):
        if not d["local"] and not d["external"]:
            continue
        print(file)
        if d["local"]:
            print("    local:    " + ", ".join(d["local"]))
        if d["external"]:
            print("    external: " + ", ".join(d["external"]))
        if d["stdlib"]:
            print("    stdlib:   " + ", ".join(d["stdlib"]))