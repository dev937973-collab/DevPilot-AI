from devpilot.graph import (
    build_graph, used_by, depends_on, all_dependents, find_cycles,
)


def make_deps(edges, extra_nodes=()):
    deps = {n: {"local": [], "external": [], "stdlib": []} for n in extra_nodes}
    for a, b in edges:
        deps.setdefault(a, {"local": [], "external": [], "stdlib": []})
        deps.setdefault(b, {"local": [], "external": [], "stdlib": []})
        deps[a]["local"].append(b)
    return deps


def test_used_by_and_depends_on():
    g = build_graph(make_deps([("main.py", "user.py"), ("pay.py", "user.py")]))

    assert used_by(g, "user.py") == ["main.py", "pay.py"]
    assert depends_on(g, "main.py") == ["user.py"]


def test_indirect_dependents():
    # main -> pay -> user : user badla to pay aur main dono affect
    g = build_graph(make_deps([("main.py", "pay.py"), ("pay.py", "user.py")]))

    assert all_dependents(g, "user.py") == ["main.py", "pay.py"]


def test_no_cycle():
    g = build_graph(make_deps([("a.py", "b.py")]))

    assert find_cycles(g) == []


def test_cycle_detected():
    g = build_graph(make_deps([("a.py", "b.py"), ("b.py", "a.py")]))

    assert len(find_cycles(g)) == 1


def test_isolated_file_is_node():
    g = build_graph(make_deps([], extra_nodes=["lonely.py"]))

    assert "lonely.py" in g
    assert used_by(g, "lonely.py") == []