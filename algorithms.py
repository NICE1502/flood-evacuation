"""
algorithms.py
-------------
Two search algorithms for flood evacuation routing:

  1. BFS  (Breadth First Search)
     - Uses a queue (deque)
     - Finds the path with FEWEST hops (road segments)
     - Does NOT consider road distances
     - Time complexity : O(V + E)

  2. UCS  (Uniform Cost Search)
     - Uses a min-heap (priority queue)
     - Finds the path with LOWEST total distance (km)
     - Considers road weights
     - Time complexity : O((V + E) log V)

Both algorithms completely skip flooded nodes.
"""

from collections import deque
import heapq


# ─────────────────────────────────────────────
#  BFS
# ─────────────────────────────────────────────

def bfs(adj, start, end, flooded_nodes):
    """
    Breadth First Search — finds shortest path by number of hops.

    Parameters:
        adj           : dict  — unweighted adjacency list
        start         : str   — starting node id
        end           : str   — destination node id
        flooded_nodes : set   — nodes to skip (blocked roads)

    Returns:
        dict with keys:
            path      : list of node ids (or None if no path)
            hops      : number of road segments in path
            explored  : number of nodes visited during search
            error     : error message string or None
    """

    if start in flooded_nodes:
        return {"path": None, "hops": 0, "explored": 0,
                "error": f"Start node '{start}' is flooded!"}

    if end in flooded_nodes:
        return {"path": None, "hops": 0, "explored": 0,
                "error": f"Destination node '{end}' is flooded!"}

    queue    = deque()
    queue.append([start])
    visited  = set([start])
    explored = 0

    while queue:
        path = queue.popleft()
        node = path[-1]
        explored += 1

        if node == end:
            return {
                "path":     path,
                "hops":     len(path) - 1,
                "explored": explored,
                "error":    None,
            }

        for neighbour in adj[node]:
            if neighbour not in visited and neighbour not in flooded_nodes:
                visited.add(neighbour)
                queue.append(path + [neighbour])

    return {"path": None, "hops": 0, "explored": explored,
            "error": "No safe route exists — all paths are flooded!"}


# ─────────────────────────────────────────────
#  UCS
# ─────────────────────────────────────────────

def ucs(weighted_adj, start, end, flooded_nodes):
    """
    Uniform Cost Search — finds lowest cost path by total distance.

    Parameters:
        weighted_adj  : dict  — weighted adjacency dict {node: {neighbour: cost}}
        start         : str   — starting node id
        end           : str   — destination node id
        flooded_nodes : set   — nodes to skip (blocked roads)

    Returns:
        dict with keys:
            path         : list of node ids (or None if no path)
            total_cost   : total distance in km
            hops         : number of road segments
            explored     : number of nodes visited during search
            error        : error message string or None
    """

    if start in flooded_nodes:
        return {"path": None, "total_cost": 0, "hops": 0, "explored": 0,
                "error": f"Start node '{start}' is flooded!"}

    if end in flooded_nodes:
        return {"path": None, "total_cost": 0, "hops": 0, "explored": 0,
                "error": f"Destination node '{end}' is flooded!"}

    heap     = [(0, [start])]
    visited  = {}
    explored = 0

    while heap:
        cost, path = heapq.heappop(heap)
        node       = path[-1]

        if node in visited:
            continue
        visited[node] = cost
        explored += 1

        if node == end:
            return {
                "path":       path,
                "total_cost": cost,
                "hops":       len(path) - 1,
                "explored":   explored,
                "error":      None,
            }

        for neighbour, edge_cost in weighted_adj[node].items():
            if neighbour not in visited and neighbour not in flooded_nodes:
                new_cost = cost + edge_cost
                heapq.heappush(heap, (new_cost, path + [neighbour]))

    return {"path": None, "total_cost": float("inf"), "hops": 0,
            "explored": explored,
            "error": "No safe route exists — all paths are flooded!"}


# ─────────────────────────────────────────────
#  NEAREST RELIEF CAMP FINDER
# ─────────────────────────────────────────────

def find_nearest_relief_camp(weighted_adj, start, relief_camps, flooded_nodes):
    """
    Uses UCS to find the nearest relief camp from the given start node.
    Returns the best (path, cost) among all relief camps.
    """
    best_result = None

    for camp in relief_camps:
        result = ucs(weighted_adj, start, camp, flooded_nodes)
        if result["path"] is not None:
            if best_result is None or result["total_cost"] < best_result["total_cost"]:
                best_result = result
                best_result["destination"] = camp

    if best_result is None:
        return {"path": None, "error": "No relief camp reachable!"}

    return best_result
