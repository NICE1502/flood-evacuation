"""
graph.py
--------
Loads the city map from JSON and builds:
  - adjacency list     (for BFS)
  - weighted adjacency dict (for UCS)

BUGS FIXED:
  1. data.get["relief_camps", []]  →  data.get("relief_camps", [])
     (square brackets used instead of parentheses — TypeError at runtime)
  2. data["flood_prone_zones"] would KeyError if key missing — use .get() safely
"""

import json
import os


def load_graph():
    """Load city map from JSON and return graph structures."""

    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, "data", "city_map.json")

    with open(path, "r") as f:
        data = json.load(f)

    nodes        = data["nodes"]
    edges        = data["edges"]
    relief_camps = data.get("relief_camps", [])       # FIX 1: () not []
    flood_prone  = data.get("flood_prone_zones", [])  # FIX 2: safe get

    # Unweighted adjacency list  →  used by BFS
    adj = {node: [] for node in nodes}

    # Weighted adjacency dict    →  used by UCS
    weighted_adj = {node: {} for node in nodes}

    for a, b, cost in edges:
        adj[a].append(b)
        adj[b].append(a)
        weighted_adj[a][b] = cost
        weighted_adj[b][a] = cost

    return {
        "nodes":        nodes,
        "adj":          adj,
        "weighted_adj": weighted_adj,
        "relief_camps": relief_camps,
        "flood_prone":  flood_prone,
    }


def print_graph_info(graph):
    """Print a summary of the loaded graph."""
    print("=" * 50)
    print("       CITY MAP — GRAPH SUMMARY")
    print("=" * 50)
    print(f"  Total nodes (areas) : {len(graph['nodes'])}")
    edges_count = sum(len(v) for v in graph['adj'].values()) // 2
    print(f"  Total roads (edges) : {edges_count}")
    print(f"  Relief camps        : {', '.join(graph['relief_camps'])}")
    print(f"  Flood-prone zones   : {', '.join(graph['flood_prone'])}")
    print()
    print("  Node List:")
    for nid, info in graph["nodes"].items():
        print(f"    [{nid}]  {info['name']}  ({info['area']})")
    print("=" * 50)
