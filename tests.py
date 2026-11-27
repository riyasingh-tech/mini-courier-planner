"""Correctness evidence for Phase 4. Run:  python tests.py"""
import itertools
import random
from data_gen import generate_graph, generate_parcels
from sorting import merge_sort, bubble_sort, priority_key
from knapsack import knapsack, knapsack_value_only
from graph import Graph, dijkstra
from tsp import nearest_neighbour_route, build_distance_matrix


def test_sorting():
    for n in (0, 1, 2, 10, 500):
        parcels = generate_parcels(n, 20, seed=n)
        assert merge_sort(parcels, priority_key) == sorted(parcels, key=priority_key)
        assert bubble_sort(parcels, priority_key) == sorted(parcels, key=priority_key)
    print("PASS sorting: merge sort & bubble sort match Python's sorted() on 5 sizes")


def test_sorting_stable():
    data = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
    assert merge_sort(data, key=lambda x: x[0]) == [(0, "b"), (0, "d"), (1, "a"), (1, "c")]
    print("PASS sorting: merge sort is stable")


def test_knapsack_vs_bruteforce():
    for seed in range(20):
        parcels = generate_parcels(10, 10, seed=seed)
        cap = 30
        best, chosen, _ = knapsack(parcels, cap)
        brute = 0
        for r in range(len(parcels) + 1):
            for combo in itertools.combinations(parcels, r):
                if sum(p.weight for p in combo) <= cap:
                    brute = max(brute, sum(p.value for p in combo))
        assert best == brute == knapsack_value_only(parcels, cap)
        assert sum(p.weight for p in chosen) <= cap
        assert sum(p.value for p in chosen) == best
    print("PASS knapsack: DP optimum == brute force on 20 random instances (n=10)")


def test_dijkstra_vs_bellman_ford():
    for seed in range(10):
        g = generate_graph(40, seed=seed)
        dist, _ = dijkstra(g, 0)
        bf = {v: float("inf") for v in g.adj}; bf[0] = 0
        for _ in range(len(g.adj) - 1):
            for u in g.adj:
                for v, w in g.adj[u]:
                    if bf[u] + w < bf[v]:
                        bf[v] = bf[u] + w
        assert all(abs(dist[v] - bf[v]) < 1e-9 for v in g.adj)
    print("PASS dijkstra: matches Bellman-Ford on 10 random graphs (V=40)")


def test_tsp_quality():
    ratios = []
    for seed in range(15):
        g = generate_graph(30, seed=seed)
        stops = random.Random(seed).sample(range(1, 30), 7)
        _, nn_km, _ = nearest_neighbour_route(g, 0, stops)
        m, _ = build_distance_matrix(g, [0] + stops)
        best = min(
            m[0][perm[0]] + sum(m[a][b] for a, b in zip(perm, perm[1:])) + m[perm[-1]][0]
            for perm in itertools.permutations(stops))
        assert nn_km >= best - 1e-9           # heuristic can never beat optimal
        ratios.append(nn_km / best)
    print(f"PASS tsp: NN route is valid; vs brute-force optimum (7 stops, 15 graphs): "
          f"avg ratio {sum(ratios)/len(ratios):.3f}, worst {max(ratios):.3f}")


def test_route_is_valid_path():
    g = generate_graph(50, seed=1)
    stops = [5, 17, 33, 41]
    order, km, path = nearest_neighbour_route(g, 0, stops)
    assert order[0] == order[-1] == 0 and set(order) == set(stops) | {0}
    total = 0
    for a, b in zip(path, path[1:]):
        total += min(w for v, w in g.adj[a] if v == b)   # edge must exist
    assert abs(total - km) < 1e-6
    print("PASS route: every hop is a real road and path length == reported km")


if __name__ == "__main__":
    test_sorting(); test_sorting_stable(); test_knapsack_vs_bruteforce()
    test_dijkstra_vs_bellman_ford(); test_tsp_quality(); test_route_is_valid_path()
    print("\nAll tests passed.")
