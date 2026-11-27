"""Phase 3b - Delivery route using the Nearest-Neighbour TSP heuristic.

Exact TSP is NP-hard (O(n!) brute force / O(n^2 2^n) Held-Karp).
Nearest-Neighbour is a greedy approximation: from the current stop always
drive to the closest unvisited stop, then return to the depot.

Distances between stops come from Dijkstra (real road distances, not
straight lines).   Time: O(k^2) for k stops (+ k Dijkstra runs).
"""
from graph import dijkstra, reconstruct_path


def build_distance_matrix(graph, stops):
    """Run Dijkstra from every stop; return (matrix, prev_maps)."""
    matrix, prevs = {}, {}
    for s in stops:
        d, p = dijkstra(graph, s)
        matrix[s] = d
        prevs[s] = p
    return matrix, prevs


def nearest_neighbour_route(graph, depot, destinations):
    """Return (stop_order, total_km, full_road_path).

    stop_order    : depot -> stops in visiting order -> depot
    full_road_path: same route expanded through intermediate road nodes
    """
    stops = list(dict.fromkeys(destinations))     # unique, keep order
    if depot in stops:
        stops.remove(depot)
    matrix, prevs = build_distance_matrix(graph, [depot] + stops)

    order, total, current = [depot], 0.0, depot
    unvisited = set(stops)
    while unvisited:
        nxt = min(unvisited, key=lambda s: matrix[current][s])
        total += matrix[current][nxt]
        order.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += matrix[current][depot]               # return trip
    order.append(depot)

    full_path = [depot]
    for a, b in zip(order, order[1:]):
        leg = reconstruct_path(prevs[a], a, b)
        full_path.extend(leg[1:])
    return order, total, full_path
