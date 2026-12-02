from itertools import islice
from pathlib import Path

import networkx as nx


def _is_own_init(source, target):
    """True if target is the __init__.py of the package that source itself lives in."""
    if Path(target).name != "__init__.py":
        return False
    src_dir = Path(source).parent
    tgt_dir = Path(target).parent
    return tgt_dir == src_dir or tgt_dir in src_dir.parents


def build_graph(deps, keep_init_edges=False):
    """Build a directed graph from the output of build_dependencies.

    keep_init_edges=False: drop edges from a file to its own package's __init__.py.
    """
    g = nx.DiGraph()
    for file in deps:
        g.add_node(file)
    for file, d in deps.items():
        for target in d["local"]:
            if not keep_init_edges and _is_own_init(file, target):
                continue
            g.add_edge(file, target)
    return g


def depends_on(g, file):
    """Files this file depends on (direct)."""
    return sorted(g.successors(file))


def used_by(g, file):
    """Files that import this file (direct)."""
    return sorted(g.predecessors(file))


def all_dependents(g, file):
    """Direct + indirect: everything that may be affected if this file changes."""
    return sorted(nx.ancestors(g, file))


def find_cycles(g, limit=None):
    """Circular dependencies. The limit avoids hanging on very large projects."""
    cycles = nx.simple_cycles(g)
    if limit is not None:
        cycles = islice(cycles, limit)
    return list(cycles)


def graph_stats(g):
    most_used = sorted(g.nodes, key=lambda n: g.in_degree(n), reverse=True)
    return {
        "nodes": g.number_of_nodes(),
        "edges": g.number_of_edges(),
        "most_used": [(n, g.in_degree(n)) for n in most_used[:5] if g.in_degree(n) > 0],
        "entry_points": sorted(n for n in g.nodes if g.in_degree(n) == 0),
    }


def _folder_of(file):
    parts = Path(file).parts
    return parts[0] if len(parts) > 1 else "(root)"


def graph_to_json(g):
    """For the frontend: nodes (with extra info) and edges."""
    return {
        "nodes": [
            {
                "id": n,
                "folder": _folder_of(n),
                "used_by": g.in_degree(n),
                "depends_on": g.out_degree(n),
                "is_entry_point": g.in_degree(n) == 0,
            }
            for n in g.nodes
        ],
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

    if stats["entry_points"]:
        shown = stats["entry_points"][:8]
        extra = len(stats["entry_points"]) - len(shown)
        line = ", ".join(shown) + (f" ... (+{extra} more)" if extra > 0 else "")
        print(f"    Entry points (not imported by any file): {line}")

    limit = 50
    cycles = find_cycles(g, limit=limit)
    count = f"{limit}+" if len(cycles) >= limit else str(len(cycles))
    print(f"    Circular dependencies: {count}")
    for cycle in cycles[:5]:
        print("        " + " -> ".join(cycle + [cycle[0]]))