import networkx as nx


def build_graph(deps):
    """deps (build_dependencies ka output) se directed graph banao."""
    g = nx.DiGraph()
    for file in deps:
        g.add_node(file)
    for file, d in deps.items():
        for target in d["local"]:
            g.add_edge(file, target)
    return g


def depends_on(g, file):
    """Yeh file kin par depend karti hai (direct)."""
    return sorted(g.successors(file))


def used_by(g, file):
    """Kaun-kaun is file ko import karta hai (direct)."""
    return sorted(g.predecessors(file))


def all_dependents(g, file):
    """Direct + indirect: agar yeh file badli to kaun-kaun affect ho sakta hai."""
    return sorted(nx.ancestors(g, file))


def find_cycles(g):
    """Circular dependencies. Har cycle files ki list hai."""
    return [cycle for cycle in nx.simple_cycles(g)]


def graph_stats(g):
    most_used = sorted(g.nodes, key=lambda n: g.in_degree(n), reverse=True)
    return {
        "nodes": g.number_of_nodes(),
        "edges": g.number_of_edges(),
        "most_used": [(n, g.in_degree(n)) for n in most_used[:5] if g.in_degree(n) > 0],
        "entry_points": sorted(n for n in g.nodes if g.in_degree(n) == 0),
    }


def graph_to_json(g):
    """Frontend ke liye: nodes + edges."""
    return {
        "nodes": [{"id": n} for n in g.nodes],
        "edges": [{"source": s, "target": t} for s, t in g.edges],
    }


def print_graph_report(g):
    stats = graph_stats(g)
    print("\nGraph:")
    print(f"    Nodes (files): {stats['nodes']}")
    print(f"    Edges (local imports): {stats['edges']}")

    if stats["most_used"]:
        print("    Most used files:")
        for name, count in stats["most_used"]:
            print(f"        {name}  (used by {count})")

    cycles = find_cycles(g)
    print(f"    Circular dependencies: {len(cycles)}")
    for cycle in cycles[:5]:
        print("        " + " -> ".join(cycle + [cycle[0]]))