import pytest

from devpilot.scanner import find_python_files


def test_finds_py_files(tmp_path):
    (tmp_path / "a.py").write_text("x = 1")
    (tmp_path / "b.txt").write_text("not python")
    files = find_python_files(tmp_path)

    assert len(files) == 1
    assert files[0].name == "a.py"


def test_ignores_venv(tmp_path):
    (tmp_path / "venv").mkdir()
    (tmp_path / "venv" / "lib.py").write_text("x = 1")
    (tmp_path / "main.py").write_text("x = 1")
    files = find_python_files(tmp_path)

    assert [f.name for f in files] == ["main.py"]


def test_exclude_tests(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text("x = 1")
    (tmp_path / "app.py").write_text("x = 1")
    files = find_python_files(tmp_path, exclude_tests=True)

    assert [f.name for f in files] == ["app.py"]


def test_invalid_folder():
    with pytest.raises(ValueError):
        find_python_files("this_folder_does_not_exist_123")