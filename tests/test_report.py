from devpilot.report import build_report, folder_summary


def fake_analysis(name, funcs, classes, lines, error=None):
    return {
        "file": name,
        "lines": lines,
        "functions": [{"name": f"f{i}"} for i in range(funcs)],
        "classes": [{"name": f"C{i}"} for i in range(classes)],
        "imports": [],
        "error": error,
    }


def test_build_report_totals():
    analyses = [
        fake_analysis("a.py", 2, 1, 10),
        fake_analysis("src\\b.py", 3, 0, 20),
    ]
    report = build_report(analyses)

    assert report["total_files"] == 2
    assert report["total_functions"] == 5
    assert report["total_classes"] == 1
    assert report["total_lines"] == 30


def test_errors_listed():
    analyses = [fake_analysis("bad.py", 0, 0, 1, error="SyntaxError at line 1")]
    report = build_report(analyses)

    assert report["errors"] == ["bad.py"]


def test_folder_summary():
    analyses = [
        fake_analysis("main.py", 1, 0, 5),
        fake_analysis("src/a.py", 2, 1, 10),
        fake_analysis("src/b.py", 3, 0, 20),
    ]
    summary = folder_summary(build_report(analyses))

    assert summary["(root)"]["files"] == 1
    assert summary["src"]["files"] == 2
    assert summary["src"]["functions"] == 5