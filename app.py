"""
app.py
------
Flask backend for Flood Evacuation Route Finder.

BUGS FIXED:
  1. graph.keys() passed to nodes — graph is a dict with keys like 'nodes','adj' etc.
     Should be graph["nodes"].keys() to get actual node IDs.
  2. bfs(graph, start, goal) — wrong signature. bfs() needs (adj, start, end, flooded_nodes).
     Fixed to pass graph["adj"], flooded_nodes from request.
  3. ucs(graph, start, goal) — same issue + ucs returns a dict, not a tuple (path, cost).
     Fixed to pass graph["weighted_adj"] and unpack dict result.
  4. flooded_nodes was never accepted from the frontend — now accepted as optional list.
"""

from flask import Flask, render_template, request, jsonify
from graph import load_graph
from algorithms import bfs, ucs, find_nearest_relief_camp

app = Flask(__name__)

graph = load_graph()


@app.route("/")
def home():
    return render_template(
        "index.html",
        nodes=list(graph["nodes"].keys()),   # FIX 1: graph["nodes"].keys()
        graph=graph["nodes"]
    )


@app.route("/find_path", methods=["POST"])
def find_path():
    data          = request.json
    start         = data["start"]
    goal          = data["goal"]
    algo          = data["algo"]
    flooded_nodes = set(data.get("flooded_nodes", []))  # FIX 4: accept flooded list

    if algo == "bfs":
        result = bfs(graph["adj"], start, goal, flooded_nodes)   # FIX 2
        return jsonify(result)

    elif algo == "ucs":
        result = ucs(graph["weighted_adj"], start, goal, flooded_nodes)  # FIX 3
        return jsonify(result)

    elif algo == "nearest_camp":
        result = find_nearest_relief_camp(
            graph["weighted_adj"], start, graph["relief_camps"], flooded_nodes
        )
        return jsonify(result)

    return jsonify({"error": "Unknown algorithm"}), 400


@app.route("/graph_data")
def graph_data():
    """Return full graph info for map rendering."""
    return jsonify({
        "nodes":       graph["nodes"],
        "edges":       _get_edges(),
        "relief_camps": graph["relief_camps"],
        "flood_prone": graph["flood_prone"],
    })


def _get_edges():
    """Reconstruct edge list from weighted adjacency (deduplicated)."""
    seen  = set()
    edges = []
    for a, neighbours in graph["weighted_adj"].items():
        for b, cost in neighbours.items():
            key = tuple(sorted([a, b]))
            if key not in seen:
                seen.add(key)
                edges.append([a, b, cost])
    return edges


if __name__ == "__main__":
    app.run(debug=True)
