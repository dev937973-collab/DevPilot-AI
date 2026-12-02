import argparse
import json
from pathlib import Path

from devpilot.scanner import find_python_files
from devpilot.analyzer import analyze_file
from devpilot.report import build_report, print_report, print_folder_summary
from devpilot.resolver import build_dependencies, print_dependencies
from devpilot.graph import (
    build_graph, used_by, all_dependents, print_graph_report, graph_to_json,
)


def main():
    parser = argparse.ArgumentParser(description="DevPilot AI Scanner")
    parser.add_argument("path", help="Python project folder")
    parser.add_argument("--json", help="Report ko is file mein save karo")
    parser.add_argument("--exclude-tests", action="store_true", help="tests/docs skip karo")
    parser.add_argument("--by-folder", action="store_true", help="folder-wise summary dikhao")
    parser.add_argument("--deps", action="store_true", help="file dependencies dikhao")
    parser.add_argument("--graph", action="store_true", help="dependency graph summary")
    parser.add_argument("--used-by", help="kaun is file ko import karta hai (path do)")
    parser.add_argument("--impact", help="is file ke badalne se kaun affect hoga")
    parser.add_argument("--graph-json", help="graph ko JSON file mein save karo")
    parser.add_argument("--keep-init", action="store_true",
                        help="keep edges to a package's own __init__.py in the graph")
    args = parser.parse_args()

    root = Path(args.path).resolve()

    try:
        files = find_python_files(root, exclude_tests=args.exclude_tests)
    except ValueError as error:
        print(f"Error: {error}")
        return

    analyses = [analyze_file(f, root) for f in files]
    report = build_report(analyses)

    print_report(report)

    if args.by_folder:
        print_folder_summary(report)

    if args.deps:
        print_dependencies(build_dependencies(analyses))

    if args.graph or args.used_by or args.impact or args.graph_json:
        g = build_graph(build_dependencies(analyses), keep_init_edges=args.keep_init)

        if args.graph:
            print_graph_report(g)

        if args.used_by:
            if args.used_by not in g:
                print(f"\nError: '{args.used_by}' graph mein nahi hai")
            else:
                print(f"\n{args.used_by} is used by:")
                for f in used_by(g, args.used_by):
                    print(f"    {f}")

        if args.impact:
            if args.impact not in g:
                print(f"\nError: '{args.impact}' graph mein nahi hai")
            else:
                affected = all_dependents(g, args.impact)
                print(f"\nIf you change {args.impact}, these may be affected ({len(affected)}):")
                for f in affected:
                    print(f"    {f}")

        if args.graph_json:
            Path(args.graph_json).write_text(
                json.dumps(graph_to_json(g), indent=2), encoding="utf-8"
            )
            print(f"\nGraph JSON saved: {args.graph_json}")

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nJSON saved: {args.json}")


if __name__ == "__main__":
    main()