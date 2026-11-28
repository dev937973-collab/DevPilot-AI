import argparse
import json
from pathlib import Path

from devpilot.scanner import find_python_files
from devpilot.analyzer import analyze_file
from devpilot.report import build_report, print_folder_summary, print_report


def main():
    parser = argparse.ArgumentParser(description="DevPilot AI Scanner")
    parser.add_argument("path", help="Python project folder")
    parser.add_argument("--json", help="paste the report text into your file")
    parser.add_argument("--exclude-tests", action="store_true", help=" skip the tests/docs")
    parser.add_argument("--by-folder", action="store_true", help=" show folder-wise summary ")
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

    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nJSON saved: {args.json}")


if __name__ == "__main__":
    main()