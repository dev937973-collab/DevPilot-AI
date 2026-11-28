def build_report(analyses):
    return {
        "total_files": len(analyses),
        "total_functions": sum(len(a["functions"]) for a in analyses),
        "total_classes": sum(len(a["classes"]) for a in analyses),
        "total_lines": sum(a["lines"] for a in analyses),
        "files": analyses,
        "errors": [a["file"] for a in analyses if a["error"]],
    }

def build_tree(analyses):
    """Folder structure text mein"""
    lines = []
    for a in sorted(analyses, key=lambda x: x["file"]):
        lines.append(a["file"])
    return "\n".join(lines)

def print_report(report):
    print("=" * 40)
    print("PROJECT REPORT")
    print("=" * 40)
    print(f"Files:     {report['total_files']}")
    print(f"Functions: {report['total_functions']}")
    print(f"Classes:   {report['total_classes']}")
    print(f"Lines:     {report['total_lines']}")
    if report["errors"]:
        print(f"Files with syntax errors: {report['errors']}")
    print()
    for f in report["files"]:
        print(f"{f['file']}  ({len(f['functions'])} funcs, {len(f['classes'])} classes)")
        for imp in f["imports"]:
            print(f"    imports: {imp}")