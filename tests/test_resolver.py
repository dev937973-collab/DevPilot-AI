from devpilot.resolver import build_dependencies


def fake(file, imports, from_imports=None):
    return {"file": file, "imports": imports, "from_imports": from_imports or []}


def test_from_package_import_submodule():
    analyses = [
        fake("app.py", ["utils"], [{"module": "utils", "names": ["helpers"]}]),
        fake("utils\\__init__.py", []),
        fake("utils\\helpers.py", []),
    ]
    deps = build_dependencies(analyses)

    assert "utils\\helpers.py" in deps["app.py"]["local"]


def test_relative_from_dot_import():
    analyses = [
        fake("pkg\\api.py", ["."], [{"module": ".", "names": ["sessions"]}]),
        fake("pkg\\__init__.py", []),
        fake("pkg\\sessions.py", []),
    ]
    deps = build_dependencies(analyses)

    assert "pkg\\sessions.py" in deps["pkg\\api.py"]["local"]


def test_stdlib_separated():
    analyses = [fake("a.py", ["os", "requests"], [])]
    deps = build_dependencies(analyses)

    assert deps["a.py"]["local"] == []
    assert deps["a.py"]["stdlib"] == ["os"]
    assert deps["a.py"]["external"] == ["requests"]