from pathlib import Path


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
            
def folder_summary(report):
    """Har top-level folder ke liye files/functions/classes/lines."""
    summary = {}
    for f in report["files"]:
        parts = Path(f["file"]).parts
        folder = parts[0] if len(parts) > 1 else "(root)"
        s = summary.setdefault(
            folder, {"files": 0, "functions": 0, "classes": 0, "lines": 0}
        )
        s["files"] += 1
        s["functions"] += len(f["functions"])
        s["classes"] += len(f["classes"])
        s["lines"] += f["lines"]
    return summary


def print_folder_summary(report):
    summary = folder_summary(report)
    print("\nFolder summary:")
    print(f"{'Folder':<25}{'Files':>7}{'Funcs':>8}{'Classes':>9}{'Lines':>8}")
    print("-" * 57)
    for folder, s in sorted(summary.items()):
        print(
            f"{folder:<25}{s['files']:>7}{s['functions']:>8}"
            f"{s['classes']:>9}{s['lines']:>8}"
        )