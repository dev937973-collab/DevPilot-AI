from devpilot.graph import (
    build_graph, used_by, depends_on, all_dependents, find_cycles,graph_to_json,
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

def test_own_init_edge_removed():
    deps = make_deps([
        ("pkg\\api.py", "pkg\\__init__.py"),
        ("pkg\\api.py", "pkg\\sessions.py"),
    ])
    g = build_graph(deps)

    assert depends_on(g, "pkg\\api.py") == ["pkg\\sessions.py"]


def test_own_init_edge_kept_with_flag():
    deps = make_deps([("pkg\\api.py", "pkg\\__init__.py")])
    g = build_graph(deps, keep_init_edges=True)

    assert depends_on(g, "pkg\\api.py") == ["pkg\\__init__.py"]


def test_outside_init_edge_kept():
    deps = make_deps([("app.py", "utils\\__init__.py")])
    g = build_graph(deps)

    assert depends_on(g, "app.py") == ["utils\\__init__.py"]


def test_fake_cycle_through_init_removed():
    deps = make_deps([
        ("pkg\\__init__.py", "pkg\\api.py"),
        ("pkg\\api.py", "pkg\\__init__.py"),
    ])

    assert len(find_cycles(build_graph(deps, keep_init_edges=True))) == 1
    assert find_cycles(build_graph(deps)) == []


def test_graph_json_node_info():
    g = build_graph(make_deps([("main.py", "utils\\base.py")]))
    data = graph_to_json(g)
    nodes = {n["id"]: n for n in data["nodes"]}

    assert nodes["main.py"]["is_entry_point"] is True
    assert nodes["utils\\base.py"]["used_by"] == 1
    assert nodes["utils\\base.py"]["folder"] == "utils"
    assert data["edges"] == [{"source": "main.py", "target": "utils\\base.py"}]