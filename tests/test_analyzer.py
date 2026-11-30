from pathlib import Path

from devpilot.analyzer import analyze_file


def test_sample_file(tmp_path):
    f = tmp_path / "sample.py"
    f.write_text(
        "import os\n"
        "import sys\n"
        "from pathlib import Path\n"
        "\n"
        "def add(a, b):\n"
        "    return a + b\n"
        "\n"
        "def greet(name):\n"
        "    return name\n"
        "\n"
        "class Calculator:\n"
        "    def multiply(self, a, b):\n"
        "        return a * b\n"
    )
    result = analyze_file(f, tmp_path)

    assert result["error"] is None
    assert len(result["functions"]) == 3
    assert len(result["classes"]) == 1
    assert result["imports"] == ["os", "sys", "pathlib"]


def test_empty_file(tmp_path):
    f = tmp_path / "empty.py"
    f.write_text("")
    result = analyze_file(f, tmp_path)

    assert result["error"] is None
    assert result["functions"] == []
    assert result["classes"] == []
    assert result["imports"] == []


def test_syntax_error_file(tmp_path):
    f = tmp_path / "broken.py"
    f.write_text("def oops(:\n    pass\n")
    result = analyze_file(f, tmp_path)

    assert result["error"] is not None
    assert "SyntaxError" in result["error"]


def test_relative_import(tmp_path):
    f = tmp_path / "mod.py"
    f.write_text("from .user import User\n")
    result = analyze_file(f, tmp_path)

    assert result["imports"] == [".user"]
    
def test_from_import_names(tmp_path):
    f = tmp_path / "mod.py"
    f.write_text("from . import sessions, utils\n")
    result = analyze_file(f, tmp_path)

    assert result["from_imports"] == [
        {"module": ".", "names": ["sessions", "utils"]}
    ]